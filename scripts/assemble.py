"""T5 sparse preview edit. All output media stay under out/."""

import json
import os
import subprocess
import sys
import tempfile
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]

from grade import filters
from make_map import frame, inset
from make_subtitles import write
from make_titles import end_card
from t4_migration_gallery import sha
from t5_seam import probe

from gzw.edit import indices, layers
from gzw.model import load_project
from gzw.timing import timeline

OUT = ROOT / "out"


def soften(im):
    """Denoise low-sample review plates before scaling. Keep a fraction of fine detail."""
    width, height = im.size
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "display.pfm"
        with path.open("wb") as stream:
            stream.write(f"PF\n{width} {height}\n-1.0\n".encode())
            np.flipud(np.asarray(im, dtype="<f4") / 255).tofile(stream)
        result = Path(tmp) / "clean.pfm"
        subprocess.run(
            [
                os.environ["OIDN"],
                "-d",
                "cpu",
                "-f",
                "RT",
                "--ldr",
                str(path),
                "--srgb",
                "--threads",
                "3",
                "-q",
                "high",
                "-o",
                str(result),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
        )
        with result.open("rb") as stream:
            if (
                stream.readline() != b"PF\n"
                or stream.readline().strip() != f"{width} {height}".encode()
                or float(stream.readline()) != -1.0
            ):
                raise ValueError("Invalid OIDN PFM output")
            a = np.flipud(np.fromfile(stream, dtype="<f4").reshape(height, width, 3))
            assert np.isfinite(a).all()
            denoised = Image.fromarray((a.clip(0, 1) * 255).round().astype("uint8"))
            return Image.blend(im, denoised, 0.9)


def still(tag, n, region, digest, size, preset="preview", mode="trial"):
    path = OUT / "T5" / region / f"{tag}_{mode}_{preset}_{n:04}.png"
    meta = json.loads(path.with_suffix(".json").read_text())
    p = meta["params"]
    if (
        p["shot"],
        p["frame"],
        p["manifest"],
        p["mode"],
        p["engine"],
        p["preset"],
        meta["sha256"],
    ) != (tag, n, digest, mode, "Cycles CPU", preset, sha(path)):
        raise ValueError(f"stale plate {path}")
    image = Image.open(path).convert("RGB")
    if preset == "smoke" and mode == "trial":
        image = soften(image)
    return image.resize(size, Image.Resampling.LANCZOS)


class Edit:
    def __init__(self, project, size):
        self.size = tuple(size)
        self.cut = timeline(project.film["shots"], project.film["fps"])
        self.info = {
            q["id"]: (q["region"], q["duration_s"] * 24) for q in project.film["shots"]
        }
        self.hashes = {
            region: json.loads(
                (ROOT / "build" / (region + "_manifest.json")).read_text()
            )["hash"]
            for region in project.scenes
        }
        self.plates = {
            q: indices(q, n) for q, (region, n) in self.info.items() if region != "2D"
        }
        self.end = end_card().resize(self.size, Image.Resampling.LANCZOS)

        self.read = lru_cache(12)(self._read)

    def _read(self, tag, n):
        region, count = self.info[tag]
        preset = "preview" if n in (0, count // 2, count - 1) else "smoke"
        return still(tag, n, region, self.hashes[region], self.size, preset)

    def image(self, tag, n):
        _, count = self.info[tag]
        if tag == "S00":
            return frame(n / (count - 1)).resize(self.size, Image.Resampling.LANCZOS)
        if tag == "S99":
            return self.end
        index = min(self.plates[tag], key=lambda x: abs(x - n))
        image = self.read(tag, index)
        if tag == "S04b":
            image = image.copy()
            w, h = image.size
            card = inset(n / (count - 1)).resize(
                (w * 3 // 10, h * 28 // 100), Image.Resampling.LANCZOS
            )
            image.paste(card, (w - card.width - w // 30, int(0.72 * h) - card.height))
        return image

    def composite(self, f):
        layers_now = layers(self.cut, f)
        images = [self.image(tag, n) for tag, n, _ in layers_now]
        if len(images) == 1:
            return images[0]
        return Image.blend(images[0], images[1], layers_now[1][2])

    def encode(self, output, cfg):
        # Sparse images held at 12 fps, edit boundaries and fades at 24 fps.
        total = self.cut["total_frames"]
        fps = self.cut["fps"]
        assert fps == cfg["timeline_fps"] == 2 * cfg["animatic_fps"] == 24
        command = [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-pixel_format",
            "rgb24",
            "-s",
            f"{self.size[0]}x{self.size[1]}",
            "-r",
            str(fps),
            "-i",
            "pipe:0",
            "-an",
            "-c:v",
            "libx264",
            "-preset",
            "slow",
            "-crf",
            "12",
            "-pix_fmt",
            "yuv444p",
            str(output),
        ]
        with subprocess.Popen(command, stdin=subprocess.PIPE) as proc:
            for f in range(total):
                group = layers(self.cut, f)
                if f % 2 == 0 or len(group) > 1 or group[-1][1] == 0:
                    pixels = self.composite(f).tobytes()
                proc.stdin.write(pixels)
            proc.stdin.close()
            if proc.wait():
                raise RuntimeError("intermediate failed")


def finish(src, project, cfg):
    total = timeline(project.film["shots"])["total_frames"]
    fps = cfg["timeline_fps"]
    end = cfg["fade_frames"]
    ambience = ROOT / "audio/ambience.wav"
    audio = (
        ["-stream_loop", "-1", "-i", str(ambience)]
        if ambience.exists()
        else ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
    )
    filters_all = []
    maps = []
    paths = []
    # Grade once per look. Burn the same approved cue layout after branching.
    filters_all.append("[0:v]split=2[gray][trial]")
    for label, look in [("gray", "bw"), ("trial", "color")]:
        treatment = filters(cfg, look, total, project.common["global_seed"])
        filters_all.append(f"[{label}]{treatment},split=2[{look}][copy{look}]")
        filters_all.append(f"[copy{look}]ass=out/gzw_1932.ass[{look}_sub]")
        for suffix in ("", "_sub"):
            tag = look + suffix
            path = OUT / f"gzw_1932_{tag}.mp4"
            paths.append(path)
            filters_all.append(
                f"[{tag}]fade=in:0:{end},fade=out:{total - end - 1}:{end},format=yuv420p[film{tag}]"
            )
            maps.extend(
                [
                    "-map",
                    f"[film{tag}]",
                    "-map",
                    "1:a",
                    "-t",
                    str(total / fps),
                    "-c:a",
                    "aac",
                    "-b:a",
                    "96k",
                    "-c:v",
                    "libx264",
                    "-profile:v",
                    "high",
                    "-crf",
                    str(cfg["crf"]),
                    "-threads",
                    "2",
                    "-preset",
                    "fast",
                    "-movflags",
                    "+faststart",
                    str(path),
                ]
            )
    graph = ";".join(filters_all)
    (OUT / "T5/grade.ffgraph").write_text(graph + "\n")
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-v",
            "error",
            "-i",
            str(src),
            *audio,
            "-filter_complex_threads",
            "2",
            "-filter_complex",
            graph,
            *maps,
        ],
        cwd=ROOT,
        check=True,
    )
    for_video = OUT / "animatic.mp4"
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-v",
            "error",
            "-i",
            str(OUT / "gzw_1932_bw_sub.mp4"),
            "-vf",
            "fps=12",
            "-c:a",
            "copy",
            "-c:v",
            "libx264",
            "-crf",
            "18",
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            str(for_video),
        ],
        check=True,
    )
    checks = {p.name: probe(p, total, fps, tuple(cfg["preview_size"])) for p in paths}
    checks[for_video.name] = probe(
        for_video, total // 2, 12, tuple(cfg["preview_size"])
    )
    (OUT / "T5/videos.json").write_text(json.dumps(checks, indent=2) + "\n")


def main():
    p = load_project()
    cfg = p.grade
    (OUT / "T5").mkdir(exist_ok=True)
    write(p, OUT, cfg["preview_size"][1])
    src = OUT / "T5/edit.mp4"
    Edit(p, cfg["preview_size"]).encode(src, cfg)
    finish(src, p, cfg)


if __name__ == "__main__":
    main()
