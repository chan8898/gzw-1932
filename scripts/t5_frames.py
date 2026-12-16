"""Cycles CPU plates for contact sheets, animatic and the real-time seam test."""

import sys, subprocess
from argparse import Namespace
from pathlib import Path
import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
from gzw.model import load_project
from gzw_bl import evidence_view
from gzw_bl.scene import manifest, input_hash
from render_shot import render

s = bpy.context.scene
p = load_project()
assert (
    s["data_hash"] == input_hash(p, s["region"])
    and manifest(s)["hash"] == s["manifest_hash"]
)
assert (
    bpy.app.version == (4, 3, 2)
    and s.render.engine == "CYCLES"
    and s.cycles.device == "CPU"
)
rev = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
seq = {q["id"]: q for q in p.film["shots"] if q["region"] == s["region"]}
s.cycles.max_bounces = 4
s.cycles.diffuse_bounces = s.cycles.glossy_bounces = 2
s.cycles.transmission_bounces = 4
s.render.use_persistent_data = True


def plate(name, frame, mode="trial", preset="preview"):
    cfg = p.film["render_presets"][preset]
    s.render.resolution_x, s.render.resolution_y = cfg["size"]
    s.cycles.samples = cfg["spp"]
    s.view_layers[0].cycles.denoising_store_passes = preset == "preview"
    evidence_view.apply(s, mode)
    render(
        s,
        Namespace(stage="T5", shot=name, mode=mode, preset=preset, force=False),
        seq[name],
        frame,
        rev,
    )


batch = sys.argv[-1]
if batch == "seam":
    for k in range(-51, 69):
        if k < 18:
            plate("S06", 942 + k, "gray", "smoke")
        if k >= 0:
            plate("S07", k, "gray", "smoke")
elif batch == "animatic":
    from gzw.edit import indices

    for name, q in seq.items():
        n = q["duration_s"] * 24
        for f in indices(name, n):
            if f not in (0, n // 2, n - 1):
                plate(name, f, "trial", "smoke")
elif batch == "sheets":
    for name, q in seq.items():
        n = q["duration_s"] * 24
        for mode in ("trial", "evidence"):
            for frame in (0, n // 2, n - 1):
                plate(name, frame, mode)
else:
    raise ValueError(batch)
