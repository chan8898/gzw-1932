"""Check that even plates made earlier in the branch match the final camera curves."""

import json
import sys
from math import dist, radians
from pathlib import Path

from mathutils import Euler

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from gzw.camera import sample
from gzw.edit import indices
from gzw.model import load_project


def verify_camera(shot, p):
    f = p["frame"]
    (x, y, z), yaw, pitch, roll, shift, focus, stop, lens = sample(shot, f)
    if shot["region"] == "xiying" and x < 16:
        z += 3 + min(1, max(0, -x / 600))
    expected = Euler((radians(90 + pitch), 0, radians(-yaw)))
    expected.rotate_axis("Z", radians(roll))
    assert dist((x, y, z), p["camera"]) < 0.00005
    assert dist(expected, p["rotation_xyz_rad"]) < 0.000002
    assert (
        dist(
            (lens, focus, shift, stop),
            [p[k] for k in ("lens_mm", "focus", "shift_y", "fstop")],
        )
        < 0.000005
    )
    assert p["actor_frame"] == (max(0, f - 942) if shot["id"] == "S06" else f)


def audit():
    count = 0
    for q in load_project().film["shots"]:
        if q["region"] == "2D":
            continue
        tag = q["id"]
        n = q["duration_s"] * 24
        keys = (0, n // 2, n - 1)
        requests = [
            (i, "trial", "preview" if i in keys else "smoke") for i in indices(tag, n)
        ]
        requests.extend((i, "evidence", "preview") for i in keys)
        if tag in ("S06", "S07"):
            requests.extend(
                (i, "gray", "smoke")
                for i in (range(891, 960) if tag == "S06" else range(69))
            )
        for f, mode, preset in requests:
            file = ROOT / "out/T5" / q["region"] / f"{tag}_{mode}_{preset}_{f:04}.json"
            p = json.loads(file.read_text())["params"]
            assert (p["shot"], p["frame"], p["mode"], p["preset"], p["region"]) == (
                tag,
                f,
                mode,
                preset,
                q["region"],
            )
            try:
                verify_camera(q, p)
            except AssertionError as exc:
                raise AssertionError(file.name) from exc
            count += 1
        print("PASS camera audit", tag, len(requests), flush=True)
    assert count == 435
    print(
        "PASS all",
        count,
        "film and seam plates match final optics, transform and actor clock",
    )


if __name__ == "__main__":
    audit()
