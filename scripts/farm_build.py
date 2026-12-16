"""Reconstruct a region from code and compare against the plan before rendering."""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
from plan_render import FARM, manifests

from gzw.farm import read, select
from gzw.model import load_project


def main(task):
    if task.startswith("chunk-"):
        jobs = read(FARM / "render_plan.json")["jobs"]
        (task,) = [j["shot"] for j in jobs if j["id"] == task]
    (shot,) = select(load_project(), task)
    region = shot["region"]
    if region != "2D":
        previous = manifests()[region]
        subprocess.run(
            [
                "blender",
                "-b",
                "--factory-startup",
                "-t",
                "4",
                "--python-exit-code",
                "1",
                "-P",
                "scripts/build_scene.py",
                "--",
                "--region",
                region,
                "--year",
                "1932",
                "--out",
                f"build/{region}_1932.blend",
            ],
            check=True,
            timeout=600,
        )
        if previous != manifests()[region]:
            raise ValueError("manifest mismatch in rebuilt " + region)


if __name__ == "__main__":
    main(sys.argv[1])
