"""Mobile review from verified Cycles PNGs. Reference cards never enter the camera."""

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
from contact_sheet import save
from farm_chunk import checksum
from grade import filters
from PIL import Image, ImageDraw, ImageFont
from t7a_samples import OUT, PLATES, fields, profile

from gzw.farm import read, write
from gzw.model import load_project

GALLERY = ROOT / "previews/T7A"
CROPS = {"S01a": (495, 228), "S02": (706, 239), "S05": (434, 351), "S07": (282, 173)}
CARDS = {
    "S01a": (
        "西营外海",
        "S-P01  ·  约 1930 年西营码头",
        "V15  ·  锚地与近岸接驳",
        "轮船存在 A，船型、尺度与位置 U",
        "S-D10 晚十年，不据此指定船名",
    ),
    "S02": (
        "霞飞大马路",
        "S-P02  ·  约 1931 年或更早",
        "E08  ·  公署立面与外廊",
        "主体形制 A，位置与尺寸 C",
        "开间、墙色与磨耗 U",
    ),
    "S05": (
        "大通街",
        "S-P08  ·  1932 年赤坎街角",
        "R05 / E17  ·  砖木铺屋和石板路",
        "店屋形制 A，尺寸 C，逐户位置 U",
        "照片受版权保护，街口未定位",
    ),
    "S07": (
        "海边街",
        "S-P04  ·  1925 年后明信片",
        "E13  ·  商会、拱券与钟亭",
        "形制 A，尺寸 C，布局与墙色 U",
        "钟盘另评，不能按明信片量街宽",
    ),
}


def card(tag):
    src, index = subprocess.check_output(
        ["fc-match", "-f", "%{file}\\n%{index}", "Noto Sans CJK SC"], text=True
    ).splitlines()
    panel = Image.new("RGB", (960, 540), "#18252d")
    draw = ImageDraw.Draw(panel)

    def label(x, y, text, size, color="#edf0e6"):
        draw.text(
            (x, y),
            text,
            fill=color,
            font=ImageFont.truetype(src, size, index=int(index)),
        )

    title, *rows = CARDS[tag]
    label(50, 30, tag + "   " + title, 42)
    label(50, 110, "原照缺失   /   仅核对研究登记资料", 30, "#e7bd84")
    for i, row in enumerate(rows):
        label(50, 182 + i * 54, row, 30)
    for i, (text, color) in enumerate(
        zip(
            ("A 高确信", "B 有依据", "C 推定", "U 未知"),
            ("#3bc071", "#f3c240", "#ef822e", "#df4d46"),
        )
    ):
        x = 50 + i * 218
        draw.rectangle((x, 449, x + 23, 476), fill=color)
        label(x + 34, 440, text, 27)
    return panel


def grade(path, p):
    # Retain approved luminance weights, highlight curve and optional warm tone.
    # No grain, vignette, flicker, resizing, temporal synthesis or blur on inspection plates.
    chain = filters(p.grade, "bw", 4812, p.common["global_seed"]).split(
        ",format=yuv444p"
    )[0]
    destination = path.with_name(path.stem + "_bw.png")
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-v",
            "error",
            "-i",
            str(path),
            "-vf",
            chain,
            "-frames:v",
            "1",
            str(destination),
        ],
        check=True,
    )
    return Image.open(destination).convert("RGB"), chain


def checked(directory, name, expected):
    path = directory / (name + ".png")
    row = read(path.with_suffix(".json"))
    params = row["params"]
    if checksum(path) != row["sha256"] or any(
        params[k] != v for k, v in expected.items()
    ):
        raise ValueError(path)
    im = Image.open(path)
    if im.format != "PNG" or im.mode != "RGB" or list(im.size) != params["size"]:
        raise ValueError(name)
    return im, row, path


def plate(tag, project):
    shot = next(q for q in project.film["shots"] if q["id"] == tag)
    region = shot["region"]
    n = shot["duration_s"] * 24
    f = PLATES[tag]
    name = fields(tag, "trial", "final", f)
    required = {
        "shot": tag,
        "frame": f,
        "preset": "final",
        "mode": "trial",
        "engine": "Cycles CPU",
        "blender": "4.3.2",
        "size": [1920, 1080],
        "spp": 64,
        "denoise": "OIDN 2.5.1 RT high CPU",
    }
    old, base, _ = checked(
        OUT / "old",
        name,
        {
            **required,
            "manifest": read(OUT / f"stock/build/{region}_manifest.json")["hash"],
        },
    )
    current = read(ROOT / f"build/{region}_manifest.json")["hash"]
    image, row, path = checked(
        OUT / "raw",
        name,
        {
            **required,
            "manifest": current,
            "fps": 24,
            "bounces": 4,
            "adaptive": True,
            "threshold": 0.02,
            "blur": True,
            "shutter": 0.5,
        },
    )
    for k, v in base["params"].items():
        if k not in ("commit", "manifest", "farm") and row["params"][k] != v:
            raise ValueError((tag, k))
    save(old, tag + "_T6", GALLERY)
    save(image, tag + "_raw", GALLERY)
    bw, chain = grade(path, project)
    save(bw, tag + "_bw", GALLERY)
    x, y = CROPS[tag]
    bounds = [x, y, x + 900, y + 540]
    save(image.crop(bounds), tag + "_detail", GALLERY)
    pair = Image.new("RGB", (960, 1080))
    for i, im in enumerate((old, image)):
        pair.paste(im.resize((960, 540), Image.Resampling.LANCZOS), (0, i * 540))
    save(pair, tag + "_pair", GALLERY)
    logs = (OUT / "log" / tag).read_text()
    timings = {}
    for num, part in enumerate(re.split("^PEAK_KIB ", logs, flags=re.MULTILINE)[:-1]):
        key = re.search(r"^RENDERED (\S+)", part, re.MULTILINE)[1]
        tail = logs.split("PEAK_KIB ")[num + 1].splitlines()[0]
        log = OUT / "log" / (key + ".txt")
        log.write_text(part + "PEAK_KIB " + tail + "\n")
        timings[key] = next(iter(profile(log).values()))
    row["profile"] = timings[name]
    samples = {}
    for mode in ("trial", "evidence"):
        sheet = Image.new("RGB", (1800, 338))
        for j, i in enumerate([0, n // 2, n - 1]):
            stem = fields(tag, mode, "preview", i)
            im, info, _ = checked(
                OUT / "raw",
                stem,
                {
                    "commit": row["params"]["commit"],
                    "shot": tag,
                    "manifest": current,
                    "mode": mode,
                    "frame": i,
                    "size": [960, 540],
                    "spp": 16,
                    "preset": "preview",
                },
            )
            sheet.paste(im.resize((600, 338), Image.Resampling.LANCZOS), (600 * j, 0))
            samples[stem] = {**info, "profile": timings[stem]}
            if mode == "evidence" and i == f:
                board = Image.new("RGB", (960, 1080))
                board.paste(im)
                board.paste(card(tag), (0, 540))
                save(board, tag + "_reference", GALLERY)
        save(sheet, tag + ("_keys" if mode == "trial" else "_evidence"), GALLERY)
    if tag == "S05":
        old_pass = OUT / "prior/raw" / (name + ".png")
        prior = read(OUT / "prior" / (tag + "_gallery.json"))
        if checksum(old_pass) != prior["raw"]["sha256"]:
            raise ValueError("prior hem evidence")
        save(Image.open(old_pass).crop(bounds), tag + "_first-detail", GALLERY)
    images = {}
    for jpg in sorted(GALLERY.glob(tag + "_*.jpg")):
        images[jpg.name] = {
            "size": Image.open(jpg).size,
            "bytes": jpg.stat().st_size,
            "sha256": checksum(jpg),
        }
    if (
        len(images) != (9 if tag == "S05" else 8)
        or max(item["bytes"] for item in images.values()) > 400000
    ):
        raise ValueError(tag)
    return {
        "baseline": base,
        "raw": row,
        "crop_xyxy": bounds,
        "grade": chain,
        "plates": samples,
        "gallery": images,
    }


def main():
    GALLERY.mkdir(exist_ok=True)
    p = load_project()
    for tag in sys.argv[1:] or PLATES:
        write(OUT / (tag + "_gallery.json"), plate(tag, p))
    if len(sys.argv) == 1:
        motion = ROOT / "docs/T7A_MOTION.json"
        summary = {
            "shots": {t: read(OUT / (t + "_gallery.json")) for t in PLATES},
            "rejected_chikan_take": {
                t: read(OUT / "prior" / (t + "_gallery.json")) for t in ("S05", "S07")
            },
            "motion_index": motion.name,
            "motion_sha256": checksum(motion) if motion.is_file() else None,
        }
        (ROOT / "docs/T7A_RENDER.json").write_text(json.dumps(summary, indent=2) + "\n")


if __name__ == "__main__":
    main()
