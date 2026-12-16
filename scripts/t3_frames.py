"""Re-render approved T2 and new street at identical poses. Preview stills only."""

import json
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


def main():
    s = bpy.context.scene
    assert bpy.app.version == (4, 3, 2) and s.cycles.device == "CPU" and s.render.engine == "CYCLES"
    assert s["manifest_hash"] == manifest(s)["hash"]
    sha = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    before = sys.argv[-1] == "before"
    if before:
        assert (
            s["manifest_hash"]
            == json.loads((ROOT / "docs/T2_RENDER_RECORD.json").read_text())["manifest"]
        )
    s.view_layers[0].cycles.denoising_store_passes = True
    assert (s.render.resolution_x, s.render.resolution_y, s.cycles.samples) == (960, 540, 16)
    for name in ["S02"] if before else ["S02", "S03c", "S03a", "S03b"]:
        shot = next(o for o in load_project().film["shots"] if o["id"] == name)
        n = shot["duration_s"] * 24
        for mode in ["gray"] if before else ["gray", "evidence"]:
            evidence_view.apply(s, mode)
            args = Namespace(
                shot="T2_S02" if before else name,
                mode=mode,
                preset="preview",
                stage="T3",
                force=False,
            )
            for f in [n - 1] if before or mode == "evidence" else [n - 1, 0, n // 2]:
                render(s, args, shot, f, sha)
                print(
                    "RSS_KIB",
                    name,
                    mode,
                    f,
                    resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                    flush=True,
                )


if __name__ == "__main__":
    main()
