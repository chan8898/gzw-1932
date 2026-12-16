"""QA panel outside the camera frame. Never feed the reference into the scene."""

import argparse
import subprocess
from pathlib import Path

from contact_sheet import read, save
from PIL import Image, ImageDraw, ImageFont, ImageOps

PAIRS = {
    "S02": ("xiying", 575, "S-P02_government_house.jpg"),
    "S07": ("chikan", 623, "S-P04_chamber.jpg"),
}


def panel(filename, directory):
    path = directory / filename
    if path.is_file():
        with Image.open(path) as image:
            return ImageOps.pad(
                ImageOps.exif_transpose(image).convert("RGB"), (960, 540)
            )
    print("参考图缺失", filename)
    board = Image.new("RGB", (960, 540), "#e7e8e9")
    draw = ImageDraw.Draw(board)
    font, index = subprocess.check_output(
        ["fc-match", "-f", "%{file}\\n%{index}", "Noto Sans CJK SC"], text=True
    ).splitlines()
    for label, y, size in [(filename[:5], 219, 30), ("参考图缺失", 290, 46)]:
        draw.text(
            (480, y),
            label,
            fill="#30383e",
            font=ImageFont.truetype(font, size, index=int(index)),
            anchor="mm",
        )
    return board


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--shot", choices=PAIRS, required=True)
    args = parser.parse_args()
    region, frame, filename = PAIRS[args.shot]
    image = Image.new("RGB", (1920, 540))
    image.paste(read(region, args.shot, "white", frame))
    image.paste(panel(filename, Path("/opt/gzw_refs")), (960, 0))
    save(image, f"ref_{args.shot}_vs_{filename[:5].replace('-', '')}")


if __name__ == "__main__":
    main()
