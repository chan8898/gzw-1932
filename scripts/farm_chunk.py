"""Render, checkpoint, encode and verify exactly one planned source interval."""

import argparse
import json
import subprocess
import sys
import time
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
from PIL import Image
from plan_render import FARM, execute, fields, head, manifests, request

from gzw.farm import digest, read, receipt, validate_plan, write
from gzw.model import load_project


def checksum(path):
    with path.open("rb") as f:
        h = sha256()
        for data in iter(lambda: f.read(1024 * 1024), b""):
            h.update(data)
    return h.hexdigest()


def indices(j):
    return range(j["start"], j["end"])


def check_media(path, size, count, fmt="yuv444p"):
    # Check actual decoded frame timestamps, not only the container duration.
    info = json.loads(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-select_streams",
                "v",
                "-show_entries",
                "stream=codec_name,pix_fmt,width,height,avg_frame_rate:frame=best_effort_timestamp_time",
                "-of",
                "json",
                str(path),
            ],
            timeout=600,
        )
    )
    (stream,) = info["streams"]
    if [
        stream[k]
        for k in ("codec_name", "pix_fmt", "width", "height", "avg_frame_rate")
    ] != ["h264", fmt, *size, "24/1"]:
        raise ValueError("codec or geometry mismatch")
    if len(info["frames"]) != count or any(
        abs(float(row["best_effort_timestamp_time"]) - i / 24) > 1e-5
        for i, row in enumerate(info["frames"])
    ):
        raise ValueError("incorrect frame count or PTS")
    subprocess.run(
        ["ffmpeg", "-v", "error", "-xerror", "-i", str(path), "-f", "null", "-"],
        check=True,
        timeout=600,
    )


def paths(p, j, work, i):
    stem = fields(
        j["shot"], "trial", p["preset"] if p["preset"] != "test" else "smoke", i
    )
    return work / (stem + ".png"), work / (stem + ".json")


def plate(p, j, work, i):
    png, side = paths(p, j, work, i)
    record = read(side)
    r = record["params"]
    expected = receipt(p, j)
    if (
        r["shot"],
        r["frame"],
        r["farm"],
        r["commit"],
        r["manifest"],
        r["size"],
        r["spp"],
        r["mode"],
        r["preset"],
    ) != (
        j["shot"],
        i,
        p["identity"],
        p["commit"],
        expected["manifest"],
        expected["size"],
        expected["spp"],
        "trial",
        "smoke" if p["preset"] == "test" else p["preset"],
    ):
        raise ValueError("wrong source provenance")
    allowed = (
        ("2D",)
        if p["sources"][j["shot"]]["region"] == "2D"
        else (("Cycles OPTIX", "Cycles CUDA") if p["gpu"] else ("Cycles CPU",))
    )
    if r["engine"] not in allowed or not 0 < record["seconds"] < 16200:
        raise ValueError("wrong device or duration")
    if checksum(png) != record["sha256"]:
        raise ValueError("PNG digest")
    with Image.open(png) as im:
        if im.format != "PNG" or list(im.size) != expected["size"] or im.mode != "RGB":
            raise ValueError("invalid source image")
        im.load()
    return {
        "frame": i,
        "sha256": record["sha256"],
        "seconds": record["seconds"],
        "device": r["engine"],
    }


def encode(p, j, work, dest, elapsed, timeout=900):
    rows = [plate(p, j, work, i) for i in indices(j)]
    if p["sources"][j["shot"]]["region"] != "2D" and len(
        {r["sha256"] for r in rows}
    ) != len(rows):
        raise ValueError("duplicate rendered source")
    dest.mkdir(parents=True, exist_ok=True)
    movie = dest / "mezzanine.mp4"
    temp = dest / "encoding.mp4"
    # The sequence is already checked in full. Input and output rates are identical.
    pattern = paths(p, j, work, j["start"])[0].name[:-8] + "%04d.png"
    args = [
        "ffmpeg",
        "-v",
        "error",
        "-xerror",
        "-y",
        "-framerate",
        "24",
        "-start_number",
        str(j["start"]),
        "-i",
        str(work / pattern),
        "-frames:v",
        str(len(rows)),
        "-vsync",
        "0",
        "-c:v",
        "libx264",
        "-preset",
        "slow",
        "-crf",
        "12",
        "-pix_fmt",
        "yuv444p",
        str(temp),
    ]
    start = time.monotonic()
    subprocess.run(args, check=True, timeout=timeout)
    check_media(temp, p["tiers"][-1]["size"], len(rows))
    temp.replace(movie)
    record = {
        **receipt(p, j),
        "frames": rows,
        "sha256": checksum(movie),
        "elapsed_s": elapsed + time.monotonic() - start,
    }
    record["seal"] = digest(record)
    write(dest / "chunk_done.json", record)
    for i in indices(j):
        for f in paths(p, j, work, i):
            f.unlink()
    return record


def verify(p, j, dest):
    r = read(dest / "chunk_done.json")
    seal = r.pop("seal", None)
    if seal != digest(r):
        raise ValueError("receipt integrity")
    if any(r[k] != v for k, v in receipt(p, j).items()):
        raise ValueError("wrong receipt or manifest")
    if [x["frame"] for x in r["frames"]] != list(indices(j)):
        raise ValueError("missing, repeated or reordered frames")
    movie = dest / "mezzanine.mp4"
    if checksum(movie) != r["sha256"]:
        raise ValueError("damaged chunk")
    check_media(movie, r["size"], len(r["frames"]))
    return r


def inventory(p, folder):
    expected = {j["id"] for j in p["jobs"]}
    if (
        len(expected) != len(p["jobs"])
        or {f.name for f in folder.iterdir()} != expected
    ):
        raise ValueError("duplicate, missing or extra chunk")
    seen = {}
    for j in p["jobs"]:
        r = verify(p, j, folder / j["id"])
        if p["sources"][j["shot"]]["region"] != "2D":
            unique = seen.setdefault(j["shot"], set())
            for row in r["frames"]:
                if row["sha256"] in unique:
                    raise ValueError("duplicate rendered source")
                unique.add(row["sha256"])


def retry(fn, timeout, attempts=2):
    deadline = time.monotonic() + timeout
    for attempt in range(attempts):
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise TimeoutError("worker deadline")
        try:
            return fn(remaining)
        except (
            subprocess.CalledProcessError,
            subprocess.TimeoutExpired,
            RuntimeError,
            OSError,
        ) as exc:
            print("failed attempt", attempt + 1, exc, flush=True)
            if attempt + 1 == attempts:
                raise


def pending(p, j, work):
    missing = []
    for i in indices(j):
        try:
            plate(p, j, work, i)
        except (ValueError, KeyError, OSError, TypeError):
            missing.append(i)
            # Quarantine a torn JSON so render_shot never treats it as a completed frame.
            _, meta = paths(p, j, work, i)
            if meta.exists():
                meta.replace(meta.with_suffix(".invalid"))
    return missing


def run(p, j, project):
    validate_plan(p, project, manifests(), head())
    if j not in p["jobs"]:
        raise ValueError("unplanned job")
    dest = FARM / "chunks" / j["id"]
    if (dest / "chunk_done.json").exists():
        return verify(p, j, dest)
    work = FARM / "resume" / p["identity"] / j["id"]
    t = time.monotonic()
    q = next(q for q in project.film["shots"] if q["id"] == j["shot"])
    tier = p["tiers"][-1]

    def render(limit):
        missing = pending(p, j, work)
        print("pending", j["id"], len(missing), flush=True)
        if missing:
            spec = request(
                q,
                "smoke" if p["preset"] == "test" else p["preset"],
                [*tier["size"], tier["spp"]],
                missing,
                work,
                p["identity"],
                gpu=p["gpu"],
            )
            execute(q["region"], [spec], project, limit)

    retry(render, 285 * 60)
    return retry(
        lambda limit: encode(p, j, work, dest, time.monotonic() - t, limit), 15 * 60
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("chunk")
    a = ap.parse_args()
    p = read(FARM / "render_plan.json")
    (j,) = [j for j in p["jobs"] if j["id"] == a.chunk]
    print(run(p, j, load_project())["sha256"])
