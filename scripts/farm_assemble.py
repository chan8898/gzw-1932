"""Strict streaming assembly. No nearest-frame lookup or sparse edit entry point."""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
from farm_chunk import check_media, checksum, inventory
from grade import outputs
from make_map import inset
from make_subtitles import write as subtitles
from PIL import Image
from plan_render import FARM, head, manifests

from gzw.edit import layers
from gzw.farm import read, validate_plan, write
from gzw.model import load_project
from gzw.timing import timeline


def decoded(path, n, size):
    width, height = size
    with subprocess.Popen(
        [
            "ffmpeg",
            "-v",
            "error",
            "-xerror",
            "-i",
            str(path),
            "-vsync",
            "0",
            "-pix_fmt",
            "rgb24",
            "-f",
            "rawvideo",
            "-",
        ],
        stdout=subprocess.PIPE,
    ) as proc:
        try:
            for _ in range(n):
                data = proc.stdout.read(width * height * 3)
                if len(data) != width * height * 3:
                    raise ValueError("short decoded video")
                yield Image.frombytes("RGB", size, data)
            if proc.stdout.read(1) or proc.wait():
                raise ValueError("unexpected frame or decoder error")
        finally:
            if proc.poll() is None:
                proc.kill()


def source(p, tag, folder):
    size = tuple(p["tiers"][-1]["size"])
    cursor, end = p["sources"][tag]["range"]
    for j in sorted(
        (j for j in p["jobs"] if j["shot"] == tag), key=lambda j: j["start"]
    ):
        if j["start"] != cursor:
            raise ValueError("discontinuous source")
        for im in decoded(folder / j["id"] / "mezzanine.mp4", j["end"] - cursor, size):
            if tag == "S04b":
                w, h = size
                card = inset(cursor / (end - 1)).resize(
                    (w * 3 // 10, h * 28 // 100), Image.Resampling.LANCZOS
                )
                im.paste(card, (w - card.width - w // 30, int(0.72 * h) - card.height))
            yield cursor, im
            cursor += 1
    if cursor != end:
        raise ValueError("missing tail")


def edit(p, folder, cut, output):
    streams = {k: source(p, k, folder) for k in p["sources"]}
    sheets = {}
    for i in range(cut["total_frames"]):
        image = None
        for tag, f, w in layers(cut, i):
            item = next(streams[tag], None)
            if item is None or item[0] != f:
                raise ValueError(f"{tag} expected exact index {f}")
            plate = item[1]
            n = p["sources"][tag]["range"][1]
            if f in (0, n // 2, n - 1):
                sheet = sheets.setdefault(tag, Image.new("RGB", (1800, 338)))
                x = (0, n // 2, n - 1).index(f) * 600
                sheet.paste(plate.resize((600, 338), Image.Resampling.LANCZOS), (x, 0))
            image = plate if image is None else Image.blend(image, plate, w)
        yield image
    for tag, stream in streams.items():
        if next(stream, None) is not None:
            raise ValueError("unconsumed frames")
        sheets[tag].save(output / f"{tag}_sheet.jpg", quality=94)


def encode_images(images, dest, size, count, crf=12, fmt="yuv444p"):
    w, h = size
    args = [
        "ffmpeg",
        "-v",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pixel_format",
        "rgb24",
        "-s",
        f"{w}x{h}",
        "-r",
        "24",
        "-i",
        "pipe:0",
        "-vsync",
        "0",
        "-c:v",
        "libx264",
        "-preset",
        "slow",
        "-crf",
        str(crf),
        "-pix_fmt",
        fmt,
        "-movflags",
        "+faststart",
        str(dest),
    ]
    with subprocess.Popen(args, stdin=subprocess.PIPE) as proc:
        try:
            for im in images:
                if im.size != size or im.mode != "RGB":
                    raise ValueError("wrong frame format")
                proc.stdin.write(im.tobytes())
            proc.stdin.close()
            if proc.wait():
                raise RuntimeError("encoding failed")
        except BaseException:
            proc.kill()
            raise
    check_media(dest, size, count, fmt)


def assemble(p, project, variant):
    validate_plan(p, project, manifests(), head())
    folder = FARM / "chunks"
    inventory(p, folder)
    size = tuple(p["tiers"][-1]["size"])
    release = (FARM / "delivery").resolve()
    release.mkdir(exist_ok=False)
    if p["shots"] != "all":
        for tag, s in p["sources"].items():
            a, b = s["range"]
            frames = (im for _, im in source(p, tag, folder))
            encode_images(
                frames, release / f"{tag}_{a}-{b}.mp4", size, b - a, 18, "yuv420p"
            )
    else:
        cut = timeline(project.film["shots"])
        if cut["fps"] != 24 or cut["total_frames"] != 4812 or p["preset"] == "test":
            raise ValueError("unapproved cut")
        src = FARM / "edit.mp4"
        encode_images(edit(p, folder, cut, release), src, size, 4812)
        subtitles(project, release, size[1])
        paths = outputs(
            src, project, project.grade, ROOT, release, FARM / "grade.ffgraph", variant
        )
        for path in paths:
            check_media(path, size, 4812, "yuv420p")
        (release / "gzw_1932.ass").unlink()
        shutil.copy("out/validation_report.md", release)
    write(release / "render_plan.json", p)
    write(release / "checksums.json", {f.name: checksum(f) for f in release.iterdir()})
    return release


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--variant", choices=("bw", "color", "both"), default="both")
    a = ap.parse_args()
    print(assemble(read(FARM / "render_plan.json"), load_project(), a.variant))
