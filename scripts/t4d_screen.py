"""Export the full bounded search, cut timings and a capacity certificate without bpy."""

import csv
import json
import sys
from itertools import pairwise
from math import dist, floor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from gzw.chikan_d import MOUTHS, cameras, shortlist
from gzw.chikan_trial import spans
from gzw.model import load_project
from gzw.timing import timeline


def capacity(width=4, gap=0.20):
    # No side margins charged against the lane or street ends. This is an upper bound.
    if width <= 0 or gap < 0:
        raise ValueError("bad measurement")
    return [floor((b - a + gap) / (width + gap) + 1e-10) for a, b in spans()]


def transitions(project, p):
    base = project.film["shots"]
    seq = cameras(project.film, p["shift"])
    candidate = [seq.get(q["id"], q) for q in base]
    c = timeline(base)
    d = timeline(candidate)
    result = {}
    for key, tl in [("C", c), ("D", d)]:
        times = {s["id"]: s["start_frame"] / 24 for s in tl["shots"]}
        cues = []
        for q in project.subtitles["cues"]:
            delay = 12 if key == "D" and q["shot"] == "S06" else 0
            a, b = q["start_s"] + delay, q["end_s"] + delay
            offset = times[q["shot"]]
            cues.append(
                {
                    "shot": q["shot"],
                    "relative_s": [a, b],
                    "global_s": [a + offset, b + offset],
                    "text": q["text"],
                }
            )
        result[key] = {
            "timeline": tl,
            "cues": cues,
            "camera": {
                q["id"]: q["camera"]
                for q in (base if key == "C" else candidate)
                if q["id"] in seq
            },
        }

    # Source timeline counts an incoming dissolve at the start of S07.
    def xy(shot, f):
        a, b = next(
            (a, b)
            for a, b in pairwise(seq[shot]["camera"]["keys"])
            if a["t"] * 24 <= f <= b["t"] * 24
        )
        t = (f / 24 - a["t"]) / (b["t"] - a["t"])
        return [u + t * (v - u) for u, v in zip(a["loc"][:2], b["loc"][:2])]

    result["D"]["S06_S07_dissolve_xy_gap_m"] = [
        round(dist(xy("S06", 942 + i), xy("S07", i)), 5) for i in range(18)
    ]
    return result


def main():
    out = ROOT / "out/T4D"
    out.mkdir(parents=True, exist_ok=True)
    plans = shortlist()
    with (out / "screen.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            [
                "rank",
                "score",
                "west_m",
                "gap_m",
                "rear_clear_m",
                "direct_y",
                "branch_y_to_direct_y",
                "min_w",
                "max_w",
                "wall_m",
            ]
        )
        for rank, q in enumerate(plans, 1):
            widths = [r[3] for r in q["lots"]]
            w.writerow(
                [
                    rank,
                    round(q["score"], 6),
                    q["shift"],
                    q["gap"],
                    round(q["free"], 6),
                    " ".join(str(MOUTHS[i]) for i in q["direct"]),
                    " ".join(f"{MOUTHS[i]}>{MOUTHS[j]}" for i, j in q["links"]),
                    round(min(widths), 6),
                    round(max(widths), 6),
                    round(sum(v for _, v in q["walls"]), 6),
                ]
            )
    review = transitions(load_project(), plans[0])
    (out / "timing.json").write_text(
        json.dumps(review, indent=2, ensure_ascii=False) + "\n"
    )
    print(
        "2D 70 x 4 x 19 = 5320, feasible",
        len(plans),
        "topologies",
        len({q["direct"] for q in plans}),
    )
    for gap in (0, 0.001, 0.15, 0.2, 0.25, 0.3):
        c = capacity(4, gap)
        print("ten straight lanes gap", gap, c, sum(c))
    for key in ("C", "D"):
        t = review[key]["timeline"]
        print(key, t["duration_s"], t["total_frames"], t["shots"][-4:])
    print(
        "S06/S07 XY offset, 18 dissolve frames",
        review["D"]["S06_S07_dissolve_xy_gap_m"],
    )


if __name__ == "__main__":
    main()
