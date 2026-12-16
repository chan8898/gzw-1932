"""E08. The articulated south front and east return are visible together in S02."""

from math import cos, pi, radians, sin, tan

from .architecture import Building, prism, turn, vase


def flight(face, name, c, start, end, top, half, flare, count):
    treads = face.part(name, "stone")
    parapet = face.part(name + ".rail")

    def edge(i, s):
        f = i / count
        return c + s * (half + flare * (1 - f)), end - (end - start) * (1 - f) * (1 - 0.12 * s * s)

    for i in range(count):
        z = (i + 1) * top / count
        for j in range(20):
            s, t = j / 10 - 1, j / 10 - 0.9
            corners = [edge(i, s), edge(i, t), edge(i + 1, t), edge(i + 1, s)]
            treads.add(
                [(x, y, h) for h in (-0.01, z) for x, y in corners],
                [
                    (0, 3, 2, 1),
                    (4, 5, 6, 7),
                    (0, 1, 5, 4),
                    (1, 2, 6, 5),
                    (2, 3, 7, 6),
                    (3, 0, 4, 7),
                ],
            )
        for sign in (-1, 1):
            x, y = edge(i, sign)
            height = 0.23 if count > 6 else 0.43
            parapet.box(x - 0.14, x + 0.14, y - 0.15, y + 0.19, 0, z + height)
            if count > 6:
                vase(parapet, x, y, z + height)
                xx, yy = edge(i + 1, sign)
                h = z + height + 0.67
                parapet.add(
                    [
                        (a + dx, b, k + dz)
                        for a, b, k in [(x, y, h), (xx, yy, h + top / count)]
                        for dx, dz in [
                            (-0.14, 0),
                            (0.14, 0),
                            (0.14, 0.12),
                            (-0.14, 0.12),
                        ]
                    ],
                    [
                        (0, 1, 2, 3),
                        (4, 7, 6, 5),
                        (0, 4, 5, 1),
                        (1, 5, 6, 2),
                        (2, 6, 7, 3),
                        (3, 7, 4, 0),
                    ],
                )
    treads.box(c - half, c + half, end, end + 0.88, -0.02, top)


def clock(b, w, d, h):
    # The upper clock housing and the four faces share the true centre line.
    f = b.face()
    tower = f.part("shaft")
    tower.box(-w / 2, w / 2, -d / 2, d / 2, b.p["eaves"], h - 0.9)
    tower.box(-w / 2 - 0.14, w / 2 + 0.14, -d / 2 - 0.14, d / 2 + 0.14, h - 1.04, h - 0.88)
    cap = f.part("tower", "tile", True)
    cap.roof(
        -w / 2 - 0.15,
        w / 2 + 0.15,
        -d / 2 - 0.15,
        d / 2 + 0.15,
        h - 0.88,
        h - 0.22,
        0.495,
    )
    turn(cap, 0, 0, [(h - 0.24, 0.12), (h - 0.15, 0.09), (h, 0.022)])
    for side in "SENW":
        face = b.face(side)
        y = -(d if side in "SN" else w) / 2
        for x in [-1.94, 1.94]:
            face.part("clockPiers").box(x - 0.12, x + 0.12, y - 0.095, y + 0.02, 12.65, h - 0.96)
        z = h - 1.34
        for r, offset, key, mat in [
            (0.61, 0.20, "bezel", "shadow"),
            (0.54, 0.23, "dial", "lime"),
        ]:
            prism(
                face.part(key, mat),
                [(r * cos(i * pi / 24), z + r * sin(i * pi / 24)) for i in range(48)],
                y - offset,
                y + 0.01,
            )
        ink = face.part("ticks", "shadow")
        for i in range(12):
            t = i * pi / 6
            prism(
                ink,
                [
                    (u * cos(t) - v * sin(t), z + u * sin(t) + v * cos(t))
                    for u, v in (
                        (0.39, -0.024),
                        (0.49, -0.024),
                        (0.49, 0.024),
                        (0.39, 0.024),
                    )
                ],
                y - 0.25,
                y - 0.23,
            )
        ink.box(-0.035, 0.035, y - 0.26, y - 0.24, z - 0.05, z + 0.365)
        ink.box(-0.37, 0.01, y - 0.26, y - 0.24, z - 0.03, z + 0.03)


def build(params, rng):
    b = Building(params)
    p = b.p
    w, d = p["size"]
    h = p["eaves"]
    base, second, third = p["floors"]
    if abs(base + second + third - h) > 0.0001:
        raise ValueError("B01 floor heights do not reach the specified eaves")
    bays, center = p["bays_front"], p["center_bays"]
    if type(bays) is not int or bays < center or (bays - center) % 2 or center % 2 != 1:
        raise ValueError("B01 requires symmetrical bays around a central entrance")
    support = p["veranda_support"]
    if support not in ("券", "方柱"):
        raise ValueError("Unknown B01 veranda support")
    step_front = w / bays
    wing = (bays - center) // 2
    side_doors = {max(0, wing - 1), min(bays - 1, bays - wing)}
    if step_front < 2.5:
        raise ValueError("B01 bays too narrow for the side doors")
    veranda = p["veranda"]
    east_inner = w / 2 - veranda
    south_inner = -d / 2 + veranda
    f = b.face()
    # Solid core stops behind the reveals. Front and east arcades have open air behind.
    f.part("").box(-14.45, east_inner - 0.70, south_inner + 0.60, 9.95, -0.04, h)
    f.part("plinth", "granite").box(-15, 15, -10.5, 10.5, -0.06, 0.37)
    for j in range(bays):
        a = -w / 2 + j * step_front
        f.windows(
            a,
            a + step_front,
            -10.5,
            0.37,
            base,
            1,
            door=0 if j in side_doors else -1,
            mat="stone",
            sill=0.64,
        )
    b.face("E").windows(-10.5, 10.5, -15, 0.37, base, 5, mat="stone", end_cuts=(0.52, 0))
    f.part("basement", "stone").box(-15, 14.45, -9.95, 10.5, 0.37, base)
    f.part("basement", "stone").box(-15, 15, -10.52, 10.5, 0.36, 0.395)
    for face, y, n, width in [(f, -10.5, bays, w), (b.face("E"), -15, 5, 21)]:
        for j in range(n):
            c = -width / 2 + (j + 0.5) * width / n
            gap = 1.04 if face is f and j in side_doors else 0.85
            for a, t in [
                (c - width / (2 * n), c - gap),
                (c + gap, c + width / (2 * n)),
            ]:
                for i in range(1, 7):
                    face.part("baseJoints", "granite").box(
                        a, t, y - 0.04, y, 0.37 + i * 0.39, 0.39 + i * 0.39
                    )
    for floor, (z, top) in enumerate(((base, base + second), (base + second, h))):
        f.part("belts").box(-15.12, 15.12, -10.63, 10.62, z - 0.22, z)
        f.part("belts").box(-15.05, 15.05, -10.56, 10.58, z - 0.36, z - 0.22)
        # Return at the two breaks of the central projection, behind the piers.
        if wing:
            for sign in (-1, 1):
                x = sign * center * step_front / 2
                f.part("returns").box(x - 0.23, x + 0.23, -10.48, -9.65, z, top - 0.24)
        for side, a, length, n, y in [
            ("S", -15, w, p["bays_front"], -d / 2),
            ("E", -10.05 + 0.46, 20.55 - 0.46, 5, -w / 2),
        ]:
            face = b.face(side)
            step = length / n
            for i in range(n):
                c = a + (i + 0.5) * step
                projected = side == "S" and abs(i - n // 2) <= p["center_bays"] // 2
                v = y if side == "E" or projected else y + 0.45
                if support == "券":
                    face.arch("arcade", c, v, z, step - 0.58, top - z - 0.24, 0.46, ring=0.29)
                else:
                    # Half piers meet at bay boundaries, with a continuous lintel.
                    col = face.part("square")
                    for x in (c - step / 2, c + step / 2 - 0.29):
                        col.box(x, x + 0.29, v - 0.08, v + 0.46, z, top - 0.59)
                        col.box(x, x + 0.29, v - 0.14, v + 0.46, top - 0.59, top - 0.5)
                    face.part("lintel").box(
                        c - step / 2, c + step / 2, v - 0.1, v + 0.46, top - 0.5, top - 0.21
                    )
                if not (floor == 0 and side == "S" and i == n // 2):
                    face.balustrade(c - step / 2 + 0.25, c + step / 2 - 0.25, v + 0.18, z)
            if side == "S":
                # Keep the entrance centred on the stair, independently of the east return.
                f.part("westEnd").box(-w / 2, -east_inner, south_inner, south_inner + 0.52, z, top)
                face.windows(-east_inner, east_inner, south_inner, z, top, n, door=n // 2)
            else:
                face.windows(
                    south_inner, d / 2, -east_inner, z, top, n, door=n // 2, end_cuts=(0.52, 0.52)
                )
        b.face("W").windows(-d / 2, -south_inner, -w / 2, z, top, 5, end_cuts=(0.52, 0.52))
        b.face("N").windows(-east_inner, w / 2, -d / 2, z, top, bays)
    platform = p["platform"] / 2
    f.part("landing", "stone").box(-platform, platform, -12, south_inner, 0, base)
    flight(f, "stairs", 0, -17.77, -12, base, platform, 1.35, 20)
    for i in [-1, 1]:
        flight(
            f,
            "sideSteps" + str(i),
            i * (bays // 2 - min(side_doors)) * step_front,
            -12.55,
            -10.5,
            0.395,
            1.1,
            0.56,
            3,
        )
    b.cornice(w, d, h)
    # Hipped perimeter with a level central deck around the tower (unknown detail).
    r = f.part("roof", "tile", True)
    run = 4.15
    a, t = w / 2 + 0.25, d / 2 + 0.25
    r.add(
        [
            (x * (a - inset), y * (t - inset), h + inset * tan(radians(p["slope"])))
            for inset in (0, run)
            for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))
        ],
        [
            (0, 3, 2, 1),
            (4, 5, 6, 7),
            (0, 1, 5, 4),
            (1, 2, 6, 5),
            (2, 3, 7, 6),
            (3, 0, 4, 7),
        ],
    )
    clock(b, *p["tower"], p["height"])
    return b.finish()
