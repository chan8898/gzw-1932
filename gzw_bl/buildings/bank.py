"""E12. Five deep granite arches and the entrance portico, no later additions."""

from .architecture import Building, quoins, turn


def build(params, rng):
    b = Building(params)
    p = b.p
    w, d = p["size"]
    h = p["eaves"]
    f = b.face()
    f.part("").box(-8.25, 8.25, -6.20, 6.2, -0.03, h)
    f.part("plinth", "granite").box(-9, 9, -7, 7, -0.05, 0.32)
    step = w / p["arches"]
    for i in range(p["arches"]):
        c = -w / 2 + (i + 0.5) * step
        spring = f.arch(
            f"portal{i + 1}",
            c,
            -d / 2,
            0.32,
            step - 0.98,
            4.12,
            0.65,
            "granite",
            0.49,
            17,
        )
        l, r = c - step / 2 + 0.49, c + step / 2 - 0.49
        f.part("inset", "shadow").box(l, r, -6.4, -6.15, 0.32, 4.25)
        for x in [l + 0.06, c, r - 0.06]:
            f.part("timber", "wood").box(x - 0.055, x + 0.055, -6.48, -6.34, 0.32, 3.48)
        for z in [spring - 0.1, spring + 0.09]:
            f.part("timber", "wood").box(l, r, -6.485, -6.34, z, z + 0.09)
        for x in (l + 0.15, c + 0.08):
            f.part("doors", "wood").box(x, x + 0.985, -6.44, -6.39, 0.35, spring - 0.22)
            for z in (0.48, 1.32):
                f.part("doors", "wood").box(x + 0.07, x + 0.915, -6.47, -6.44, z, z + 0.7)
        if i != 2:
            f.part("well", "shadow", True).box(c - 0.69, c + 0.69, -7.27, -6.99, 0.085, 0.28)
    for side, a, y, n in [
        ("S", 9, -7, 5),
        ("N", 9, -7, 5),
        ("E", 7, -9, 4),
        ("W", 7, -9, 4),
    ]:
        face = b.face(side)
        z = 0.32
        for j in range(len(p["floors"])):
            top = sum(p["floors"][: j + 1])
            if j or side != "S":
                cuts = (0, 0)
                if side in ("E", "W"):
                    cuts = (0.65 if j == 0 else 0.76, 0.76)
                    if side == "W":
                        cuts = cuts[::-1]
                face.windows(-a, a, y, z, top, n, depth=0.58, width=1.72, end_cuts=cuts)
            z = top
        quoins(face, -a, a, y, 0, h)
    for z in (4.5, 8.5, 12.5, 13.3):
        f.part("bands").box(-9.17, 9.17, -7.17, 7.17, z - 0.14, z + 0.07)
    f.part("frieze").box(-9, 9, -7, 7, 12.5, h)
    for x in (-1.82, 1.82):
        turn(
            f.part("column" + str(x), "granite"),
            x,
            -7.87,
            [
                (0, 0.43),
                (0.52, 0.43),
                (0.54, 0.38),
                (0.63, 0.38),
                (0.76, 0.31),
                (4.01, 0.27),
                (4.10, 0.34),
                (4.18, 0.34),
                (4.23, 0.46),
                (4.4, 0.46),
            ],
            32,
        )
    f.part("canopy", "granite").box(-2.48, 2.48, -8.66, -6.98, 4.4, 4.62)
    f.part("hood", "tile").roof(-2.5, 2.5, -8.69, -6.97, 4.62, 5.31, 0.22)
    for j in range(3):
        f.part("steps", "stone").box(-1.42, 1.42, -8.6 + 0.4 * j, -7, 0.01, 0.11 * (j + 1))
    b.cornice(w, d, h)
    b.hip(w, d, h, p["height"])
    return b.finish()
