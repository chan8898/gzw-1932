"""Frame-accurate edits. Keep the sparse animatic sampling separate from camera time."""

from itertools import pairwise

from .timing import timeline


def indices(name, n):
    # Always include the centre contact plate, even when the duration is even.
    head = {0, n // 2, n - 1}
    if name == "S06":
        head.update(range(n - 18, n, 2))
    if name == "S07":
        head.update(range(0, 18, 2))
        head.add(17)
    anchors = {
        "S02": [336, 408],
        "S03b": [192],
        "S03c": [168],
        "S04a": [72, 80, 88, 92, 100, 104, 112, 120],
        "S05": [528, 534, 540, 546, 552, 558],
        "S06": [18, 288, 864],
        "S07": [192, 222, 252, 282, 312],
    }
    head.update(anchors.get(name, []))
    while len(head) < 24:
        lo, hi = max(pairwise(sorted(head)), key=lambda p: p[1] - p[0])
        head.add(2 * round((lo + hi) / 4))
    assert len(head) == 24 and min(head) == 0 and max(head) == n - 1
    return sorted(head)


def layers(cut, frame):
    if not 0 <= frame < cut["total_frames"]:
        raise ValueError(frame)
    active = [s for s in cut["shots"] if s["start_frame"] <= frame < s["end_frame"]]
    if len(active) not in (1, 2):
        raise ValueError("gap or triple exposure")
    weight = 1
    if len(active) == 2:
        last = active[-1]
        width = last["overlap_frames"]
        if active[0]["end_frame"] - last["start_frame"] != width:
            raise ValueError("bad dissolve")
        weight = (frame - last["start_frame"] + 1) / (width + 1)
    return [
        (s["id"], frame - s["start_frame"], weight if s == active[-1] else 1 - weight)
        for s in active
    ]


def cues(project):
    cut = timeline(project.film["shots"], project.film["fps"])
    ids = {q["id"]: q for q in cut["shots"]}
    result = []
    for c in project.subtitles["cues"]:
        q = ids[c["shot"]]
        a, b = [q["start_frame"] + c[k] * cut["fps"] for k in ("start_s", "end_s")]
        if not q["start_frame"] <= a < b <= q["end_frame"] or (
            result and a < result[-1][1]
        ):
            raise ValueError("cue outside shot or overlapping")
        result.append((a, b, c["text"]))
    return result
