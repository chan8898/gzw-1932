"""Report measured throughput and every SPEC tier, including infeasible ones."""

import argparse
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from gzw.farm import TIERS, matrix_time, read, trial, write
from gzw.model import load_project


def report(project, metrics):
    sources = {}
    times = {}
    commits = set()
    for q in project.film["shots"]:
        k = q["id"]
        item = metrics[k]
        spec = item["request"]
        n = q["duration_s"] * 24
        if (
            spec["shot"],
            spec["preset"],
            spec["frames"],
            spec["size"],
            spec["spp"],
            spec["gpu"],
        ) != (k, "final", [0, n // 2, n - 1], [1920, 1080], 64, False):
            raise ValueError("incompatible measurement " + k)
        commits.add(spec["commit"])
        times[k] = item["seconds"]
        sources[k] = {"region": q["region"], "range": [0, n]}
    if len(commits) != 1 or len(metrics) != len(sources):
        raise ValueError("mixed measurement set")
    tiers = []
    for tier in TIERS:
        jobs, reason = trial(sources, times, tier, TIERS[0])
        wall = matrix_time(jobs)
        hours = sum(j["seconds"] for j in jobs) / 3600
        five = sum(sorted((j["seconds"] for j in jobs), reverse=True)[::5]) / 3600
        tiers.append(
            {
                "quality": tier,
                "chunks": len(jobs),
                "longest_s": max((j["seconds"] for j in jobs), default=None),
                "runner_h": round(hours, 3),
                "waves_20_h": round(wall / 3600, 3),
                "waves_5_h": round(five, 3),
                "reject": reason or ("wall > 8h" if wall > 8 * 3600 else None),
            }
        )
    mean = sum(
        statistics.mean(times[tag]) * s["range"][1] for tag, s in sources.items()
    )
    return {
        "metrics": metrics,
        "tiers": tiers,
        "mean_runner_hours": round(mean / 3600, 3),
        "runner_minutes": round(mean / 60, 2),
        "mean_ideal_20_h": round(mean / 72000, 3),
        "source_frames": sum(s["range"][1] for s in sources.values()),
        "timeline_frames": 4812,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path)
    parser.add_argument("--out", default="out/T6/cost.json")
    args = parser.parse_args()
    result = report(
        load_project(), {p.stem: read(p) for p in args.directory.glob("*.json")}
    )
    write(args.out, result)
    print(result["mean_runner_hours"], result["tiers"])
