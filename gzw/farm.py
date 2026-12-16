"""Deterministic, half-open source ranges. No dependency on the T5 animatic."""

import json
from hashlib import sha256
from math import ceil, isfinite
from pathlib import Path

TIERS = ((1920, 1080, 64), (1920, 1080, 48), (1920, 1080, 32), (1280, 720, 32))
PREVIEW = (960, 540, 16)
SMOKE = (320, 180, 4)
LIMIT = 270 * 60
OVERHEAD = 180
PARALLEL = 20
MAX_JOBS = 60


def digest(value):
    return sha256(
        json.dumps(
            value, sort_keys=True, separators=(",", ":"), allow_nan=False
        ).encode()
    ).hexdigest()


def read(path):
    return json.loads(Path(path).read_text())


def write(path, obj):
    path = Path(path)
    path.parent.mkdir(exist_ok=True, parents=True)
    tmp = path.with_suffix(".pending")
    tmp.write_text(json.dumps(obj, sort_keys=True, indent=2, allow_nan=False) + "\n")
    tmp.replace(path)


def select(project, shots):
    lookup = {q["id"]: q for q in project.film["shots"]}
    ids = list(lookup) if shots == "all" else shots.split(",")
    if not ids or len(ids) != len(set(ids)) or set(ids) - lookup.keys():
        raise ValueError("unknown or duplicate shot")
    return [q for tag, q in lookup.items() if tag in ids]


def matrix_time(tasks):
    # Conservative barrier between waves; order the longest jobs first.
    return sum(sorted((j["seconds"] for j in tasks), reverse=True)[::PARALLEL])


def trial(sources, measurements, quality, base):
    w, h, spp = quality
    factor = w * h * spp / (base[0] * base[1] * base[2])
    jobs = []
    for tag, s in sources.items():
        a, b = s["range"]
        times = measurements[tag]
        if len(times) != 3 or not all(isfinite(t) and t > 0 for t in times):
            raise ValueError("three real positive timings required")
        rate = max(times) * (1 if s["region"] == "2D" else factor)
        # Reserve startup time, per-frame encoding and up to 4 GiB of raw PNG staging.
        unit = rate + 0.5
        cap = min(int((LIMIT - OVERHEAD) / unit), int(4 * 1024**3 / (w * h * 4)))
        if quality == SMOKE:
            cap = min(cap, 60)
        if cap < 1:
            return [], "frame exceeds budget"
        n = ceil((b - a) / cap)
        for i in range(n):
            lo = a + (b - a) * i // n
            hi = a + (b - a) * (i + 1) // n
            jobs.append(
                {
                    "id": f"chunk-{tag}-{lo}-{hi}",
                    "shot": tag,
                    "start": lo,
                    "end": hi,
                    "seconds": ceil(OVERHEAD + (hi - lo) * unit),
                }
            )
    jobs.sort(key=lambda j: (-j["seconds"], j["id"]))
    return jobs, None if len(jobs) <= MAX_JOBS else "more than 60 chunks"


def schedule(sources, measurements, preset, max_hours, allow_reduce=False):
    if not isfinite(max_hours) or max_hours <= 0:
        raise ValueError("wall time")
    levels = {"preview": [PREVIEW], "final": TIERS, "test": [SMOKE]}[preset]
    history = []
    for i, tier in enumerate(levels):
        jobs, issue = trial(sources, measurements, tier, levels[0])
        seconds = matrix_time(jobs)
        if seconds > max_hours * 3600:
            issue = issue or "wall budget"
        history.append(
            {
                "size": list(tier[:2]),
                "spp": tier[2],
                "chunks": len(jobs),
                "wall_s": seconds,
                "runner_s": sum(j["seconds"] for j in jobs),
                "issue": issue,
            }
        )
        if issue is None:
            if i and not allow_reduce:
                raise ValueError(f"explicit reduction approval required: {history}")
            return jobs, history
    raise ValueError(f"infeasible at approved tiers: {history}")


def plan(
    project,
    shots,
    manifests,
    measurements,
    commit,
    preset,
    max_hours,
    allow_reduce=False,
    gpu=False,
    clip=None,
):
    sources = {}
    for q in select(project, shots):
        tag, r = q["id"], q["region"]
        n = q["duration_s"] * 24
        interval = [0, n]
        if clip is not None:
            if preset != "test" or tag != shots or not 0 <= clip[0] < clip[1] <= n:
                raise ValueError("invalid test clip")
            interval = list(clip)
        sources[tag] = {"region": r, "range": interval, "manifest": manifests[r]}
    if preset == "test" and clip is None:
        raise ValueError("test needs explicit clip")
    if set(sources) != set(measurements):
        raise ValueError("measurement set")
    jobs, history = schedule(sources, measurements, preset, max_hours, allow_reduce)
    payload = {
        "version": 1,
        "fps": 24,
        "commit": commit,
        "preset": preset,
        "shots": shots,
        "sources": sources,
        "timings": measurements,
        "max_hours": max_hours,
        "gpu": gpu,
        "allow_reduce": allow_reduce,
        "clip": clip,
        "tiers": history,
        "jobs": jobs,
    }
    return {**payload, "identity": digest(payload)}


def validate_plan(p, project, manifests, commit):
    if p != plan(
        project,
        p["shots"],
        manifests,
        p["timings"],
        commit,
        p["preset"],
        p["max_hours"],
        p["allow_reduce"],
        p["gpu"],
        p["clip"],
    ):
        raise ValueError("plan, task or manifest mismatch")


def receipt(p, j):
    s = p["sources"][j["shot"]]
    tier = p["tiers"][-1]
    return {
        "identity": p["identity"],
        "commit": p["commit"],
        "manifest": s["manifest"],
        "job": j,
        "fps": 24,
        "size": tier["size"],
        "spp": tier["spp"],
        "preset": p["preset"],
    }
