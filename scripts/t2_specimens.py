"""Isolated nonhistorical test plates. This script never saves a Blender scene."""

import argparse
import subprocess
import sys
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests_blender"), str(ROOT / "scripts")]
from render_shot import render
from test_variants import check

from gzw.model import load_project
from gzw_bl import evidence_view, sky
from gzw_bl.scene import digest, manifest, pose
from gzw_bl.units import Parts


def preview(site, key, changes):
    s = site.scene
    s["region"], s["year"] = "xiying", 1932
    s["data_hash"] = digest(["TEST ONLY", site.records])
    s.render.engine = "CYCLES"
    s.cycles.device = "CPU"
    s.cycles.use_denoising = False
    s.cycles.use_adaptive_sampling = False
    s.cycles.seed = site.common["global_seed"]
    s.cycles.samples = 16
    s.render.fps = 24
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 960, 540, 100
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = "AgX - Medium High Contrast"
    s.display_settings.display_device = "sRGB"
    s.view_layers[0].cycles.denoising_store_passes = True
    sky.build(site)
    ground = Parts()
    ground.box(-250, 250, -250, 250, 2.5, s.objects[key]["ground_z"])
    site.put("land_xy", "floor", ground, "stone", approx=True)
    evidence_view.apply(s, "gray")
    data = bpy.data.cameras.new("Test")
    s.camera = bpy.data.objects.new("Test", data)
    s.collection.objects.link(s.camera)
    if key == "B01":
        suffix = "arch" if changes["veranda_support"] == "券" else "square"
        tag = "QA_B01_" + str(changes["bays_front"]) + "_" + suffix
        x, y, heading, lens, shift = -31, -16, 0, 31, 0.14
    else:
        tag = "QA_B03_" + str(changes["floors"])
        x, y, heading, lens, shift = 15, 60, 270, 26, 0.07
    keys = [{"t": t, "loc": [x, y, 2], "heading_deg": heading, "pitch_deg": 0} for t in (0, 1)]
    shot = {
        "id": tag,
        "camera": {"lens_mm": lens, "shift_y": shift, "f_stop": 8, "focus_m": 33, "keys": keys},
    }
    pose(s, shot, 0)
    s["manifest_hash"] = manifest(s)["hash"]
    sha = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    args = argparse.Namespace(
        stage="specimens", shot=tag, mode="gray", preset="preview", force=False
    )
    render(s, args, shot, 0, sha)


if __name__ == "__main__":
    assert bpy.app.version == (4, 3, 2)
    check(load_project(), preview)
