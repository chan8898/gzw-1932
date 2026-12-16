"""T4D finite plan search. All fitted locations and network edges are conjectural."""

from copy import deepcopy
from itertools import combinations, product
from math import floor, sin

from .chikan import MOUTHS
from .chikan_trial import EAST, WEST

BASE = "2d23a173733a54f3566af4d6fc6b457b3c1e5fb9"
HALF = tuple(1.175 if y in (-46, 0) else 1 for y in MOUTHS)
# 1.6 m branch clear strip, 0.55 m setback at the lip.
STRIP = (-26.65, -25.05)


def stations():
    pairs = []
    for i in range(401):
        t = i / 400
        y = -120 + i / 2
        x = -29 + 0.42 * (1 - 2 * t) + 0.92 * t * (1 - t)
        w = 4 + 0.39 * sin(y * 0.21) + 0.22 * sin(y * 0.53)
        pairs.append((x - w / 2, x + w / 2))
    return pairs


def connections(direct):
    # Adjacent stair pairs only. Exclude turns through the well north of P05.
    for i in range(10):
        if i not in direct:
            choices = [j for j in direct if abs(i - j) == 1 and not (j == 4 and i > 4)]
            if not choices:
                return
            j = min(choices, key=lambda j: (abs(MOUTHS[i] - MOUTHS[j]), j))
            yield i, j


def pack(direct, gap):
    start = -120
    spans = []
    for j in (*direct, None):
        end = MOUTHS[j] - HALF[j] if j is not None else 80
        spans.append((start, end))
        if j is not None:
            start = MOUTHS[j] + HALF[j]
    # Allocate via DP. Minimize sum of squared frontage deviations from 4.48,
    # plus a penalty for space left vacant beyond equal clear joints.
    options = {0: (0, [])}
    for a, b in spans:
        nxt = {}
        for n in range(1, 1 + floor((b - a - gap) / (4 + gap))):
            w = min(5, (b - a - (n + 1) * gap) / n)
            pad = (b - a - w * n) / (n + 1)
            error = n * (w - 4.48) ** 2 + (n + 1) * (pad - gap) ** 2
            for k, (score, rows) in options.items():
                if k + n <= 40 and (k + n not in nxt or score + error < nxt[k + n][0]):
                    nxt[k + n] = (
                        score + error,
                        rows + [(a + pad + i * (w + pad), w) for i in range(n)],
                    )
        options = nxt
    return options.get(40)


def layout(pairs, rows, gap, shift):
    west = [
        (-120 + gap + i * (200 - gap) / 44, (200 - 45 * gap) / 44) for i in range(44)
    ]
    lots = []
    for side, ids, places in [(-1, WEST, west), (1, EAST, rows)]:
        for name, (a, w) in zip(ids, places, strict=True):
            edges = pairs[int((a + 120) * 2) : int((a + w + 120) * 2) + 2]
            front = (
                min(x for x, _ in edges) - 0.36 - 0.40
                if side < 0
                else max(x for _, x in edges) + 0.36
            ) - shift
            lots.append((name, front, a, w))
    return lots


def search():
    pairs = stations()
    for extra, gap in product(
        combinations([0, 1, 2, 3, 5, 7, 8, 9], 4), [0.15, 0.20, 0.25, 0.30]
    ):
        ids = tuple(sorted((*extra, 4, 6)))
        links = list(connections(ids))
        fit = pack(ids, gap)
        if len(links) != 4 or not fit:
            continue
        cost, rows = fit
        for step in range(42, 61):
            shift = step / 4
            lots = layout(pairs, rows, gap, shift)
            free = STRIP[0] - max(x + 12.23 for _, x, _, _ in lots[44:])
            if free < 0.15:
                continue
            # Choose three separated wall sections away from every landing and well.
            length = sum(w for _, _, _, w in lots[44:]) * 0.05 / 3
            walls = []
            for target in (-99, -30, 38):
                possible = [
                    y
                    for y in range(target - 6, target + 7)
                    if all(abs(y - c) > length / 2 + 3 for c in MOUTHS)
                ]
                mid = min(possible, key=lambda y: (abs(y - target), y))
                walls.append((mid - length / 2, length))
            distance = sum(abs(MOUTHS[i] - MOUTHS[j]) for i, j in links)
            score = cost + 0.05 * distance + 2 * (shift - 10) + 10 * abs(gap - 0.2)
            yield {
                "score": score,
                "direct": ids,
                "links": links,
                "gap": gap,
                "shift": shift,
                "free": free,
                "lots": lots,
                "walls": walls,
            }


def shortlist():
    return sorted(search(), key=lambda p: p["score"])


def cameras(film, shift):
    if next(q for q in film["shots"] if q["id"] == "S06")["duration_s"] != 28:
        raise ValueError("Archived C→D conversion requires original C inputs")
    seq = {s["id"]: deepcopy(s) for s in film["shots"] if s["region"] == "chikan"}
    x = -29 - shift
    for k in seq["S05"]["camera"]["keys"]:
        k["loc"] = [x, 30 if k["t"] == 0 else 0, 1.6]
    turn = seq["S05"]["camera"]["keys"]
    turn.insert(-1, {**turn[-1], "t": 23.25})
    down = seq["S06"]
    keys = down["camera"]["keys"]
    for k in keys:
        k["t"] += 12
    keys.insert(0, {**keys[0], "loc": [x, 0, 1.6], "t": 0})
    keys.insert(1, {**keys[0], "t": 0.75})
    down["duration_s"] += 12
    return seq
