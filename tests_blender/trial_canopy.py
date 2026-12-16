"""Further isolated U counterfactual. Raise one tree. No removal or XY relocation."""

import sys
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests_blender")]
from test_chikan import chamber
from test_trial import optics, passage

from gzw.model import load_project
from gzw_bl.chikan_trial import shots, uncertain
from gzw_bl.scene import manifest, save


def make(origin, which):
    bpy.ops.wm.open_mainfile(filepath=str(origin))
    s = bpy.context.scene
    assert s.get("trial", "C") + "H" == which and s["manifest_hash"] == manifest(s)["hash"]
    parts = [o for o in s.objects if o.get("tree") == "T_ck.0"]
    assert len(parts) == 3
    for o in parts:
        o.scale.z *= 1.39
        uncertain(o)
        o["trial"] = which
    s["trial"] = which
    return s


if __name__ == "__main__":
    seq = shots(load_project())
    for label, origin in [("CH", "chikan_1932.blend"), ("AH", "T4A/11.0/isolated.blend")]:
        src = ROOT / "build" / origin
        output = ROOT / "build/T4A" / label / "isolated.blend"
        info = save(make(src, label), output)
        assert manifest(make(src, label)) == info
        bpy.ops.wm.open_mainfile(filepath=str(output))
        s = bpy.context.scene
        assert manifest(s) == info
        print(label, "repeat+reload", info["hash"], flush=True)
        chamber(s)
        assert passage(s, label) == 0
        optics(s, seq, label)
