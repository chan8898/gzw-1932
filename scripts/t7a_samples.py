"""Fixed, finite T7A samples. No dispatch, GPU, production or Release operation."""

import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
from farm_chunk import check_media, checksum
from PIL import Image
from plan_render import execute, fields, head, request

from gzw.farm import PREVIEW, TIERS, read, select, write
from gzw.model import load_project
from gzw.t7a_review import scope

OUT = Path("out/T7A")
# 24-frame pieces for preview, four-frame pieces for walking, eight at sea.
TAKES = {
    "S01a": (72, 72, 24),
    "S02": (330, 72, 24),
    "S05": (240, 72, 24),
    "S07": (192, 72, 24),
    "S01a-HD": (84, 24, 8),
    "S02-HD": (350, 24, 4),
}
PLATES = {"S01a": 120, "S02": 575, "S05": 288, "S07": 623}


def spec(key):
    return ("final", TIERS[0]) if key.endswith("-HD") else ("preview", PREVIEW)


def spans():
    return {
        f"{key}_{i}": (key, list(range(i, i + step)))
        for key, (a, n, step) in TAKES.items()
        for i in range(a, a + n, step)
    }


def render(label):
    if label not in PLATES and label not in spans():
        raise ValueError("unapproved block")
    if os.getenv("GPU", "false") != "false":
        raise ValueError("CPU only")
    p = load_project()
    if label in PLATES:
        tag = label
        (q,) = select(p, tag)
        target = OUT / "raw"
        n = q["duration_s"] * 24
        requests = [
            request(q, "final", TIERS[0], [PLATES[tag]], target, "T7A-static-64")
        ]
        for mode in ("trial", "evidence"):
            requests.append(
                request(
                    q, "preview", PREVIEW, [0, n // 2, n - 1], target, "benchmark", mode
                )
            )
    else:
        key, indices = spans()[label]
        tag = key.split("-")[0]
        (q,) = select(p, tag)
        preset, tier = spec(key)
        target = OUT / "takes" / label
        requests = [request(q, preset, tier, indices, target, "T7A-motion")]
    scope(tag, "CPU", "plates" if label in PLATES else "motion")
    execute(q["region"], requests, p, 14400)


def check_record(row, tag, index, key, rev, scene):
    preset, (w, h, spp) = spec(key)
    p = row["params"]
    required = {
        "commit": rev,
        "shot": tag,
        "frame": index,
        "engine": "Cycles CPU",
        "spp": spp,
        "size": [w, h],
        "adaptive": preset == "final",
        "threshold": 0.02,
        "blur": True,
        "shutter": 0.5,
        "fps": 24,
        "manifest": scene,
        "farm": "T7A-motion",
        "mode": "trial",
        "preset": preset,
        "blender": "4.3.2",
        "bounces": 4,
        "denoise": "OIDN 2.5.1 RT high CPU",
    }
    for k, v in required.items():
        if p[k] != v:
            raise ValueError((index, k, p[k], v))
    if (
        len(p["cast"]) < {"S01a": 4, "S02": 4, "S05": 8, "S07": 12}[tag]
        or row["oidn_seconds"] <= 0
    ):
        raise ValueError("missing actors or denoising")


def unique(hashes, count):
    if len(hashes) != count or len(set(hashes)) != count:
        raise ValueError("duplicate or missing frame")


def encode(key, destination):
    tag = key.split("-")[0]
    a, n, step = TAKES[key]
    preset, (w, h, spp) = spec(key)
    source = OUT / "takes"
    temp = OUT / key
    temp.mkdir(parents=True, exist_ok=True)
    details = []
    pixels = []
    scene = None
    rev = head()
    for i in range(a, a + n):
        name = fields(tag, "trial", preset, i)
        folder = source / f"{key}_{i - (i - a) % step}"
        path = folder / (name + ".png")
        stats = profile(folder / "profile.log")[tag + "/" + str(i)]
        row = read(path.with_suffix(".json"))
        p = row["params"]
        scene = scene or p["manifest"]
        check_record(row, tag, i, key, rev, scene)
        if checksum(path) != row["sha256"]:
            raise ValueError("source checksum")
        with Image.open(path) as image:
            if image.mode != "RGB" or image.size != (w, h) or image.format != "PNG":
                raise ValueError("source format")
            pixels.append(hashlib.sha256(image.tobytes()).hexdigest())
        (temp / f"{i:04}.png").symlink_to(path.resolve())
        details.append(
            {k: row[k] for k in ("seconds", "cycles_seconds", "oidn_seconds", "sha256")}
            | {
                "profile": stats,
                "frame": i,
                "rgb_sha256": pixels[-1],
                "camera": p["camera"],
                "seed": p["seed"],
                "visible_meshes": p["visible"],
            }
        )
    unique(pixels, n)
    video = destination / (key + ".mp4")
    # Keep the native raster. PNGs and sidecars are retained in per-block Artifacts.
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-framerate",
            "24",
            "-start_number",
            str(a),
            "-i",
            str(temp / "%04d.png"),
            "-frames:v",
            str(n),
            "-vsync",
            "0",
            "-c:v",
            "libx264",
            "-preset",
            "slow",
            "-crf",
            "18",
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            str(video),
        ],
        check=True,
    )
    check_media(video, (w, h), n, "yuv420p")
    hashes = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-xerror",
            "-i",
            str(video),
            "-f",
            "framehash",
            "-hash",
            "sha256",
            "-",
        ],
        text=True,
    )
    decoded = [
        line.split(",")[-1].strip()
        for line in hashes.splitlines()
        if not line.startswith("#")
    ]
    unique(decoded, n)
    return {
        "commit": rev,
        "manifest": scene,
        "size": [w, h],
        "fps": 24,
        "spp": spp,
        "source_range": [a, a + n],
        "actors": p["cast"],
        "frames": details,
        "decoded_sha256": decoded,
        "sha256": checksum(video),
        "bytes": video.stat().st_size,
        "decode": "ffprobe PTS and ffmpeg -xerror",
        "preset": preset,
    }


def submit():
    dest = Path("previews/T7A")
    dest.mkdir(exist_ok=True)
    evidence = {key: encode(key, dest) for key in TAKES}
    write(
        "docs/T7A_MOTION.json", {"run": os.environ["GITHUB_RUN_ID"], "takes": evidence}
    )
    for key, v in evidence.items():
        if v["bytes"] > 5000000:
            raise ValueError(key + " exceeds repository limit")


def replace_chikan():
    """Refresh only the failed Chikan civilian costume takes. Leave the T6 and Xiying evidence intact."""
    dest = Path("previews/T7A")
    previous = read("docs/T7A_MOTION.json")
    if set(previous["takes"]) != set(TAKES) or "retake" in previous:
        raise ValueError("unexpected motion index")
    for key, item in previous["takes"].items():
        if checksum(dest / (key + ".mp4")) != item["sha256"]:
            raise ValueError("original review media changed")
    for key in ("S05", "S07"):
        corrected = OUT / "verified"
        corrected.mkdir(exist_ok=True)
        previous["takes"][key] = encode(key, corrected)
        if previous["takes"][key]["bytes"] > 5000000:
            raise ValueError(key + " exceeds repository limit")
    for key in ("S05", "S07"):
        (corrected / (key + ".mp4")).replace(dest / (key + ".mp4"))
    previous["retake"] = os.environ["GITHUB_RUN_ID"]
    write("docs/T7A_MOTION.json", previous)


def profile(log):
    s = Path(log).read_text()
    # Cycles' Time field is cumulative within one frame, not an isolated BVH timer.
    result = {}
    start = None
    last = (None, None)
    for line in s.splitlines():
        m = re.search(
            r"Time:(\d+):(\d+\.\d+).*?\| (?:Building BVH|Updating Scene BVH|Updating Geometry BVH|Sample 0/)",
            line,
        )
        if m:
            t = 60 * int(m[1]) + float(m[2])
            if "Sample 0/" in line:
                last = (t, round(t - start, 3) if start is not None else None)
                start = None
            elif start is None:
                start = t
        if line.startswith("PEAK_KIB "):
            _, tag, i, a, b = line.split()
            result[tag + "/" + i] = {
                "prepare_to_sample_s": last[0],
                "bvh_start_to_sample_s": last[1],
                "blender_kib": int(a),
                "child_kib": int(b),
            }
    return result


if __name__ == "__main__":
    label = sys.argv[1]
    if label == "matrix":
        print(json.dumps(list(spans())))
    elif label == "replace-chikan":
        replace_chikan()
    elif label == "assemble":
        submit()
    else:
        render(label)
