"""One unchanged T1/T2 region frame for cost measurement, without T4/T5 scene work."""

import resource
import subprocess
import sys
from argparse import Namespace
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
from render_shot import render

from gzw.model import load_project
from gzw_bl import evidence_view
from gzw_bl.scene import manifest

s = bpy.context.scene
assert bpy.app.version == (4, 3, 2) and s.cycles.device == "CPU" and s.render.engine == "CYCLES"
assert manifest(s)["hash"] == s["manifest_hash"]
assert (s.render.resolution_x, s.render.resolution_y, s.cycles.samples) == (960, 540, 16)
s.view_layers[0].cycles.denoising_store_passes = True
name = {"xichi_road": "S04a", "chikan": "S05"}[s["region"]]
shot = next(q for q in load_project().film["shots"] if q["id"] == name)
evidence_view.apply(s, "gray")
args = Namespace(shot=name, mode="gray", preset="preview", stage="T3_probe", force=False)
render(
    s,
    args,
    shot,
    shot["duration_s"] * 12,
    subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
)
print("PROBE_PEAK_KIB", s["region"], resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
