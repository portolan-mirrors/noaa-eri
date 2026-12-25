#!/usr/bin/env python3
"""Offline tests of tools/publish_state.py: the manifest and run order.

The S3 client is a dictionary that honours If-Match and If-None-Match;
nothing leaves the machine. Each "run" has its own work directory, loaded
in a fresh copy of the modules.

Run: .venv/bin/python tests/test_publish_state.py
"""
from __future__ import annotations

import hashlib
import importlib
import json
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

failures: list[str] = []
KEY = "p/sync/state.json"


def check(cond: bool, what: str) -> None:
    print(("ok    " if cond else "FAIL  ") + what)
    if not cond:
        failures.append(what)


class NoSuchKey(Exception):
    pass


def precondition_failed():
    exc = Exception("412")
    exc.response = {"Error": {"Code": "PreconditionFailed"}}
    return exc


class FakeS3:
    class exceptions:  # noqa: N801 - boto3's shape
        NoSuchKey = NoSuchKey

    def __init__(self):
        self.objects: dict[str, bytes] = {}
        self.before_put = None  # a hook to simulate a racing writer

    @staticmethod
    def etag(body: bytes) -> str:
        return '"' + hashlib.md5(body).hexdigest() + '"'

    def get_object(self, Bucket, Key):  # noqa: N803
        if Key not in self.objects:
            raise NoSuchKey(Key)
        body = self.objects[Key]
        return {"Body": type("B", (), {"read": lambda self: body})(), "ETag": self.etag(body)}

    def put_object(self, Bucket, Key, Body, ContentType, IfMatch=None, IfNoneMatch=None):  # noqa: N803
        if self.before_put:
            self.before_put()
        current = self.objects.get(Key)
        if (IfNoneMatch == "*" and current is not None) or (
                IfMatch is not None and (current is None or self.etag(current) != IfMatch)):
            raise precondition_failed()
        self.objects[Key] = Body

    def upload_file(self, Filename, Bucket, Key, ExtraArgs):  # noqa: N803
        self.objects[Key] = Path(Filename).read_bytes()


class Run:
    """One run: a work directory and a fresh publish_state module."""

    def __init__(self, tmp: Path, name: str, s3: FakeS3, base: dict | None, seq: int | None, run: str | None):
        self.work = tmp / name
        self.s3 = s3
        self.load()
        for n, path in self.mod.OUT.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(f"{name} {n}")
        self.mod.OUT["events.json"].write_text(json.dumps([f"{name}_event"]))
        if seq is not None:
            self.mod.BASE_FILE.write_text(json.dumps(base or {}))
            self.mod.SEQ_FILE.write_text(f"{seq}\n")
            self.mod.RUN_FILE.write_text(f"{run}\n")

    def load(self):
        os.environ["ERI_WORK"] = str(self.work)
        import eri_common
        import sync
        import publish_state
        for m in (eri_common, sync, publish_state):
            importlib.reload(m)
        self.mod = publish_state
        self.mod.publish.load_config = lambda: {"write_prefix": "s3://b/p", "public_base": "https://x/p",
                                                "region": "us-west-2"}
        self.mod.publish.unedited_sentinels = lambda c: []
        self.mod.publish.aws_session = lambda c: None
        self.mod.publish.s3_client = lambda session, c: self.s3

    def __call__(self, *flags) -> int:
        self.load()  # another Run may have reloaded the modules with its paths
        sys.argv = ["publish_state.py", "--confirm", *flags]
        try:
            return self.mod.main() or 0
        except SystemExit as exc:
            return exc.code if isinstance(exc.code, int) else 1


def manifest(s3) -> dict:
    return json.loads(s3.objects.get(KEY, b"{}"))


def main() -> int:
    with tempfile.TemporaryDirectory() as t:
        tmp, s3 = Path(t), FakeS3()
        first = Run(tmp, "a", s3, {}, 1, "ra")
        check(first("--mark-pending") != 0 and not s3.objects, "no manifest and no --init: refused")
        check(first("--mark-pending", "--init") == 0 and manifest(s3)["pending"]
              and manifest(s3)["events"] == ["a_event"] and manifest(s3)["seq"] == 1,
              "--mark-pending --init creates the manifest, pending, with the run's events")
        gen = manifest(s3)["generation"]
        check(first() == 0 and not manifest(s3)["pending"] and manifest(s3)["generation"] == gen
              and s3.objects["p/sync/runs/1-ra/listing.parquet"] == b"a listing.parquet",
              "the full upload writes the files under runs/1-ra/ and clears pending")
        base1 = {"seq": 1, "run": "ra", "generation": gen}

        # Run b started from #1, published, and failed to commit: pending.
        b = Run(tmp, "b", s3, base1, 2, "rb")
        check(b("--mark-pending") == 0 and manifest(s3)["seq"] == 2, "run b marks pending over the state it started from")
        snapshot = dict(s3.objects)
        # A rerun of run a's state job: superseded.
        a_again = Run(tmp, "a2", s3, {}, 1, "ra")
        check(a_again() != 0 and s3.objects == snapshot, "an older run's full upload fails and changes nothing")
        check(a_again("--progress-only") != 0 and s3.objects == snapshot,
              "an older run's progress upload fails and changes nothing")
        # A twin that started from #1 too, with another id.
        twin = Run(tmp, "twin", s3, base1, 2, "rtwin")
        check(twin("--progress-only") != 0 and s3.objects == snapshot, "a twin run with the same number is refused")
        # Run c started from b's pending mark and keeps b's events.
        c = Run(tmp, "c", s3, {"seq": 2, "run": "rb", "generation": gen}, 3, "rc")
        c.mod.OUT["events.json"].unlink()
        check(c("--progress-only") == 0 and manifest(s3)["events"] == ["b_event"] and manifest(s3)["pending"]
              and manifest(s3)["files"]["listing.parquet"] == "runs/1-ra/listing.parquet"
              and manifest(s3)["files"]["probe.parquet"] == "runs/3-rc/probe.parquet",
              "a progress upload keeps the pending events and the other files, and points at its own probes")

        # A writer that slips in between the read and the write loses, and
        # the files of the state it wrote stay in place.
        d = Run(tmp, "d", s3, {"seq": 3, "run": "rc", "generation": gen}, 4, "rd")
        racer = {"seq": 4, "run": "rx", "generation": gen, "pending": True, "events": ["x"],
                 "files": manifest(s3)["files"]}

        def race():
            s3.objects[KEY] = json.dumps(racer).encode()
            s3.before_put = None
        s3.before_put = race
        check(d("--progress-only") != 0 and manifest(s3) == racer,
              "a raced manifest write fails (conditional put), leaving the racer's manifest")

        # Deleting the manifest does not let an old job in.
        del s3.objects[KEY]
        e = Run(tmp, "e", s3, {"seq": 4, "run": "rx", "generation": gen}, 5, "re")
        before = dict(s3.objects)
        check(e("--progress-only") != 0 and s3.objects == before, "a missing manifest refuses every upload")
        old = Run(tmp, "old", s3, {}, 1, "rold")
        check(old("--progress-only") != 0 and s3.objects == before,
              "an old job that started from no state is refused too (no --init)")

    with tempfile.TemporaryDirectory() as t:
        tmp, s3 = Path(t), FakeS3()
        s3.objects[KEY] = json.dumps({"seq": 7, "run": "r7", "generation": "g", "pending": False,
                                      "files": {}}).encode()
        by_hand = Run(tmp, "hand", s3, None, None, None)
        check(not by_hand.mod.SEQ_FILE.exists(), "a by-hand publish starts with no number")
        check(by_hand("--mark-pending") == 0 and manifest(s3)["seq"] == 8
              and manifest(s3)["run"] == by_hand.mod.RUN_FILE.read_text().strip(),
              "a by-hand publish takes the live manifest as base, the next number and an id")
        check(by_hand() == 0 and not manifest(s3)["pending"], "its full upload, with the same id, clears pending")
        check(by_hand("--init") != 0, "--init over an existing manifest is refused")
    if failures:
        print(f"\n{len(failures)} failed")
        return 1
    print("\nall publish_state tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
