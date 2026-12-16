"""Inspect the same facade junctions in the approved and repaired scenes."""

import argparse
import json
import subprocess
import sys
from math import atan2, degrees, hypot
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
from render_shot import render

from gzw_bl import evidence_view
from gzw_bl.scene import manifest

BASE = "05e6b6f83d9fec60ac06b22f661a3bff38336e2f"
POINTS = {
    "B01": (-9, 9, -16, 15, 2, 7, 50),
    "B02": (-14, -11, -16.2, -15.2, 2, 13, 42),
    "B06": (-248, 1, -253, 8, 2.6, 23, 53),
}


def main():
    phase = sys.argv[-1]
    assert phase in ("before", "after")
    s = bpy.context.scene
    assert bpy.app.version == (4, 3, 2) and s.render.engine == "CYCLES" and s.cycles.device == "CPU"
    sha = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    if phase == "before":
        record = json.loads(
            subprocess.check_output(["git", "show", BASE + ":docs/T2_RENDER_RECORD.json"], cwd=ROOT)
        )
        assert s["manifest_hash"] == record["manifest"]
    assert manifest(s)["hash"] == s["manifest_hash"]
    assert (s.render.resolution_x, s.render.resolution_y, s.cycles.samples) == (960, 540, 16)
    s.view_layers[0].cycles.denoising_store_passes = True
    evidence_view.apply(s, "gray")
    for name, (x, y, u, v, z, pitch, lens) in POINTS.items():
        key = name + "_" + phase
        args = argparse.Namespace(stage="T2", shot=key, mode="gray", preset="preview", force=False)
        keys = [
            {
                "loc": [x, y, z],
                "t": t,
                "heading_deg": degrees(atan2(u - x, v - y)) % 360,
                "pitch_deg": pitch,
            }
            for t in (0, 1)
        ]
        shot = {
            "id": key,
            "camera": {
                "lens_mm": lens,
                "shift_y": 0,
                "f_stop": 8,
                "focus_m": hypot(u - x, v - y),
                "keys": keys,
            },
        }
        render(s, args, shot, 0, sha)


if __name__ == "__main__":
    main()
