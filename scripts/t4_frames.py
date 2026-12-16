"""T4. Reopen the actual blend for every batch. No final preset."""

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
from gzw_bl.scene import OVERVIEWS, digest, manifest


def main(batch):
    s = bpy.context.scene
    assert bpy.app.version == (4, 3, 2) and s.render.engine == "CYCLES" and s.cycles.device == "CPU"
    project = load_project()
    assert s["manifest_hash"] == manifest(s)["hash"]
    records = {o["id"]: o for o in project.scenes["chikan"]["objects"]}
    assert s["data_hash"] == digest([project.common, records, project.film])
    sha = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    shots = {q["id"]: q for q in project.film["shots"]}
    s.cycles.max_bounces = 4
    s.cycles.diffuse_bounces = 2
    s.cycles.glossy_bounces = 2
    s.cycles.transmission_bounces = 4

    def frame(name, q, f, mode="gray", preset="preview"):
        evidence_view.apply(s, mode)
        spec = project.film["render_presets"][preset]
        s.render.resolution_x, s.render.resolution_y = spec["size"]
        s.cycles.samples = spec["spp"]
        s.view_layers[0].cycles.denoising_store_passes = preset == "preview"
        args = Namespace(
            shot="QA" if q == "QA" else name,
            mode=mode,
            preset=preset,
            stage="T4/" + name,
            force=False,
        )
        render(s, args, q, f, sha)
        print("RSS_KIB", name, resource.getrusage(resource.RUSAGE_SELF).ru_maxrss, flush=True)

    if batch == "street":
        for name, hero in (("S07", 623), ("S05", 288), ("S06", 336)):
            q = shots[name]
            n = q["duration_s"] * 24
            frame(name, q, hero)
            frame(name, q, hero, "evidence")
            for f in (0, n // 2, n - 1):
                if f != hero:
                    frame(name, q, f)
    elif batch == "motion":
        for f in range(504, 576, 3):
            frame("Crossing", shots["S07"], f, preset="smoke")
    elif batch == "details":
        for name, x, y, eye, yaw, pitch, lens, mode in [
            ("Pier4", 1.6, 0, 1.52, 270, 13, 32, "gray"),
            ("Pier5", 1.6, -46, 1.52, 270, 13, 32, "gray"),
            ("Red", 1.7, 1.1, 1.65, 253, 20, 24, "trial"),
            ("Arcade", 1.3, 24, 1.63, 332, 13, 27, "gray"),
            ("Bays", -2.25, 16, 1.62, 88, 23, 23, "trial"),
        ]:
            keys = [
                {"t": t, "loc": [x, y, eye], "heading_deg": yaw, "pitch_deg": pitch} for t in (0, 1)
            ]
            q = {
                "id": name,
                "camera": {"keys": keys, "lens_mm": lens, "shift_y": 0, "focus_m": 10, "f_stop": 8},
            }
            frame(name, q, 0, mode)
    elif batch in ("survey", "landings"):
        extras = [
            ("Grove", (-14, -5.5, 5.5), (1, 0.22, 1.75), 34, 0.1, 5000, "trial"),
            ("Well", (-16, -46.0, 4.4), (0, -0.28, 2.1), 28, 0.1, 5000, "trial"),
            ("Stone", (-14, 0, 2.6), (0.42, 0.04, 1), 4.5, 0.1, 5000, "trial"),
        ]
        for name, target, direction, width, near, far, mode in (
            extras
            if batch == "landings"
            else [
                ("District", (85, 0, 0), (1, -0.21, 1.48), 650, 0.1, 5000, "gray"),
                ("Court", (-10, 10.2, 6.9), (1, -0.1, 0.13), 27, 939, 5000, "gray"),
                ("Bell", (-10.1, 10.2, 11.57), (1, -0.62, 0.34), 10, 940, 5000, "gray"),
                ("Plan", (-29, 8.24, 0), (0, -0.0001, 1), 32, 0.1, 5000, "evidence"),
                ("Section", (-29, 8.24, 6.2), (0, -1, 0), 32, 949.8, 952.3, "evidence"),
            ]
        ):
            OVERVIEWS["chikan"] = (target, Vector(direction).normalized(), width)
            s.camera.data.clip_start = near
            s.camera.data.clip_end = far
            frame(name, "QA", 0, mode)
    else:
        raise ValueError(batch)


if __name__ == "__main__":
    main(sys.argv[-1])
