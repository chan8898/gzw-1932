"""No write path to the canonical build directory or scene YAML."""

import resource
import sys
import time
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from gzw_bl.chikan_trial import candidate
from gzw_bl.scene import manifest, save

if __name__ == "__main__":
    shift = float(sys.argv[-1])
    start = time.monotonic()
    path = ROOT / "build/T4A" / str(shift) / "isolated.blend"
    info = save(candidate(shift), path)
    bpy.ops.wm.open_mainfile(filepath=str(path))
    assert manifest(bpy.context.scene) == info
    print(
        "RELOAD A",
        shift,
        info["hash"],
        len(info["objects"]),
        info["triangles"],
        round(time.monotonic() - start, 3),
        resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
    )
