"""Solve the 2D problem before constructing only the top-ranked candidate twice."""

import json
import sys
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from gzw.chikan_d import cameras, shortlist
from gzw.model import load_project
from gzw_bl.chikan_d import candidate
from gzw_bl.scene import manifest, save

path = ROOT / "build/T4D/isolated.blend"
out = ROOT / "out/T4D"
out.mkdir(parents=True, exist_ok=True)
plans = shortlist()
p = plans[0]
summary = {
    "feasible": len(plans),
    "top": p,
    "next": [{k: v for k, v in q.items() if k != "lots"} for q in plans[1:3]],
    "cameras": {
        name: q["camera"]
        for name, q in cameras(load_project().film, p["shift"]).items()
    },
}
(out / "solution.json").write_text(
    json.dumps(summary, ensure_ascii=False, indent=2) + "\n"
)
print("2D", len(plans), p["direct"], p["links"], p["shift"], p["gap"], flush=True)
first = save(candidate(), path)
assert manifest(candidate()) == first
bpy.ops.wm.open_mainfile(filepath=str(path))
assert manifest(bpy.context.scene) == first
print(
    "PASS repeat + reload D", first["hash"], len(first["objects"]), first["triangles"]
)
