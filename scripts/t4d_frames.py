"""Render D only. Paired C and A are original hash-verified review frames."""

import resource
import subprocess
import sys
from argparse import Namespace
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
from render_shot import render
from t4a_frames import SURVEY

from gzw.chikan_d import cameras
from gzw.model import load_project
from gzw_bl import evidence_view
from gzw_bl.scene import OVERVIEWS, manifest

s = bpy.context.scene
assert s["trial"] == "D" and manifest(s)["hash"] == s["manifest_hash"]
assert (
    bpy.app.version == (4, 3, 2)
    and s.render.engine == "CYCLES"
    and s.cycles.device == "CPU"
)
rev = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
film = load_project().film
shots = cameras(film, s["shift_m"])
s.cycles.max_bounces = 4
s.cycles.diffuse_bounces = s.cycles.glossy_bounces = 2
s.cycles.transmission_bounces = 4


def frame(name, shot="QA", n=0, mode="gray", preset="preview"):
    meta = film["render_presets"][preset]
    s.render.resolution_x, s.render.resolution_y = meta["size"]
    s.cycles.samples = meta["spp"]
    s.view_layers[0].cycles.denoising_store_passes = preset == "preview"
    evidence_view.apply(s, mode)
    args = Namespace(
        stage="T4D/" + name, shot=shot, mode=mode, preset=preset, force=False
    )
    render(s, args, shots.get(shot, "QA"), n, rev)
    print(
        "RSS_KIB",
        name,
        n,
        resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        flush=True,
    )


if sys.argv[-1] == "section":
    # Clip just south of the target line and retain both north wall returns.
    OVERVIEWS["chikan"] = ((-42.25, 8.24, 6.2), Vector((0, -1, 0)), 32)
    s.camera.data.clip_start, s.camera.data.clip_end = 949.85, 953.55
    frame("Cut")
elif sys.argv[-1] == "evidence":
    frame("StreetGrade", "S05", 192, "evidence")
    frame("DownGrade", "S06", 624, "evidence")
else:
    for name, (target, look, width, mode) in {
        "Pair": SURVEY["Pair"],
        "District": ((7, -18, 6), (1, -0.5, 1.36), 320, "trial"),
        "Plan": ((-42.25, 8.24, 5), (0, 0, 1), 32, "trial"),
        "Network": ((-27, -20, 5), (0.001, 0, 1), 218, "gray"),
        "Section": ((-42.25, 8.24, 6.2), (0, -1, 0), 32, "gray"),
    }.items():
        OVERVIEWS["chikan"] = (target, Vector(look).normalized(), width)
        s.camera.data.clip_start, s.camera.data.clip_end = (
            (949.8, 952.8) if name == "Section" else (0.1, 5000)
        )
        frame(name, mode=mode)
    s.camera.data.clip_start, s.camera.data.clip_end = 0.1, 5000
    frame("Street", "S05", 192, "trial")
    frame("Entry", "S05", 575)
    frame("Down", "S06", 624)
    frame("Hold", "S07", 623)
    frame("Grade", "S07", 623, "evidence")
    for shot, start in [("S05", 480), ("S06", 672), ("S07", 240)]:
        for n in range(start, start + 72, 3):
            frame("Motion", shot, n, preset="smoke")
