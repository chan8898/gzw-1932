"""Cycles review frames only. C and A share every paired camera."""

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

from gzw.model import load_project
from gzw_bl import evidence_view
from gzw_bl.chikan_trial import alignment, shots
from gzw_bl.scene import OVERVIEWS, manifest

SURVEY = {
    "City": ((45, -10, 4), (1, -0.21, 1.45), 570, "gray"),
    "Pair": ((-35, 3, 6), (0.3, -0.22, 1.6), 48, "trial"),
    "Panorama": ((-39, -20, 5), (0.48, 0, 1.7), 239, "trial"),
    "Plan": ((-39, 8.24, 0), (0, 0, 1), 32, "evidence"),
    "Section": ((-39, 8.24, 6.2), (0, -1, 0), 32, "gray"),
    "Pier4": ((-22, 0, 5), (0, -0.31, 1.65), 43, "trial"),
    "Pier5": ((-22, -46, 5), (0, -0.31, 1.65), 43, "trial"),
    "Lane": ((-25, 27, 6), (0, -0.31, 1.65), 42, "trial"),
    "Street": ((-39, 6, 6), (0.35, -0.75, 1.25), 45, "trial"),
}


def main(which):
    s = bpy.context.scene
    assert bpy.app.version == (4, 3, 2) and s.render.engine == "CYCLES" and s.cycles.device == "CPU"
    assert s["manifest_hash"] == manifest(s)["hash"]
    region = s.get("trial", "C")
    assert (which == "C") == (region == "C")
    assert (which == "canopy") == (region in ("AH", "CH"))
    sha = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    film = load_project()
    seq = shots(film)
    s.cycles.max_bounces = 4
    s.cycles.diffuse_bounces = s.cycles.glossy_bounces = 2
    s.cycles.transmission_bounces = 4

    def frame(label, q, n, mode="gray", preset="preview"):
        meta = film.film["render_presets"][preset]
        s.render.resolution_x, s.render.resolution_y = meta["size"]
        s.cycles.samples = meta["spp"]
        s.view_layers[0].cycles.denoising_store_passes = preset == "preview"
        evidence_view.apply(s, mode)
        args = Namespace(
            stage="T4A/" + region + label,
            shot="QA" if q == "QA" else q["id"],
            mode=mode,
            preset=preset,
            force=label == "Section",
        )
        render(s, args, q, n, sha)
        print(
            "RSS_KIB",
            region,
            label,
            n,
            resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            flush=True,
        )

    if which == "canopy":
        frame("Align", alignment(seq["S05"]), 575)
        return
    if which == "motion":
        for f in range(432, 504, 3):
            frame("Motion", seq["S07"], f, preset="smoke")
        return
    if which in ("C", "views"):
        frame("Align", alignment(seq["S05"]), 575)
        if which == "views":
            frame("Align", alignment(seq["S05"]), 575, "evidence")
            frame("Down", seq["S06"], 336)
            frame("Hold", seq["S07"], 623)
            frame("Hold", seq["S07"], 623, "evidence")
            return
    for label, (target, look, width, mode) in SURVEY.items():
        if which == "section" and label != "Section":
            continue
        if which == "C" and label not in ("City", "Pair"):
            continue
        OVERVIEWS["chikan"] = (target, Vector(look).normalized(), width)
        s.camera.data.clip_start, s.camera.data.clip_end = (
            (949.8, 952.8) if label == "Section" else (0.1, 5000)
        )
        frame(label, "QA", 0, mode)


if __name__ == "__main__":
    main(sys.argv[-1])
