"""Bounded sensitivity check only. Do not change the historical shot when sampling."""

import sys
from copy import deepcopy
from math import dist
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests_blender")]
from test_composition import sample, verify

from gzw.model import load_project
from gzw_bl.scene import manifest


def main():
    scene = bpy.context.scene
    assert manifest(scene)["hash"] == scene["manifest_hash"]
    shot = deepcopy(next(s for s in load_project().film["shots"] if s["id"] == "S02"))
    tested = 0
    accepted = []
    for x in (5, 6, 7, 8, 9):
        for y in (-15.8, -15.6, -15.4, -15, -14.5, -14, -13):
            for z in (2.6, 2.85, 3):
                loc = [x, y, z]
                if dist(loc, [7, -13, 1.6]) > 3:
                    continue
                for k in shot["camera"]["keys"][1:]:
                    k["loc"] = loc
                result = sample(scene, shot)
                tested += 1
                try:
                    verify(result)
                except AssertionError:
                    continue
                accepted.append(
                    (result["treads"], loc, result["risers"], result["rail"], result["blocked"])
                )
    assert accepted
    print(
        "AUDIT tested",
        tested,
        "accepted",
        len(accepted),
        "best tread, pose, riser, rail, external",
        max(accepted),
    )
    print("AUDIT most tread+riser hits", max(a + c for a, _, c, _, _ in accepted))


if __name__ == "__main__":
    main()
