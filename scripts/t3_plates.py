"""Generate separate specimen stills; sample three seconds of cart movement at 8 Hz."""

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
from gzw_bl.specimens import MOTION, PLATES, make


def main():
    assert bpy.app.version == (4, 3, 2)
    project = load_project()
    sha = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    draft = sys.argv[-1] == "draft"
    for name in PLATES:
        s, shot = make(project, name)
        print("SPECIMEN", name, s["manifest_hash"], flush=True)
        for preset in (
            ["smoke"] if draft else ["preview", "smoke"] if name == "Pull" else ["preview"]
        ):
            mode = "trial" if name in ("Terminalia", "Garden", "Banyan") else "gray"
            evidence_view.apply(s, mode)
            spec = project.film["render_presets"][preset]
            s.render.resolution_x, s.render.resolution_y = spec["size"]
            s.cycles.samples = spec["spp"]
            s.view_layers[0].cycles.denoising_store_passes = preset == "preview"
            args = Namespace(shot=name, mode=mode, preset=preset, stage="T3_QA", force=draft)
            frames = [0, 6, 12] if name in MOTION else [0]
            if draft:
                frames = [0]
            elif preset == "smoke":
                frames = range(0, 72, 3)
                # Centred tracking view, identical speed to axle, no lens changes.
                shot["camera"]["keys"][1]["loc"][1] += 1.22 * 3
                args.shot = "Tracking"
            for f in frames:
                render(s, args, shot, f, sha)
                print(
                    "RSS_KIB",
                    name,
                    preset,
                    f,
                    resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                    flush=True,
                )


if __name__ == "__main__":
    main()
