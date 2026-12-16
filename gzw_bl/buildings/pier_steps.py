"""E14, B09. One extended middle landing on each full flight."""

from itertools import pairwise

from gzw.chikan import MOUTHS

from ..units import Parts
from .architecture import turn


def build(params, rng):
    site, key = params["site"], params["key"]
    p = site.params(key)
    if not p["dry"]:
        raise ValueError("H05")
    if key == "P_others":
        centers = [y for y in MOUTHS if y not in p["exclude_y"]]
        assert len(centers) == p["count"]
        for i, y in enumerate(centers):
            stone = Parts()
            for j in range(12):
                stone.box(
                    -4 - 20.5 * (j + 1) / 12, -4 - 20.5 * j / 12, y - 1, y + 1, 0, (j + 1) * 5 / 12
                )
            site.put(key, f"pier_U{i}", stone, "stone", approx=True)
        return
    x, y = site.xy(key)
    n, w = p["steps"], p["width"] / 2
    run = p["length"] / (n + 1)
    rise = p["drop"] / n
    side, stone, moss = Parts(), Parts(), Parts()
    for i in range(1, n + 1):
        a = x - run * (2 if i == n // 2 else 1)
        h = rise * i
        for left, right in [(-w, -w + 0.04), (w - 0.04, w)]:
            side.box(a, x, y + left, y + right, 0, h)
        if i == 1:
            side.quad((a, y - w, 0), (x, y - w, 0), (x, y + w, 0), (a, y + w, 0))
        else:
            side.box(a, x, y - w + 0.04, y + w - 0.04, 0, h - rise)
        rows = []
        for j in range(13):
            f = j / 6 - 1
            t = h - 0.009 * (1 - f * f) ** 2
            rows.append(
                [
                    (u, y + f * (w - 0.04), z)
                    for u, z in (
                        (a, h - rise),
                        (x, h - rise),
                        (x, t - 0.024),
                        (x - 0.006, t - 0.009),
                        (x - 0.022, t),
                        (a + 0.008, t),
                    )
                ]
            )
        for left, right in pairwise(rows):
            for j in range(6):
                k = (j + 1) % 6
                stone.quad(left[j], right[j], right[k], left[k])
        moss.box(
            a, a + 0.008, y - w + 0.04, y - w + 0.04 + rng.uniform(0.14, 0.61), h - 0.04, h - 0.001
        )
        x = a
    site.put(key, key, side, "stone")
    site.put(key, key + ".worn", stone, "stone")
    site.put(key, key + ".seams", moss, "bark")
    if p["well"]:
        ring = Parts()
        turn(ring, -25.46, y + 1.96, [(5, 0.52), (5.57, 0.52), (5.62, 0.59), (5.72, 0.59)], 24)
        site.put(key, key + ".well", ring, "granite", approx=True)
        dark = Parts()
        turn(dark, -25.46, y + 1.96, [(5.72, 0.43), (5.73, 0.43)], 24)
        site.put(key, key + ".well.inside", dark, "shadow", approx=True)
