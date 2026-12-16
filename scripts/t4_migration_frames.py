"""Owner review only. Render each side of the incoming S07 overlap on the default file."""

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
from gzw.timing import timeline
from gzw_bl import evidence_view
from gzw_bl.scene import input_hash, manifest

s = bpy.context.scene
project = load_project()
assert s.get("layout") == "D" and s["data_hash"] == input_hash(project, "chikan")
assert s["manifest_hash"] == manifest(s)["hash"]
assert (
    bpy.app.version == (4, 3, 2)
    and s.render.engine == "CYCLES"
    and s.cycles.device == "CPU"
)
film = project.film
seq = {q["id"]: q for q in film["shots"]}
time = {q["id"]: q for q in timeline(film["shots"])["shots"]}
rev = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
s.cycles.max_bounces = 4
s.cycles.diffuse_bounces = s.cycles.glossy_bounces = 2
s.cycles.transmission_bounces = 4


def frame(tag, n, mode="gray", preset="smoke"):
    meta = film["render_presets"][preset]
    s.render.resolution_x, s.render.resolution_y = meta["size"]
    s.cycles.samples = meta["spp"]
    s.view_layers[0].cycles.denoising_store_passes = preset == "preview"
    evidence_view.apply(s, mode)
    args = Namespace(stage="T4M", shot=tag, mode=mode, preset=preset, force=False)
    render(s, args, seq[tag], n, rev)
    print("RSS_KIB", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss, flush=True)


start = time["S07"]["start_frame"]
end = time["S06"]["end_frame"]
assert (start, end) == (3900, 3918)
seen = set()
for f in range(start - 6, end + 6):
    for tag in ("S06", "S07"):
        if time[tag]["start_frame"] <= f < time[tag]["end_frame"]:
            n = f - time[tag]["start_frame"]
            frame(tag, n)
            seen.add((tag, n))
for tag in ("S05", "S06", "S07"):
    length = seq[tag]["duration_s"] * 24
    for n in (0, length // 2, length - 1):
        if (tag, n) not in seen:
            frame(tag, n)
for tag, n in (("S05", 192), ("S06", 624), ("S07", 623)):
    frame(tag, n, "gray", "preview")
    frame(tag, n, "evidence", "preview")
