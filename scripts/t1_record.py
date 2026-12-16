"""Verify every T1 mobile preview against the source frame metadata before publishing."""

import hashlib
import json
import subprocess
from pathlib import Path

from PIL import Image, ImageStat

ROOT = Path(__file__).resolve().parents[1]
PREVIEWS = ROOT / "previews/T1"


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    sha = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    record = {"commit": sha, "scenes": {}, "frames": {}, "gallery": {}}
    for region in ("xiying", "xichi_road", "chikan"):
        info = json.loads((ROOT / "build" / (region + "_manifest.json")).read_text())
        record["scenes"][region] = {
            "manifest": info["hash"],
            "objects": len(info["objects"]),
            "triangles": info["triangles"],
        }
        for path in sorted((ROOT / "out/T1" / region).glob("*.json")):
            data = json.loads(path.read_text())
            p = data["params"]
            if p["commit"] != sha:
                continue
            if p["manifest"] != info["hash"] or sha256(path.with_suffix(".png")) != data["sha256"]:
                raise ValueError("Stale T1 frame " + path.name)
            record["frames"][region + "/" + path.stem] = data

    def include(name, frames):
        path = PREVIEWS / (name + ".jpg")
        if not all(f in record["frames"] for f in frames):
            raise ValueError("Missing source for " + name)
        with Image.open(path) as image:
            size = (1800, 338) if name.endswith("_sheet") else (960, 540)
            if name.startswith("ref_"):
                size = (1920, 540)
            if image.size != size or image.format != "JPEG" or path.stat().st_size > 400000:
                raise ValueError(path)
            if ImageStat.Stat(image.convert("L")).stddev[0] < 2:
                raise ValueError("Blank image " + name)
        record["gallery"][path.name] = {
            "frames": frames,
            "sha256": sha256(path),
            "bytes": path.stat().st_size,
        }

    for region in record["scenes"]:
        include(region + "_overview", [region + "/QA_white_preview_0000"])
    for region, shot, frame in [("xiying", "S02", 575), ("chikan", "S05", 288)]:
        for mode in ("white", "evidence"):
            include(f"{shot}_{mode}", [f"{region}/{shot}_{mode}_preview_{frame:04d}"])
        include(shot + "_sheet", [f"{region}/{shot}_white_preview_{n:04d}" for n in (0, 288, 575)])
    include("ref_S02_vs_SP02", ["xiying/S02_white_preview_0575"])
    include("ref_S07_vs_SP04", ["chikan/S07_white_preview_0623"])
    (ROOT / "docs/T1_RENDER_RECORD.json").write_text(json.dumps(record, indent=2) + "\n")
    print("Verified", len(record["gallery"]), "JPEGs", sha)


if __name__ == "__main__":
    main()
