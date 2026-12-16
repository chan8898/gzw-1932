"""Pavement ribbons are stored as paired section vertices for physical measurement."""

import itertools
from math import cos, radians, sin

from .terrain import elevation, plane
from .units import Parts


def ribbon(sections):
    mesh = Parts()
    for left, right in sections:
        i = len(mesh.verts)
        mesh.verts.extend([left, right])
        if i:
            mesh.faces.append((i - 2, i - 1, i + 1, i))
    return mesh


def channel(site, key, name, points):
    # Cross-section with a recessed bed and two battered stone banks.
    bed = Parts()
    for left, right in points:
        for f, d in [(0, 0), (0.15, 0.015), (0.23, -0.22), (0.77, -0.22), (0.85, 0.015), (1, 0)]:
            x, y, z = (a + (b - a) * f for a, b in zip(left, right))
            bed.verts.append((x, y, z + d))
        i = len(bed.verts) - 6
        if i:
            bed.faces.extend((i + j - 6, i + j - 5, i + j + 1, i + j) for j in range(5))
    site.put(key, name, bed, "granite")


def xiying(site):
    cuts = []
    for key in ("R01", "R02", "R02x", "R02y"):
        p = site.params(key)
        (x, y), (u, v) = p["centerline"]
        vertical = x == u
        w = p["width"] / 2
        a, b = (y, v) if vertical else (x, u)

        def at(t, s, offset=0, x=x, y=y, vertical=vertical):
            xx, yy = (x + s, t) if vertical else (t, y - s)
            return (xx, yy, elevation(site, xx) + offset)

        road = ribbon(
            [
                (
                    at(t, -w, 0.012 if key == "R02" else 0.009),
                    at(t, w, 0.012 if key == "R02" else 0.009),
                )
                for t in (a, b)
            ]
        )
        site.put(key, key, road, "road")
        # Leave an uninterrupted crossing at each junction.
        if vertical:
            spans = [(a, -4.9), (4.9, b)]
        else:
            spans = [(a, -549.4), (-540.6, -254.4), (-245.6, b - 0.4)]
        for side in [-1, 1]:
            l, r = sorted((side * w, side * (w + p["drain_width"])))
            for j, (start, end) in enumerate(spans):
                pairs = [(at(t, l), at(t, r)) for t in (start, end)]
                channel(site, key, f"{key}.drain.{side}.{j}", pairs)
                corners = [pt for pair in pairs for pt in pair]
                xs, ys, _ = zip(*corners)
                cuts.append((min(xs), max(xs), min(ys), max(ys)))
    return cuts


def old_street(y):
    # Quadratic through three provisional control offsets, plus two width frequencies.
    t = (y + 120) / 200
    return -29 + 0.42 * (1 - 2 * t) + 0.23 * 4 * t * (1 - t), 4 + 0.39 * sin(y * 0.21) + 0.22 * sin(
        y * 0.53
    )


def flagstones(site):
    road, drain = [], []
    shoulders, slabs, covers = Parts(), Parts(), Parts()
    rng = site.rng("R05")
    rows = 400
    for i in range(rows + 1):
        y = -120 + i * 0.5
        x, w = old_street(y)
        left, right = x - w / 2, x + w / 2
        road.append(((left, y, 5), (right, y, 5)))
        drain.append(((left - 0.36, y, 5), (left, y, 5)))
        if not i:
            continue
        a, b = road[-2][0][0], road[-2][1][0]
        for lo, hi, l, r in [(-34, a - 0.36, -34, left - 0.36), (b, -25, right, -25)]:
            shoulders.quad((lo, y - 0.5, 5), (hi, y - 0.5, 5), (r, y, 5), (l, y, 5))
        if i % 9 in (0, 1):
            covers.box(min(a, left) - 0.4, max(a, left) + 0.03, y - 0.499, y - 0.001, 5.016, 5.045)
        # Staggered transverse slabs with slightly chamfered edges and open joints.
        seams = (
            [0]
            + [
                f + rng.uniform(-0.045, 0.045)
                for f in ((0.17, 0.5, 0.83) if i % 2 else (0.33, 0.67))
            ]
            + [1]
        )
        for s, e in itertools.pairwise(seams):
            top = 5 + rng.uniform(0.014, 0.022)
            v = []
            for z, gap in [(5, 0.004), (top, 0.013)]:
                for f, offset, delta in [
                    (s, gap, gap),
                    (e, -gap, gap),
                    (e, -gap, 0.5 - gap),
                    (s, gap, 0.5 - gap),
                ]:
                    xx = (a + (b - a) * f) * (1 - 2 * delta) + (left + w * f) * 2 * delta
                    v.append((xx + offset, y - 0.5 + delta, z))
            slabs.add(v, [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    site.put("R05", "R05", ribbon(road), "stone")
    site.put("R05", "R05.flags", slabs, "stone")
    site.put("land_ck", "R05.shoulders", shoulders, "soil")
    channel(site, "R05", "R05.drain", drain)
    site.put("R05", "R05.covers", covers, "tile", approx=True)


def chikan(site):
    flagstones(site)
    w = site.params("R06")["width"] / 2
    sections = [((-w, y, 0.015), (w, y, 0.015)) for y in (-250, 250)]
    site.put("R06", "R06", ribbon(sections), "transition")
    from gzw.chikan import MOUTHS

    # Leave uninterrupted stone landings and building foundations. West drain
    # runs along the inner edge of the column line, clear of the arcade posts.
    gaps = [(y - 1.2, y + 1.2) for y in MOUTHS if y not in (0, -46)] + [
        (-47.55, -44.8),
        (-1.55, 19.2),
    ]
    spans = []
    start = -250
    for lo, hi in sorted(gaps):
        spans.append((start, lo))
        start = hi
    spans.append((start, 250))
    for i, (lo, hi) in enumerate(spans):
        channel(site, "R06", f"R06.drain.{i}", [((-5, y, 0), (-4.6, y, 0)) for y in (lo, hi)])
    walks = Parts()
    for a, b in [(-7, -5), (-4.6, -4), (4, 7)]:
        for c, d in [(-250, -3.5), (3.5, 250)] if a > 0 else spans:
            plane(walks, a, b, c, d, 0.018)
    site.put("R06", "R06.walks", walks, "stone")
    p = site.params("R_dz")
    w = p["width"] / 2
    site.put(
        "R_dz",
        "R_dz",
        ribbon([((x, y + w, 0.02), (x, y - w, 0.02)) for x, y in p["centerline"]]),
        "road",
    )
    p = site.params("R08")
    w = p["width"] / 2
    dx, dy = p["block"]
    for i, x in enumerate(range(7 + dx, 220, dx)):
        site.put(
            "R08",
            f"R08.ns.{i}",
            ribbon([((x - w, y, 0.012), (x + w, y, 0.012)) for y in (-240, 240)]),
            "road",
        )
    for i, y in enumerate(range(-240, 241, dy)):
        if y:
            site.put(
                "R08",
                f"R08.ew.{i}",
                ribbon([((x, y + w, 0.016), (x, y - w, 0.016)) for x in (7, 220)]),
                "road",
            )


def rural(site):
    p = site.params("R09")
    x, y = site.xy("R09")
    sections = []
    tracks = [[], []]
    n = p["segment_length"]
    for i in range(n + 1):
        theta = radians(15) * max(0, (i - 360) / (n - 360))

        def pos(d, z, x=x, y=y, theta=theta):
            return x + d * cos(theta), y - d * sin(theta), z

        w = p["width"] / 2
        sections.append((pos(-w, 0.012), pos(w, 0.012)))
        for track, d in zip(tracks, (-0.8, 0.8)):
            track.append((pos(d - 0.08, 0.015), pos(d + 0.08, 0.015)))
        x += sin(theta)
        y += cos(theta)
    site.put("R09", "R09", ribbon(sections), "road")
    for i, track in enumerate(tracks):
        site.put("R09", f"R09.rut.{i}", ribbon(track), "rut")


def build(site):
    if site.region == "xiying":
        return xiying(site)
    if site.region == "chikan":
        chikan(site)
    else:
        rural(site)
    return []
