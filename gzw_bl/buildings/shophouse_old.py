"""E17. Preserve the unbuildable T1 east envelopes as U survey markers."""

from ..roads import old_street
from ..units import Parts
from .architecture import prism


def lots(site):
    for side in (-1, 1):
        for i in range(44):
            a = -120 + i * 4.5
            b = a + 4.48
            if side > 0 and any(a < y + 4 and b > y - 2 for y in [0, -46]):
                continue
            name = f"SH.{side}.{i:02d}"
            rng = site.rng(name)
            setback = rng.uniform(0.06, 0.31)
            edges = [old_street(t) for t in (a, (a + b) / 2, b)]
            front = (
                min(x - w / 2 for x, w in edges) - 0.43 - setback
                if side < 0
                else max(x + w / 2 for x, w in edges) + setback
            )
            e = rng.uniform(*site.params("SH")["eaves_range"])
            yield name, side, a, b, front, e, min(8, e + rng.uniform(0.82, 1.5))


def marker(site, name, a, b, x, e, top):
    # Same T1 upper and lower walls. Keep overhanging trim inside the terrace.
    wall = Parts()
    wall.box(x + 0.08, -24.68, a + 0.04, b - 0.04, 4.96, 8.32)
    wall.box(x, -24.6, a, b, 8.32, 5 + e)
    obj = site.put("SH", name, wall, "blue_brick", approx=True)
    obj["pending"] = "T4_REQUIRED"
    cap = Parts()
    cap.roof(x - 0.06, -24.53, a, b, 5 + e, 5 + top, across=True)
    cap.box(x - 0.06, -24.53, a, b, 5 + e - 0.12, 5 + e)
    site.put("SH", name + ".roof", cap, "tile", approx=True)
    # Surface-only survey indications. No false full-depth room behind them.
    boards = Parts()
    for j in range(22):
        l = a + j * (b - a) / 22
        boards.box(x - 0.022, x, l, l + 0.194, 8.34, 5 + e - 0.13)
    boards.box(x + 0.045, x + 0.08, a + 1.22, b - 1.22, 5.04, 7.59)
    for y in (a + 0.75, b - 1.6):
        boards.box(x - 0.047, x - 0.022, y, y + 0.85, 9.0, 10.65)
    site.put("SH", name + ".marker", boards, "wood", approx=True)


def house(site, name, a, b, front, e, top, ear, red):
    p = site.params("SH")
    d = p["depth"]
    if d != 12 or not 4 <= b - a <= 5:
        raise ValueError("SH dimensions")
    x = front - d
    wall = Parts()
    wall.box(x, front, a, b, 5, 5.22)
    wall.box(x, front - 0.53, a, b, 5.22, 8.32)
    y = (a + b) / 2
    for lo, hi in ((a, y - 1.08), (y + 1.08, b)):
        wall.box(front - 0.53, front, lo, hi, 5.22, 8.32)
    wall.box(front - 0.53, front, y - 1.08, y + 1.08, 7.61, 7.78)
    for i in range(4):
        l = y - 1.08 + i * 0.57
        wall.box(front - 0.53, front, l, l + 0.45, 7.78, 8.12)
    wall.box(front - 0.53, front, y - 1.08, y + 1.08, 8.12, 8.32)
    site.put("SH", name, wall, "red_brick" if red else "blue_brick")
    wood = Parts()
    # U: removable plank doors. Vary board counts, recess and daylight opening
    # within the documented brick jambs. The interior backing stays in place.
    cut = site.rng(name + "/boards")
    count = cut.choice((10, 12, 14))
    gap = cut.choice((0, 0, 1, 2, 3))
    board = 2.16 / count
    for j in range(count):
        if count // 2 - gap <= j < count // 2 + gap:
            continue
        l = y - 1.08 + j * board
        face = front - cut.uniform(0.312, 0.32)
        wood.box(front - 0.52, face, l, l + board - 0.004, 5.22, 7.61)
        wood.box(face, face + 0.012, l + 0.003, l + 0.016, 5.23, 7.6)

    wood.box(x, front, a, b, 8.32, 8.46)
    wood.box(x, front - 0.43, a, b, 8.46, 5 + e)
    for i in range(24):
        l = a + i * (b - a) / 24
        r = l + (b - a) / 24 - 0.005
        for z, t in [(8.46, 9.1), (10.62, 5 + e)] if 6 <= i < 18 else [(8.46, 5 + e)]:
            wood.box(front - 0.43, front, l, r, z, t)
    for i in range(13):
        l = y - 1.12 + i * 2.24 / 12
        wood.box(front - 0.36, front - 0.28, l - 0.018, l + 0.018, 9.1, 10.62)
    for z in (9.1, 9.8, 10.56):
        wood.box(front - 0.36, front - 0.265, y - 1.12, y + 1.12, z, z + 0.06)
    # Threshold and pegged jambs remain inside the 12 m envelope.
    rng = site.rng(name + "/joinery")
    levels = cut.choice(((5.42, 6.27, 7.41), (5.5, 7.22), (5.58, 6.5, 7.26)))
    for sign in (-1, 1):
        midpost = y + sign * 1.021
        wood.box(
            front - 0.319, front - 0.115, midpost - 0.056, midpost + 0.056, 5.22, 7.61
        )
        wood.box(
            front - 0.274, front - 0.086, midpost - 0.059, midpost + 0.059, 9.1, 10.62
        )
        for z in levels:
            u = y + sign * (0.53 + gap * board / 2)
            r = 0.443 - gap * board / 2
            wood.box(front - 0.319, front - 0.276, u - r, u + r, z, z + 0.081)
        for z in (6.13, 6.49):
            u = y + sign * (0.13 + gap * board)
            wood.box(front - 0.32, front - 0.242, u - 0.024, u + 0.024, z, z + 0.097)
    for z, h in ((5.22, 0.08), (7.49, 0.12), (9.1, 0.084), (10.51, 0.11)):
        wood.box(front - 0.28, front - 0.064, y - 1.08, y + 1.08, z, z + h)
    for z in (8.53, 5 + e - 0.34):
        wood.box(front, front + 0.038, a + 0.03, b - 0.03, z, z + 0.094)
    for j in range(9):
        u = a + 0.16 + (b - a - 0.32) * j / 8
        wood.box(front, front + 0.176, u - 0.042, u + 0.042, 5 + e - 0.23, 5 + e - 0.12)
    # Panel variation in the existing window reveals, without changing openings.
    for sign in (-1, 1):
        width = rng.choice((0.16, 0.27, 0.42, 0.55, 0.92))
        u = y + sign * (0.94 - width / 2)
        for j in range(6):
            lo = u - width / 2 + width * j / 6
            wood.box(
                front - 0.256, front - 0.193, lo, lo + width / 6 - 0.003, 9.19, 10.50
            )
    site.put("SH", name + ".timber", wood, "wood")
    void = Parts()
    void.box(front - 0.54, front - 0.51, y - 1.08, y + 1.08, 7.78, 8.12)
    void.box(front - 0.45, front - 0.41, y - 1.12, y + 1.12, 9.1, 10.62)
    site.put("SH", name + ".vents", void, "shadow")
    roof = Parts()
    roof.roof(x - 0.23, front + 0.21, a, b, 5 + e, 5 + top, across=True)
    roof.box(x - 0.23, front + 0.21, a, b, 5 + e - 0.12, 5 + e)
    mid = (x + front) / 2
    roof.box(mid - 0.13, mid + 0.13, a, b, 5 + top - 0.04, 5 + top + 0.09)
    site.put("SH", name + ".roof", roof, "tile")
    if ear:
        gable = Parts()
        for l in (a, b - 0.10):
            prism(
                gable,
                [
                    (x, 5 + e - 0.2),
                    (front, 5 + e - 0.2),
                    (front, 5 + e + 0.31),
                    (mid + 2, 5 + top),
                    (mid + 1, 5 + top + 0.26),
                    (mid + 0.77, 5 + top + 0.54),
                    (mid - 0.77, 5 + top + 0.54),
                    (mid - 1, 5 + top + 0.26),
                    (mid - 2, 5 + top),
                    (x, 5 + e + 0.31),
                ],
                l,
                l + 0.1,
            )
        site.put("SH", name + ".gable", gable, "blue_brick")
    # A single pitched pair repeated along the ridge.
    tile = Parts()
    for start, end in ((x - 0.23, mid), (front + 0.21, mid)):
        prism(
            tile,
            [
                (min(start, end), 5 + (e if start < end else top)),
                (max(start, end), 5 + (top if start < end else e)),
                (max(start, end), 5 + (top if start < end else e) + 0.045),
                (min(start, end), 5 + (e if start < end else top) + 0.045),
            ],
            a,
            a + 0.07,
        )
    obj = site.put("SH", name + ".ribs", tile, "tile")
    mod = obj.modifiers.new("Tile", "ARRAY")
    mod.count = 22
    mod.use_relative_offset = False
    mod.use_constant_offset = True
    mod.constant_offset_displace = (0, 0.202, 0)


def build(params, rng):
    site = params["site"]
    lots_all = list(lots(site))
    west = [n for n, s, *_ in lots_all if s < 0]
    ears = rng.sample(west, round(len(west) * site.params("SH")["gable_fraction"]))
    for name, side, a, b, x, e, top in lots_all:
        if side > 0:
            marker(site, name, a, b, x, e, top)
        else:
            house(site, name, a, b, x, e, top, name in ears, rng.random() < 0.16)
    # Short red parapet runs with open square lookout apertures, at clear landing edges.
    parapet = Parts()
    for start in (-44.74, 4.72):
        for j in range(4 if start < 0 else 1):
            l = start + j * 1.04
            for z, t in ((5, 6.37), (6.56, 7.1)):
                parapet.box(-24.79, -24.51, l, l + 1.04, z, t)
            for a, b in ((l, l + 0.435), (l + 0.605, l + 1.04)):
                parapet.box(-24.79, -24.51, a, b, 6.37, 6.56)
    site.put("SH", "lookout", parapet, "red_brick", approx=True)
