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

    def get_object(self, Bucket, Key):  # noqa: N803
        if Key not in self.objects:
            raise NoSuchKey(Key)
        body = self.objects[Key]
        return {"Body": type("B", (), {"read": lambda self: body})()}

    def put_object(self, Bucket, Key, Body, ContentType):  # noqa: N803
        self.objects[Key] = Body

    def upload_file(self, Filename, Bucket, Key, ExtraArgs):  # noqa: N803
        self.objects[Key] = Path(Filename).read_bytes()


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
    return mod.main()


def pending(s3) -> dict:
    return json.loads(s3.objects.get("p/sync/pending.json", b"{}"))


def main() -> int:
    s3 = FakeS3()
    with tempfile.TemporaryDirectory() as tmp:
        mod = load(Path(tmp), s3)
        mod.SEQ_FILE.write_text("1\n")
        run(mod, "--mark-pending")
        check(pending(s3) == {"pending": True, "seq": 1, "events": ["2026_New"]},
              "--mark-pending sets pending with the run's number and events")
        check("p/sync/listing.parquet" not in s3.objects, "--mark-pending uploads no state file")
        run(mod)
        check(pending(s3) == {"pending": False, "seq": 1, "events": []} and "p/sync/listing.parquet" in s3.objects,
              "the full upload writes the state and clears pending")
    with tempfile.TemporaryDirectory() as tmp:
        mod = load(Path(tmp), s3)
        mod.SEQ_FILE.write_text("2\n")
        run(mod, "--mark-pending")
        del s3.objects["p/sync/listing.parquet"]
        # Run 2's commit failed. A rerun of run 1's state job must not roll back.
        old = load(Path(tmp) / "old", s3)
        old.SEQ_FILE.write_text("1\n")
        run(old)
        check(pending(s3)["pending"] and pending(s3)["seq"] == 2 and "p/sync/listing.parquet" not in s3.objects,
              "an older run's state job uploads nothing over a newer run's flag")
        run(old, "--progress-only")
        check(pending(s3)["events"] == ["2026_New"], "an older progress-only job keeps the newer flag's events")
        prog = load(Path(tmp) / "prog", s3)
        prog.SEQ_FILE.write_text("3\n")
        prog.OUT["events.json"].unlink()
        run(prog, "--progress-only")
        check(pending(s3) == {"pending": True, "seq": 3, "events": ["2026_New"]},
              "a newer progress-only upload keeps the live flag's events")
    with tempfile.TemporaryDirectory() as tmp:
        mod = load(Path(tmp), FakeS3())
        check(not mod.SEQ_FILE.exists(), "no sequence file before a by-hand publish")
        s3b = FakeS3()
        s3b.objects["p/sync/pending.json"] = json.dumps({"pending": False, "seq": 7}).encode()
        mod.publish.s3_client = lambda session, c: s3b
        run(mod, "--mark-pending")
        check(pending(s3b)["seq"] == 8 and mod.SEQ_FILE.read_text().strip() == "8",
              "a by-hand publish takes the next number and keeps it for its later uploads")
    if failures:
        print(f"\n{len(failures)} failed")
        return 1
    print("\nall publish_state tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
