"""CPU OIDN on opaque linear HDR passes, then mist. Called by render_shot.py."""

import os
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import OpenEXR as exr

d = Path(sys.argv[1])
width, height = map(int, sys.argv[2:4])
strength = float(sys.argv[4])
image = exr.File(str(d / "passes.exr"))
channels = image.channels()


def get(key):
    pixels = channels["ViewLayer." + key].pixels
    if pixels.shape[:2] != (height, width) or not np.isfinite(pixels).all():
        raise ValueError(key)
    return pixels


rgba = get("Combined")
if rgba.shape[2] != 4 or rgba[:, :, 3].min() < 0.999:
    raise ValueError("T1 requires opaque images")
color = rgba[:, :, :3]
mist = get("Mist.Z")
if sys.argv[5] == "preview":
    albedo = get("Denoising Albedo")[:, :, :3]
    normal = np.stack([get("Denoising Normal." + axis) for axis in "XYZ"], axis=-1)
    for key, buf in [("hdr", color), ("alb", albedo), ("nrm", normal)]:
        if buf.shape != (height, width, 3) or buf.std() <= 0:
            raise ValueError(key)
        with (d / (key + ".pfm")).open("wb") as fp:
            fp.write(f"PF\n{width} {height}\n-1.0\n".encode())
            np.flipud(buf).astype("<f4").tofile(fp)
    start = time.monotonic()
    subprocess.run(
        [
            os.environ["OIDN"],
            "-d",
            "cpu",
            "-f",
            "RT",
            "--hdr",
            "hdr.pfm",
            "--alb",
            "alb.pfm",
            "--nrm",
            "nrm.pfm",
            "-q",
            "high",
            "--threads",
            "4",
            "-o",
            "clean.pfm",
        ],
        cwd=d,
        check=True,
    )
    (d / "oidn_seconds.txt").write_text(str(time.monotonic() - start))
    with (d / "clean.pfm").open("rb") as fp:
        if (
            fp.readline().strip() != b"PF"
            or list(map(int, fp.readline().split())) != [width, height]
            or float(fp.readline()) != -1
        ):
            raise ValueError("Unexpected PFM")
        clean = np.flipud(np.fromfile(fp, "<f4").reshape(height, width, 3)).copy()
    if not np.isfinite(clean).all() or clean.std() == 0 or np.array_equal(clean, color):
        raise ValueError("Invalid OIDN result")
    color = clean
factor = mist[:, :, None] * strength
rgb = color * (1 - factor) + np.array([0.8, 0.84, 0.88], np.float32) * factor
if sys.argv[6] in ("white", "gray"):
    rgb = np.repeat(
        (rgb @ np.array([0.2126, 0.7152, 0.0722], np.float32))[:, :, None], 3, axis=2
    )
exr.File({}, {"RGB": np.ascontiguousarray(rgb)}).write(str(d / "display.exr"))
