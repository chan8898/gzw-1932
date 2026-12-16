"""Optional archive audit. Run on the saved C file at 66fe666, never as a release bypass."""

import csv
import sys
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests_blender")]
import t4_required

from gzw_bl.scene import manifest

s = bpy.context.scene
assert s.get("trial") is None and s.get("layout") is None
assert manifest(s)["hash"] == s["manifest_hash"]
with (ROOT / "docs/T4_LOTS.csv").open() as f:
    old = list(csv.DictReader(f))
rows = t4_required.audit(s)
assert len(rows) == len(old) == 84
for actual, want in zip(rows, old, strict=True):
    assert {k: str(v) for k, v in actual.items()} == want, (actual, want)
failed = [r for r in rows if r["status"] == "HOLD"]
assert len(failed) == 40
assert sum(bool(r["upper_access_overlap"]) for r in failed) == 14
try:
    t4_required.gate(failed)
except AssertionError as exc:
    assert "40 unapproved" in str(exc)
    print(
        "PASS C historical measurements 84/84 identical, 14 overlaps, old gate rejected",
        exc,
    )
else:
    raise AssertionError("archived C unexpectedly passed")
try:
    t4_required.identity(s)
except ValueError as exc:
    assert "unauthorized" in str(exc)
    print("PASS C cannot enter D release")
else:
    raise AssertionError("unauthorized C accepted")
