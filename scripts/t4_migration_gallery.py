"""Compose the short dissolve from both Cycles plates. Never warp a camera or fill a missing frame."""

import hashlib
import json
import math
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "out/T4M"
OUT = ROOT / "previews/T4M"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def mix(a, b, weight):
    def linear(im):
        v = np.asarray(im, dtype=float) / 255
        return np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)

    x = (1 - weight) * linear(a) + weight * linear(b)
    y = np.where(x <= 0.0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - 0.055)
    return Image.fromarray(np.rint(y * 255).astype(np.uint8))


def grid(ims, cols=1):
    w, h = ims[0].size
    assert len(ims) % cols == 0
    im = Image.new("RGB", (w * cols, h * (len(ims) // cols)))
    for i, src in enumerate(ims):
        assert src.size == (w, h)
        im.paste(src, (i % cols * w, i // cols * h))
    return im


def luma(im):
    return np.array(im.convert("L").filter(ImageFilter.GaussianBlur(1.5)), float)


def compose(frames, expected):
    assert len(expected) == 18
    video = []
    trace = []
    for f in range(3894, 3924):
        row = {"global": f}
        sources = []
        cameras = []
        for tag, base, end in (("S06", 2958, 3918), ("S07", 3900, 4524)):
            if base <= f < end:
                p, im = frames[tag, f - base]
                assert (p["shot"], p["frame"]) == (tag, f - base) and im.size == (
                    320,
                    180,
                )
                row[tag] = f - base
                cameras.append(p)
                sources.append(im)
        out = sources[0]
        if len(sources) == 2:
            i = f - 3900
            a, b = cameras
            dist = math.dist(a["camera"], b["camera"])
            assert abs(dist - expected[i]) < 1e-5
            assert (
                a["rotation_xyz_rad"] == b["rotation_xyz_rad"]
                and a["lens_mm"] == b["lens_mm"] == 28
            )
            alpha = (i + 1) / 19
            out = mix(*sources, alpha)
            u, v = map(luma, sources)
            # Fixed central ROI on S06, downward matching on S07. Measure only.
            costs = [
                float(abs(u[20:100, 96:224] - v[20 + d : 100 + d, 96:224]).mean())
                for d in range(81)
            ]
            row.update(
                alpha=round(alpha, 6),
                camera_m=round(dist, 6),
                shift_px=round((b["shift_y"] - a["shift_y"]) * 320, 4),
                best_dy_px=int(np.argmin(costs)),
                mae_roi=round(costs[0], 3),
                mae_matched=round(min(costs), 3),
            )
        if video:
            row["adjacent_mae"] = round(
                float(abs(luma(out) - luma(video[-1])).mean()), 3
            )
        trace.append(row)
        video.append(out)
    return video, trace


def main():
    from contact_sheet import save

    OUT.mkdir(parents=True, exist_ok=True)
    data = {}
    manifest = json.loads((ROOT / "build/chikan_manifest.json").read_text())["hash"]

    def source(tag, n, mode="gray", preset="smoke"):
        path = SOURCE / "chikan" / f"{tag}_{mode}_{preset}_{n:04}.png"
        meta = json.loads(path.with_suffix(".json").read_text())
        p = meta["params"]
        assert meta["sha256"] == sha(path) and p["manifest"] == manifest
        assert (p["shot"], p["frame"], p["mode"], p["preset"]) == (tag, n, mode, preset)
        assert (p["blender"], p["engine"], p["seed"]) == ("4.3.2", "Cycles CPU", 1932)
        data[path.name] = meta
        return p, Image.open(path).convert("RGB")

    sources = {
        (tag, n): source(tag, n)
        for tag, start in [("S06", 936), ("S07", 0)]
        for n in range(start, start + 24)
    }
    expected = json.loads((ROOT / "docs/T4D_TIMING.json").read_text())["D"]
    video, trace = compose(sources, expected["S06_S07_dissolve_xy_gap_m"])
    save(grid([sources["S06", 950][1], video[14], sources["S07", 8][1]]), "M_Pair", OUT)
    save(grid(video[6:-6], 3), "M_Overlap", OUT)
    for tag, length, key in [("S05", 576, 192), ("S06", 960, 624), ("S07", 624, 623)]:
        save(
            grid([source(tag, n)[1] for n in (0, length // 2, length - 1)]),
            "M_" + tag + "_keys",
            OUT,
        )
        save(
            grid([source(tag, key, m, "preview")[1] for m in ("gray", "evidence")]),
            "M_" + tag,
            OUT,
        )
    assert len(data) == 61 and len({r["params"]["commit"] for r in data.values()}) == 1
    gif = OUT / "M_Dissolve.gif"
    durations = [
        10 * (round((i + 1) * 100 / 24) - round(i * 100 / 24))
        for i in range(len(video))
    ]
    for w in (288, 256, 224, 192):
        small = [
            im.resize((w, w * 9 // 16), Image.Resampling.LANCZOS)
            .convert("L")
            .quantize(32)
            for im in video
        ]
        small[0].save(
            gif,
            save_all=True,
            append_images=small[1:],
            duration=durations,
            loop=0,
            disposal=2,
        )
        if gif.stat().st_size <= 400000:
            break
    with Image.open(gif) as im:
        assert im.n_frames == 30 and sum(durations) == 1250
        for i, d in enumerate(durations):
            im.seek(i)
            assert im.info["duration"] == d
    mp4 = gif.with_suffix(".mp4")
    subprocess.run(
        [
            "ffmpeg",
            "-loglevel",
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
            "-vcodec",
            "libx264",
            "-crf",
            "19",
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            "-y",
            str(mp4),
        ],
        input=b"".join(im.tobytes() for im in video),
        check=True,
    )
    stream = json.loads(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-count_frames",
                "-show_entries",
                "stream=codec_name,nb_read_frames,duration,avg_frame_rate,width,height",
                "-of",
                "json",
                str(mp4),
            ]
        )
    )["streams"][0]
    assert (
        stream["codec_name"],
        stream["avg_frame_rate"],
        stream["nb_read_frames"],
        float(stream["duration"]),
    ) == ("h264", "24/1", "30", 1.25)

    def entry(path):
        assert path.stat().st_size <= 400000
        return {"sha256": sha(path), "bytes": path.stat().st_size}

    gallery = {
        p.name: entry(p)
        for p in sorted(OUT.glob("M_*"))
        if p.suffix in (".jpg", ".gif")
    }
    record = {
        "frames": data,
        "seconds": round(sum(q["seconds"] for q in data.values()), 3),
        "peak_RSS_KiB": max(
            int(line.split()[1])
            for line in (SOURCE / "render.log").read_text().splitlines()
            if line.startswith("RSS_KIB ")
        ),
        "dissolve": trace,
        "gallery": gallery,
        "mp4": {**entry(mp4), **stream},
    }
    (ROOT / "docs/T4M_RENDER.json").write_text(
        json.dumps(record, indent=2, ensure_ascii=False) + "\n"
    )
    print(
        len(data),
        record["seconds"],
        record["peak_RSS_KiB"],
        gallery[gif.name],
        record["mp4"],
    )


if __name__ == "__main__":
    main()
