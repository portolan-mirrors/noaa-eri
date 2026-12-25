#!/usr/bin/env python3
"""Offline tests of tools/publish_state.py: the pending flag and run order.

The S3 client is a dictionary; nothing leaves the machine.

Run: .venv/bin/python tests/test_publish_state.py
"""
from __future__ import annotations

import importlib
import json
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

failures: list[str] = []


def check(cond: bool, what: str) -> None:
    print(("ok    " if cond else "FAIL  ") + what)
    if not cond:
        failures.append(what)


class NoSuchKey(Exception):
    pass


class FakeS3:
    class exceptions:  # noqa: N801 - boto3's shape
        NoSuchKey = NoSuchKey

    def __init__(self):
        self.objects: dict[str, bytes] = {}

    @staticmethod
    def etag(body: bytes) -> str:
        import hashlib
        return '"' + hashlib.md5(body).hexdigest() + '"'

    def get_object(self, Bucket, Key):  # noqa: N803
        if Key not in self.objects:
            raise NoSuchKey(Key)
        body = self.objects[Key]
        return {"Body": type("B", (), {"read": lambda self: body})(), "ETag": self.etag(body)}

    def put_object(self, Bucket, Key, Body, ContentType, IfMatch=None, IfNoneMatch=None):  # noqa: N803
        current = self.objects.get(Key)
        if (IfNoneMatch == "*" and current is not None) or (
                IfMatch is not None and (current is None or self.etag(current) != IfMatch)):
            exc = Exception("412")
            exc.response = {"Error": {"Code": "PreconditionFailed"}}
            raise exc
        self.objects[Key] = Body

    def upload_file(self, Filename, Bucket, Key, ExtraArgs):  # noqa: N803
        self.objects[Key] = Path(Filename).read_bytes()

    def head_object(self, Bucket, Key):  # noqa: N803
        if Key not in self.objects:
            exc = Exception(Key)
            exc.response = {"Error": {"Code": "404"}}
            raise exc
        return {}


def load(tmp: Path, s3: FakeS3):
    os.environ["ERI_WORK"] = str(tmp / "work")
    import eri_common
    import publish
    import sync
    import publish_state
    for m in (eri_common, sync, publish_state):
        importlib.reload(m)
    publish_state.publish.load_config = lambda: {"write_prefix": "s3://b/p", "public_base": "https://x/p",
                                                 "region": "us-west-2"}
    publish_state.publish.unedited_sentinels = lambda c: []
    publish_state.publish.aws_session = lambda c: None
    publish_state.publish.s3_client = lambda session, c: s3
    del publish
    for path in publish_state.OUT.values():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("x")
    publish_state.OUT["events.json"].write_text(json.dumps(["2026_New"]))
    return publish_state


def run(mod, *flags) -> int:
    sys.argv = ["publish_state.py", "--confirm", *flags]
    try:
        return mod.main()
    except SystemExit as exc:
        return exc.code if isinstance(exc.code, int) else 1


def pending(s3) -> dict:
    return json.loads(s3.objects.get("p/sync/pending.json", b"{}"))


def main() -> int:
    s3 = FakeS3()
    with tempfile.TemporaryDirectory() as tmp:
        mod = load(Path(tmp), s3)
        mod.SEQ_FILE.write_text("1\n")
        mod.RUN_FILE.write_text("r1\n")
        run(mod, "--mark-pending")
        check(pending(s3) == {"pending": True, "seq": 1, "run": "r1", "events": ["2026_New"]},
              "--mark-pending sets pending with the run's number and events")
        check("p/sync/listing.parquet" not in s3.objects, "--mark-pending uploads no state file")
        run(mod)
        check(pending(s3) == {"pending": False, "seq": 1, "run": "r1", "events": []}
              and "p/sync/listing.parquet" in s3.objects,
              "the full upload writes the state and clears pending")
    with tempfile.TemporaryDirectory() as tmp:
        mod = load(Path(tmp), s3)
        mod.SEQ_FILE.write_text("2\n")
        mod.RUN_FILE.write_text("r2\n")
        run(mod, "--mark-pending")
        before = dict(s3.objects)
        # Run 2's commit failed. A rerun of run 1's state job must not roll back.
        old = load(Path(tmp) / "old", s3)
        old.SEQ_FILE.write_text("1\n")
        old.RUN_FILE.write_text("r1\n")
        code = run(old)
        check(code != 0 and s3.objects == before, "an older run's state job fails and uploads nothing")
        code = run(old, "--progress-only")
        check(code != 0 and s3.objects == before, "an older progress-only job fails and uploads nothing")
        # A writer that slips in between the read and the write loses.
        real_get = s3.get_object

        def racing_get(Bucket, Key):  # noqa: N803
            resp = real_get(Bucket, Key)
            s3.objects[Key] = json.dumps({"pending": True, "seq": 2, "run": "r2", "events": ["x"]}).encode()
            return resp
        s3.get_object = racing_get
        twin0 = load(Path(tmp) / "twin0", s3)
        twin0.SEQ_FILE.write_text("2\n")
        twin0.RUN_FILE.write_text("r2\n")
        code = run(twin0, "--mark-pending")
        s3.get_object = real_get
        check(code != 0 and pending(s3)["events"] == ["x"], "a write raced by another writer fails (conditional put)")
        s3.objects = dict(before)
        twin = load(Path(tmp) / "twin", s3)
        twin.SEQ_FILE.write_text("2\n")
        twin.RUN_FILE.write_text("r2b\n")
        code = run(twin, "--progress-only")
        check(code != 0 and s3.objects == before, "another run with the same number is refused")
        prog = load(Path(tmp) / "prog", s3)
        prog.SEQ_FILE.write_text("3\n")
        prog.RUN_FILE.write_text("r3\n")
        prog.OUT["events.json"].unlink()
        run(prog, "--progress-only")
        check(pending(s3) == {"pending": True, "seq": 3, "run": "r3", "events": ["2026_New"]},
              "a newer progress-only upload keeps the live flag's events")
        s3.objects["p/sync/listing.parquet"] = b"live"
        del s3.objects["p/sync/pending.json"]
        before = dict(s3.objects)
        code = run(prog, "--progress-only")
        check(code != 0 and s3.objects == before, "a missing pending.json beside a live listing stops every upload")
        # A reset state (pending.json and listing gone) does not let an old job in.
        del s3.objects["p/sync/listing.parquet"]
        before = dict(s3.objects)
        code = run(old)
        check(code != 0 and s3.objects == before, "after a reset, an old run's full upload is refused")
    with tempfile.TemporaryDirectory() as tmp:
        mod = load(Path(tmp), FakeS3())
        check(not mod.SEQ_FILE.exists(), "no sequence file before a by-hand publish")
        s3b = FakeS3()
        s3b.objects["p/sync/pending.json"] = json.dumps({"pending": False, "seq": 7, "run": "r7"}).encode()
        mod.publish.s3_client = lambda session, c: s3b
        run(mod, "--mark-pending")
        check(pending(s3b)["seq"] == 8 and mod.SEQ_FILE.read_text().strip() == "8"
              and pending(s3b)["run"] == mod.RUN_FILE.read_text().strip(),
              "a by-hand publish takes the next number and an id, and keeps them for its later uploads")
        check(run(mod) == 0 and not pending(s3b)["pending"], "its full upload, with the same id, clears pending")
    if failures:
        print(f"\n{len(failures)} failed")
        return 1
    print("\nall publish_state tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
