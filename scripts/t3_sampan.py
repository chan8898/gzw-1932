"""Identical QA camera for both hulls and a fixed stern view for two cycles."""

import sys
from argparse import Namespace
from math import atan2, degrees, hypot
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
from render_shot import render

from gzw.model import load_project
from gzw_bl import evidence_view
from gzw_bl.specimens import make


def main(label, revision):
    assert bpy.app.version == (4, 3, 2) and label in ("Before", "After")
    project = load_project()
    s, shot = make(project, "Sampan")

    def plate(name, x, y, eye, center, height, lens, frames, preset="preview", mode="gray"):
        camera = shot["camera"]
        distance = hypot(x, y - center)
        camera.update(lens_mm=lens, focus_m=hypot(distance, height - eye))
        for key in camera["keys"]:
            key.update(
                loc=[x, y, eye - 3],
                heading_deg=degrees(atan2(-x, center - y)) % 360,
                pitch_deg=degrees(atan2(height - eye, distance)),
            )
        spec = project.film["render_presets"][preset]
        s.render.resolution_x, s.render.resolution_y = spec["size"]
        s.cycles.samples = spec["spp"]
        s.view_layers[0].cycles.denoising_store_passes = preset == "preview"
        evidence_view.apply(s, mode)
        args = Namespace(shot=name, mode=mode, preset=preset, force=False, stage="T3_scull")
        for frame in frames:
            render(s, args, shot, frame, revision)

    plate(label, 8, -5, 2.7, -0.75, 0.8, 37, [0])
    if label == "After":
        stern = (5, -8, 2.7, -2.60, 0.72, 47)
        plate("Stern", *stern, [9, 27])
        plate("Stern", *stern, [9], mode="evidence")
        plate("Scull", *stern, range(0, 72, 3), preset="smoke")


if __name__ == "__main__":
    main(*sys.argv[-2:])
