"""Measure renders and emit a pinned matrix. Run from the checkout root."""

import argparse
import json
import os
import resource
import subprocess
import sys
import time
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
from make_map import frame
from make_titles import end_card
from PIL import Image

from gzw.farm import PREVIEW, SMOKE, TIERS, digest, plan, read, select, write
from gzw.model import load_project

FARM = Path("out/farm")
BUILD = Path("build")


def head():
    return subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()


def manifests():
    return {
        r: read(f)["hash"]
        for f in BUILD.glob("*_manifest.json")
        for r in [f.name.removesuffix("_manifest.json")]
    } | {"2D": digest(["2D", head()])}


def fields(tag, mode, preset, f):
    return f"{tag}_{mode}_{preset}_{f:04d}"


def draw(tag, i, project, size):
    count = next(q["duration_s"] * 24 for q in project.film["shots"] if q["id"] == tag)
    im = frame(i / (count - 1)) if tag == "S00" else end_card()
    return im.resize(size, Image.Resampling.LANCZOS)


def request(q, preset, tier, indices, directory, identity, mode="trial", gpu=False):
    return {
        "commit": head(),
        "identity": identity,
        "shot": q["id"],
        "frames": list(indices),
        "directory": str(directory),
        "size": list(tier[:2]),
        "spp": tier[2],
        "mode": mode,
        "gpu": gpu,
        "preset": preset,
        "manifest": manifests()[q["region"]],
    }


def execute(region, requests, project, timeout):
    directory = Path(requests[0]["directory"])
    directory.mkdir(parents=True, exist_ok=True)
    if region == "2D":
        for req in requests:
            for i in req["frames"]:
                t = time.monotonic()
                stem = fields(req["shot"], req["mode"], req["preset"], i)
                draw(req["shot"], i, project, tuple(req["size"])).save(
                    directory / (stem + ".png")
                )
                params = {
                    k: req[k]
                    for k in (
                        "mode",
                        "shot",
                        "size",
                        "spp",
                        "manifest",
                        "commit",
                        "preset",
                    )
                }
                params.update(engine="2D", frame=i, farm=req["identity"])
                write(
                    directory / (stem + ".json"),
                    {
                        "seconds": time.monotonic() - t,
                        "params": params,
                        "sha256": sha256(
                            (directory / (stem + ".png")).read_bytes()
                        ).hexdigest(),
                    },
                )
        return
    job = directory / (region + ".json")
    write(job, requests)
    subprocess.run(
        [
            "blender",
            "-b",
            str(BUILD / f"{region}_1932.blend"),
            "-t",
            "4",
            "--python-exit-code",
            "1",
            "-P",
            "scripts/farm_frames.py",
            "--",
            str(job),
        ],
        check=True,
        timeout=timeout,
    )


def benchmark(p, shots, preset, gpu=False, smoke=False):
    directory = Path("out/ci") if smoke else FARM / "bench"
    tier = {"preview": PREVIEW, "final": TIERS[0], "smoke": SMOKE}[preset]
    groups = {}
    for q in select(p, shots):
        n = q["duration_s"] * 24
        key = [n // 2] if smoke else [0, n // 2, n - 1]
        modes = ["trial", "evidence"] if smoke and q["region"] != "2D" else ["trial"]
        for mode in modes:
            groups.setdefault(q["region"], []).append(
                request(q, preset, tier, key, directory, "benchmark", mode, gpu)
            )
    for region, requests in groups.items():
        execute(region, requests, p, 18000)
        for req in requests:
            tag = req["shot"]
            stats = [
                read(directory / (fields(tag, req["mode"], preset, f) + ".json"))
                for f in req["frames"]
            ]
            if smoke:
                continue
            record = {
                "request": req,
                "seconds": [row["seconds"] for row in stats],
                "peak_kib": resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,
            }
            write(FARM / "metrics" / (tag + ".json"), record)
            print("MEASURED", record, flush=True)


def collect(p, args):
    metrics = {}
    for q in select(p, args.shots):
        tag = q["id"]
        item = read(FARM / "metrics" / (tag + ".json"))
        n = q["duration_s"] * 24
        tier = {"preview": PREVIEW, "final": TIERS[0], "test": SMOKE}[args.preset]
        if item["request"] != request(
            q,
            "smoke" if args.preset == "test" else args.preset,
            tier,
            [0, n // 2, n - 1],
            FARM / "bench",
            "benchmark",
            gpu=args.gpu,
        ):
            raise ValueError("benchmark provenance " + tag)
        metrics[tag] = item["seconds"]
    result = plan(
        p,
        args.shots,
        manifests(),
        metrics,
        head(),
        args.preset,
        args.hours,
        args.allow_reduce,
        args.gpu,
        clip=[192, 312] if args.preset == "test" else None,
    )
    write(FARM / "render_plan.json", result)
    print("TIERS", result["tiers"])
    output("matrix", {"include": [{"chunk": j["id"]} for j in result["jobs"]]})


def output(key, obj):
    if "GITHUB_OUTPUT" in os.environ:
        with open(os.environ["GITHUB_OUTPUT"], "a") as f:
            print(key + "=" + json.dumps(obj, separators=(",", ":")), file=f)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("action", choices=["smoke", "benchmark", "matrix", "select"])
    ap.add_argument("--shots", default="all")
    ap.add_argument("--preset", choices=("preview", "final", "test"), default="preview")
    ap.add_argument("--hours", type=float, default=8)
    ap.add_argument("--allow-reduce", action="store_true")
    ap.add_argument("--gpu", action="store_true")
    a = ap.parse_args()
    p = load_project()
    if a.action == "select":
        output("shots", [q["id"] for q in select(p, a.shots)])
    elif a.action == "matrix":
        collect(p, a)
    elif a.action == "smoke":
        benchmark(p, "all", "smoke", smoke=True)
    else:
        benchmark(p, a.shots, "smoke" if a.preset == "test" else a.preset, a.gpu)
