"""blender -b --factory-startup --python-exit-code 1 -P scripts/build_scene.py -- ..."""

import argparse
import resource
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from gzw.model import REGIONS
from gzw_bl.scene import build, save

start = time.monotonic()
parser = argparse.ArgumentParser()
parser.add_argument("--year", type=int, required=True)
parser.add_argument("--region", choices=REGIONS, required=True)
parser.add_argument("--out", required=True, type=Path)
parser.add_argument("--tide", type=float)
args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :])
info = save(build(args.region, args.year, args.tide), args.out)
print(
    "BUILT",
    info["region"],
    len(info["objects"]),
    info["triangles"],
    info["hash"],
    round(time.monotonic() - start, 3),
)
print("BUILD_PEAK_KIB", info["region"], resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
