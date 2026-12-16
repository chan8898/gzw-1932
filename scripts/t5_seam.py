"""Read both genuine plates at every overlap. Reject even one unsynchronised pair."""

import json
import math
import subprocess
import sys
from itertools import pairwise
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
from contact_sheet import save
from t4_migration_gallery import grid, luma, mix, sha

from gzw.edit import layers
from gzw.model import load_project
from gzw.timing import timeline

OUT = ROOT / "out/T5"
GALLERY = ROOT / "previews/T5"


def pair(a, b):
    for field in (
        "manifest",
        "camera",
        "rotation_xyz_rad",
        "lens_mm",
        "shift_y",
        "focus",
        "fstop",
        "actor_frame",
        "size",
        "mode",
        "spp",
        "mist",
        "exposure",
    ):
        if a["params"][field] != b["params"][field]:
            raise ValueError("unsynchronized " + field)
    if a["sha256"] != b["sha256"]:
        raise ValueError("source pixels")


def probe(path, count, fps, size):
    meta = json.loads(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-select_streams",
                "v",
                "-count_frames",
                "-show_entries",
                "stream=codec_name,profile,width,height,pix_fmt,nb_read_frames,avg_frame_rate,duration",
                "-of",
                "json",
                str(path),
            ]
        )
    )["streams"][0]
    if (
        meta["codec_name"],
        meta["pix_fmt"],
        meta["avg_frame_rate"],
        int(meta["nb_read_frames"]),
        meta["width"],
        meta["height"],
    ) != ("h264", "yuv420p", f"{fps}/1", count, *size) or abs(
        float(meta["duration"]) - count / fps
    ) > 0.0001:
        raise ValueError(meta)
    return {**meta, "sha256": sha(path), "bytes": path.stat().st_size}


def check_motion(frames):
    for a, b in pairwise(frames):
        if not (
            0 < math.dist(a["camera"], b["camera"]) < 0.08
            and 0 <= b["shift_y"] - a["shift_y"] < 0.003
            and abs(b["focus"] - a["focus"]) < 0.5
            and abs(b["fstop"] - a["fstop"]) < 0.03
        ):
            raise ValueError("camera jump")
        if (
            math.dist(a["rotation_xyz_rad"], b["rotation_xyz_rad"]) > 0.001
            or a["lens_mm"] != b["lens_mm"]
        ):
            raise ValueError("optical jump")


def main():
    cut = timeline(load_project().film["shots"])
    archive = json.loads((ROOT / "docs/T4M_RENDER.json").read_text())
    images = []
    params = []
    trace = []
    for frame in range(3849, 3969):
        plates = []
        for name, n, w in layers(cut, frame):
            path = OUT / "chikan" / f"{name}_gray_smoke_{n:04}.png"
            data = json.loads(path.with_suffix(".json").read_text())
            p = data["params"]
            assert (p["shot"], p["frame"], p["engine"], p["blender"]) == (
                name,
                n,
                "Cycles CPU",
                "4.3.2",
            )
            assert data["sha256"] == sha(path)
            plates.append((data, Image.open(path).convert("RGB"), w))
        if len(plates) == 2:
            pair(plates[0][0], plates[1][0])
            im = mix(plates[0][1], plates[1][1], plates[1][2])
            if frame == 3908:
                after = grid([plates[0][1], im, plates[1][1]])
            assert im.tobytes() == plates[0][1].tobytes()
        else:
            im = plates[0][1]
        mae = float(abs(luma(im) - luma(images[-1])).mean()) if images else 0
        trace.append(
            {
                "global": frame,
                "mae": round(mae, 5),
                "sources": [v[0]["sha256"] for v in plates],
            }
        )
        images.append(im)
        params.append(p)
    assert len(images) == 120 and sum(len(t["sources"]) == 2 for t in trace) == 18
    check_motion(params)
    assert max(t["mae"] for t in trace) < 12
    old = ROOT / "previews/T4M/M_Pair.jpg"
    assert sha(old) == archive["gallery"][old.name]["sha256"]
    before = Image.open(old).convert("RGB")
    # Identical frame numbers on each side: S06, blend and S07 at global 3908.
    save(grid([before, after], 2), "Transition", GALLERY)
    clip = OUT / "S06-S07.mp4"
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-s",
            "320x180",
            "-r",
            "24",
            "-i",
            "-",
            "-an",
            "-c:v",
            "libx264",
            "-crf",
            "18",
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            "-y",
            str(clip),
        ],
        input=b"".join(i.tobytes() for i in images),
        check=True,
    )
    gif = GALLERY / "Seam.gif"
    for w in (160, 144, 128, 112, 96):
        small = [
            i.resize((w, w * 9 // 16), Image.Resampling.LANCZOS)
            .convert("L")
            .quantize(12)
            for i in images
        ]
        small[0].save(
            gif,
            save_all=True,
            append_images=small[1:],
            duration=[
                10 * (round((i + 1) * 100 / 24) - round(i * 100 / 24))
                for i in range(120)
            ],
            loop=0,
            disposal=2,
        )
        if gif.stat().st_size <= 400000:
            break
    assert gif.stat().st_size <= 400000 and Image.open(gif).n_frames == 120
    record = {"video": probe(clip, 120, 24, (320, 180)), "gif_width": w, "trace": trace}
    (OUT / "transition.json").write_text(json.dumps(record, indent=2) + "\n")
    print(record["video"], "MAE peak", max(t["mae"] for t in trace), "GIF width", w)


if __name__ == "__main__":
    main()
