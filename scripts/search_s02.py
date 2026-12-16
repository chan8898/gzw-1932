"""Evaluate bounded S02 candidates against geometry. Print the winning YAML fields."""

import sys
from copy import deepcopy
from math import dist
from pathlib import Path

import bpy

root = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(root), str(root / "tests_blender")]
from test_composition import sample, verify

from gzw.model import load_project

shot = deepcopy(next(q for q in load_project().film["shots"] if q["id"] == "S02"))
spec = shot["camera"]
for loc, heading, lens in [([7, -13, 1.6], 295, 35)] + [
    ([7, y, z], 301, 32) for z in [1.6, 2.2, 2.6, 2.85, 2.95, 3] for y in [-15.6, -15.4, -15.8]
]:
    if dist(loc, [7, -13, 1.6]) > 3 or abs(heading - 295) > 8 or not 28 <= lens <= 40:
        continue
    for k in spec["keys"][1:]:
        k["loc"] = loc
        if k["t"] >= 17:
            k["heading_deg"] = heading
    spec["lens_mm"] = lens
    result = sample(bpy.context.scene, shot)
    print("TRY", loc, result["blocked"], result["clock_hits"])
    try:
        verify(result)
    except AssertionError:
        continue
    print("SELECT", spec, result)
    break
else:
    raise RuntimeError("No passing S02 candidate")
