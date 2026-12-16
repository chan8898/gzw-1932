"""Render the three T2 street views and independent, non-film survey viewpoints."""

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

from gzw.model import load_project
from gzw_bl import evidence_view
from gzw_bl.scene import digest, manifest

# x, y, target x and y, focal length, vertical lens shift. All z are relative.
CLOSE = {
    "B01": (-5, -16, -31, 22, 36, 0.105),
    "B02": (-8, 10, -24, -18, 32, 0.105),
    "B03": (15, 60, -24, 60, 28, 0.048),
    "B06": (-254, -15, -262, 12, 28, 0.176),
    "B05": (-518, 6, -567, 0, 28, 0.213),
}


def survey(key):
    x, y, u, v, lens, shift = CLOSE[key]
    heading = degrees(atan2(u - x, v - y)) % 360
    keys = [
        {
            "t": t,
            "loc": [x, y, 2.8 if key == "B01" else 1.85],
            "heading_deg": heading,
            "pitch_deg": 0,
        }
        for t in (0, 1)
    ]
    return {
        "id": key,
        "camera": {
            "keys": keys,
            "lens_mm": lens,
            "f_stop": 8,
            "shift_y": shift,
            "focus_m": hypot(u - x, v - y),
        },
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--before", action="store_true")
    parser.add_argument("--draft", action="store_true")
    parser.add_argument("--only", nargs="+")
    opts = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    film = load_project()
    s = bpy.context.scene
    assert bpy.app.version == (4, 3, 2) and s.render.engine == "CYCLES" and s.cycles.device == "CPU"
    assert s["region"] == "xiying" and manifest(s)["hash"] == s["manifest_hash"]
    if opts.before:
        assert (
            s["manifest_hash"]
            == json.loads((ROOT / "docs/T1_RENDER_RECORD.json").read_text())["scenes"]["xiying"][
                "manifest"
            ]
        )
    else:
        rows = {o["id"]: o for o in film.scenes["xiying"]["objects"]}
        assert digest([film.common, rows, film.film]) == s["data_hash"]
    sha = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    args = argparse.Namespace(stage="T2", preset="preview", force=opts.draft)
    if opts.draft:
        args.preset = "smoke"
    spec = film.film["render_presets"][args.preset]
    s.render.resolution_x, s.render.resolution_y = spec["size"]
    s.cycles.samples = spec["spp"]
    s.view_layers[0].cycles.denoising_store_passes = args.preset == "preview"
    ids = list(CLOSE) if opts.before else ["S02", "S03b", "S03c", *CLOSE]
    for key in opts.only or ids:
        assert key in ids
        args.shot = key
        if key in CLOSE:
            shot = survey(key)
            frames = [0]
        else:
            shot = next(v for v in film.film["shots"] if v["id"] == key)
            n = shot["duration_s"] * 24
            frames = [0, n // 2, n - 1]
        for mode in ["white"] if opts.before else ["gray", "evidence"]:
            args.mode = mode
            evidence_view.apply(s, mode)
            for frame in frames if mode == "gray" and not opts.draft else frames[-1:]:
                render(s, args, shot, frame, sha)
            if opts.draft:
                break


if __name__ == "__main__":
    main()
