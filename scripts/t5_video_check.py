"""Decode review exports and compare actual subtitle pixels against clean variants."""

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]

from contact_sheet import save
from t4_migration_gallery import sha
from t5_seam import probe

from gzw.edit import cues
from gzw.model import load_project

OUT = ROOT / "out"


def check_file(path, video):
    if video["sha256"] != sha(path) or video["profile"] != "High":
        raise ValueError("wrong digest or profile")
    with path.open("rb") as fp:
        header = fp.read(1024 * 1024)
        if not 0 < header.find(b"moov") < header.find(b"mdat"):
            raise ValueError("moov must precede mdat")
    info = json.loads(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-select_streams",
                "a",
                "-show_streams",
                "-of",
                "json",
                str(path),
            ]
        )
    )
    (audio,) = info["streams"]
    if (audio["codec_name"], audio["sample_rate"], audio["channels"]) != (
        "aac",
        "48000",
        2,
    ) or abs(float(audio["duration"]) - 200.5) > 0.025:
        raise ValueError(audio)
    subprocess.run(
        ["ffmpeg", "-v", "error", "-xerror", "-i", str(path), "-f", "null", "-"],
        check=True,
    )
    print("PASS decode, faststart, AAC stereo", path.name, video, flush=True)


def extract(path, frames):
    expression = "+".join(f"eq(n,{i})" for i in sorted(frames))
    data = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-xerror",
            "-i",
            str(path),
            "-an",
            "-vf",
            f"select='{expression}'",
            "-vsync",
            "0",
            "-pix_fmt",
            "rgb24",
            "-f",
            "rawvideo",
            "-",
        ]
    )
    pixels = np.frombuffer(data, np.uint8).reshape(len(frames), 360, 640, 3)
    return dict(zip(sorted(frames), pixels, strict=True))


def compare(a, b, active):
    delta = np.max(abs(a.astype(np.int16) - b), axis=2)
    changed = int((delta[176:336] > 64).sum())
    if (active and changed < 100) or (not active and changed >= 50):
        raise ValueError(("caption mismatch", active, changed))
    return changed


def main():
    project = load_project()
    schedule = cues(project)
    frames = {(a + b) // 2 for a, b, _ in schedule}
    # Check first/last visible frames and uncaptioned gaps, allowing for fades at black.
    for a, b, _ in schedule:
        frames.update(i for i in (a - 1, a, b - 1, b) if i < 4793)
    videos = json.loads((OUT / "T5/videos.json").read_text())
    assert len(videos) == 5
    for name, meta in videos.items():
        check_file(OUT / name, meta)
    for look in ("bw", "color"):
        clean = extract(OUT / f"gzw_1932_{look}.mp4", frames)
        burn = extract(OUT / f"gzw_1932_{look}_sub.mp4", frames)
        counts = {}
        for f in sorted(frames):
            active = any(a <= f < b for a, b, _ in schedule)
            try:
                counts[f] = compare(clean[f], burn[f], active)
            except ValueError as exc:
                raise ValueError((look, f)) from exc
        print("PASS", look, "17 cues with boundaries, differing pixels", counts)
        for tag, idx in (
            [("Opening", 0), ("End", 16)] if look == "bw" else [("Route", 9)]
        ):
            a, b, _ = schedule[idx]
            save(Image.fromarray(burn[(a + b) // 2]), tag, ROOT / "previews/T5")
    for error, count in [("truncated", 119), ("overrun", 121)]:
        try:
            probe(OUT / "T5/S06-S07.mp4", count, 24, (320, 180))
        except ValueError:
            print("REJECT", error, "duration contract", count)
        else:
            raise AssertionError(error)
    print("PASS review exports")


if __name__ == "__main__":
    main()
