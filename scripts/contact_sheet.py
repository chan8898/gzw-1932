"""Assemble the actual PNGs without labels inside the frames. Captions live in Markdown."""

import argparse
import hashlib
import json
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from gzw.model import load_project

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "previews/T1"


def read(region, shot, mode, frame):
    path = ROOT / "out/T1" / region / f"{shot}_{mode}_preview_{frame:04}.png"
    info = json.loads(path.with_suffix(".json").read_text())
    if hashlib.sha256(path.read_bytes()).hexdigest() != info["sha256"]:
        raise ValueError(path)
    image = Image.open(path)
    if image.size != (960, 540) or image.format != "PNG":
        raise ValueError(path)
    return image.convert("RGB")


def save(image, name, directory=OUT):
    path = directory / (name + ".jpg")
    for q in range(95, 69, -3):
        image.save(path, quality=q, optimize=True, subsampling=0)
        if path.stat().st_size <= 400000:
            print(path.name, path.stat().st_size)
            return
    raise ValueError("Image too large")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--shot", required=True, choices=["S02", "S05", "QA"])
    shot = parser.parse_args().shot
    project = load_project()
    OUT.mkdir(parents=True, exist_ok=True)
    if shot == "QA":
        for region in project.scenes:
            save(read(region, shot, "white", 0), region + "_overview")
        return
    spec = next(q for q in project.film["shots"] if q["id"] == shot)
    region = spec["region"]
    n = spec["duration_s"] * project.film["fps"]
    sheet = Image.new("RGB", (1800, 338))
    for j, t in enumerate((0, n // 2, n - 1)):
        im = read(region, shot, "white", t)
        sheet.paste(im.resize((600, 338), Image.Resampling.LANCZOS), (j * 600, 0))
    save(sheet, shot + "_sheet")
    frame = n - 1 if shot == "S02" else n // 2
    for mode in ("white", "evidence"):
        save(read(region, shot, mode, frame), shot + "_" + mode)


if __name__ == "__main__":
    main()
