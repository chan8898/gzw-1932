"""Short engineering exercise only, never dispatch a whole shot or publish."""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
from farm_chunk import inventory, run
from plan_render import FARM, benchmark, head, manifests

from gzw.farm import plan, read, write
from gzw.model import load_project


def main():
    project = load_project()
    benchmark(project, "S07", "smoke")
    p = plan(
        project,
        "S07",
        manifests(),
        {"S07": read(FARM / "metrics/S07.json")["seconds"]},
        head(),
        "test",
        1,
        clip=[192, 312],
    )
    write(FARM / "render_plan.json", p)
    for j in p["jobs"]:
        run(p, j, project)
    inventory(p, FARM / "chunks")
    records = [read(FARM / "chunks" / j["id"] / "chunk_done.json") for j in p["jobs"]]
    rows = [row for item in records for row in item["frames"]]
    if len({r["sha256"] for r in rows}) != 120:
        raise ValueError("duplicate in moving camera test")
    print("PASS 120 rendered frames", sum(r["seconds"] for r in rows))
    print(json.dumps(p, indent=2))


if __name__ == "__main__":
    main()
