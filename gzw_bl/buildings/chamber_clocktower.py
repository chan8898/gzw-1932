"""E13. Fixed B08 plot includes the documented rear garden."""

from math import cos, pi, sin

from .architecture import Building, prism, turn


def clock(b):
    p = b.p
    w, d = p["tower"]
    h = p["height"]
    f = b.face()
    f.part("shaft").box(-w / 2, w / 2, -d / 2, d / 2, p["eaves"], h - 1.55)
    for z, r, t in [
        (h - 3.85, 0.13, 0.18),
        (h - 1.8, 0.12, 0.11),
        (h - 1.69, 0.23, 0.15),
    ]:
        f.part("crown").box(-w / 2 - r, w / 2 + r, -d / 2 - r, d / 2 + r, z, z + t)
    for side in "SENW":
        face = b.face(side)
        v = -(d if side in "SN" else w) / 2
        z = h - 2.77
        for sign in (-1, 1):
            x = sign * 1.54
            face.part("pilasters").box(x - 0.125, x + 0.125, v - 0.12, v, h - 3.67, h - 1.8)
        for r, t, name, mat in (
            (1.01, 0.08, "ring", "granite"),
            (0.91, 0.11, "rim", "iron"),
            (0.84, 0.13, "dial", "lime"),
        ):
            prism(
                face.part(name, mat),
                [(r * cos(i * pi / 24), z + r * sin(i * pi / 24)) for i in range(48)],
                v - t,
                v,
            )
        ink = face.part("marks", "iron")
        for i in range(12):
            a = i * pi / 6
            prism(
                ink,
                [
                    (x * cos(a) - y * sin(a), z + x * sin(a) + y * cos(a))
                    for x, y in (
                        (0.62, -0.032),
                        (0.77, -0.032),
                        (0.77, 0.032),
                        (0.62, 0.032),
                    )
                ],
                v - 0.15,
                v - 0.13,
            )
        for a, l in ((pi * 7 / 6, 0.65), (pi * 13 / 18, 0.45)):
            prism(
                ink,
                [
                    (x * cos(a) - y * sin(a), z + x * sin(a) + y * cos(a))
                    for x, y in ((-0.07, -0.04), (l, 0), (-0.07, 0.04))
                ],
                v - 0.18,
                v - 0.15,
            )
    cap = f.part("tower", "tile", True)
    if p["tower_cap"] == "小穹顶":
        turn(
            cap,
            0,
            0,
            [
                (h - 1.54, 1.73),
                (h - 1.32, 1.71),
                (h - 0.90, 1.56),
                (h - 0.54, 1.2),
                (h - 0.23, 0.67),
                (h - 0.18, 0.12),
                (h, 0.055),
            ],
            32,
        )
    else:
        cap.roof(-w / 2, w / 2, -d / 2, d / 2, h - 1.54, h, 0.497)


def build(params, rng):
    b = Building(params)
    p = b.p
    back, front, a, c = p["bounds"]
    n = p["bays_front"]
    e = p["eaves"]
    if n % 2 == 0 or n < 3 or not 9 <= e <= 10 or not 13 <= p["height"] <= 14.5:
        raise ValueError("chamber dimensions")
    depth = 12.2
    b.x = front - depth / 2
    v = -depth / 2
    half = (c - a) / 2
    bay = 2 * half / n
    main = b.face()
    main.part("").box(v, -v, -half, half, e - 0.18, e)
    main.part("base", "granite").box(v, -v, -half, half, 0, 0.24)
    main.part("floor").box(v, -v, -half, half, p["floors"][0] - 0.34, p["floors"][0])
    facade = b.face("E")
    for level, (z, top) in enumerate(
        ((0.24, p["floors"][0] - 0.34), (p["floors"][0], sum(p["floors"])))
    ):
        facade.windows(-half, half, v + 2.24, z, top, n, door=n // 2 if level == 0 else -1)
        for j in range(n):
            x = -half + bay * (j + 0.5)
            facade.arch(
                "arcade",
                x,
                v + 0.20,
                z,
                bay - 0.68,
                top - z,
                0.37,
                ring=0.16,
                blocks=19,
            )
            if level:
                facade.balustrade(x - bay / 2 + 0.3, x + bay / 2 - 0.3, v + 0.35, z)
        for j in range(n + 1):
            x = max(-half + 0.27, min(half - 0.27, -half + bay * j))
            turn(
                facade.part("columns", "granite"),
                x,
                v + 0.22,
                [
                    (z, 0.255),
                    (z + 0.16, 0.255),
                    (z + 0.23, 0.196),
                    (z + 0.33, 0.19),
                    (top - 2.21, 0.149),
                    (top - 2.15, 0.212),
                    (top - 2.02, 0.24),
                ],
                16,
            )
            facade.part("piers").box(x - 0.155, x + 0.155, v + 0.23, v + 0.57, z, top)
        for side in ("N", "S"):
            lo, hi = (v + 2.76, -v - 0.52) if side == "N" else (v + 0.52, -v - 2.76)
            b.face(side).windows(lo, hi, -half, z, top, 3)
        b.face("W").windows(-half, half, v, z, top, n)
        facade.part("belt").box(-half, half, v - 0.11, v, top - 0.06, top + 0.06)
    # The side windows border a narrow stairway and the adjoining arcade.
    # Keep trim inside the reveals, outside the 2.35 m clear walking width.
    for side in ("S", "N"):
        trim = b.face(side).part("trim")
        trim.verts = [(x, max(y, -half - 0.012), z) for x, y, z in trim.verts]
    for z, offset in (
        (e - 0.43, 0.06),
        (e - 0.26, 0.15),
        (e - 0.1, 0.23),
        (4.53, 0.10),
    ):
        for lo, hi in ((v - offset, v), (-v, -v + offset)):
            main.part("moulding").box(lo, hi, -half, half, z, z + 0.10)
    main.part("gardenWall", "lime", True).box(back - b.x, v, -half, -half + 0.26, 0, 5.6)
    main.part("garden", "soil", True).box(back - b.x, v, -half + 0.26, half, 0, 0.035)
    for j in range(4):
        main.part("beds", "leaf", True).box(
            back - b.x + 0.5, v - 1.5, -7 + j * 4, -5 + j * 4, 0.035, 0.35
        )
    turn(
        main.part("well", "granite", True),
        back - b.x + 4,
        0,
        [(0.035, 0.64), (0.7, 0.64), (0.79, 0.74)],
        20,
    )
    turn(
        main.part("wellDark", "shadow", True),
        back - b.x + 4,
        0,
        [(0.79, 0.52), (0.8, 0.52)],
        20,
    )
    clock(b)
    return b.finish()
