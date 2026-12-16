"""E12. Twin towers face east. Colours of the lancet glazing are illustrative."""

from ..terrain import elevation
from .architecture import Building, prism, turn


def lancet(face, c, y, base, w, h, *, door=False):
    r = w / 2
    spring = face.arch("pointed", c, y, base, w, h, 0.39, ring=0.235, blocks=24, point=True)
    # Two recessed lights per opening, joined by a central mullion.
    if door:
        face.part("door", "wood").box(c - r, c + r, y + 0.34, y + 0.43, base, spring)
    for i in range(4):
        a = c - r + i * w / 4
        mat = "wood" if door else ("glassAmber", "glassBlue")[i % 2]
        face.part(mat, mat).box(a, a + w / 4, y + 0.399, y + 0.43, base, base + h)
    for x in (c, c - r + 0.02, c + r - 0.02):
        face.part("mullions").box(x - 0.045, x + 0.045, y + 0.18, y + 0.39, base, spring + 0.04)
    for z in [base + 0.24 * (spring - base), base + 0.65 * (spring - base), spring]:
        face.part("bars", "shadow").box(c - r, c + r, y + 0.23, y + 0.27, z, z + 0.046)


def build(params, rng):
    b = Building(params)
    p = b.p
    f = b.face()
    east = b.face("E")
    h = p["eaves"]
    f.part("").box(-19, 14, -7.47, 7.47, -0.04, h)
    f.part("plinth", "granite").box(-19, 19, -8, 8, -0.06, 0.55)
    f.part("roof", "tile").roof(-19.16, 14.02, -8.17, 8.17, h, p["ridge"])
    f.part("string").box(-19.2, 14.1, -8.22, 8.22, 9.68, 10)
    for side in ["S", "N"]:
        face = b.face(side)
        for j in range(7):
            c = (-19 + (j + 0.5) * 33 / 7) * (1 if side == "S" else -1)
            lancet(face, c, -8, 2, 2.05, 6.95)
            for sign in [-1, 1]:
                a, u = sorted([c + sign * 1.26, c + sign * 33 / 14])
                face.part("bays").box(a, u, -8, -7.45, 0.55, h)
            face.part("apron").box(c - 1.26, c + 1.26, -8, -7.45, 0.55, 2)
            face.part("apron").box(c - 1.26, c + 1.26, -8, -7.45, 8.95, h)
        for j in range(8):
            x = (-19 + j * 33 / 7) * (1 if side == "S" else -1)
            for z, t, v, r in [
                (0, 2.5, -9, 0.48),
                (2.5, 6.7, -8.72, 0.38),
                (6.7, 9.7, -8.42, 0.32),
            ]:
                face.part("buttress").box(x - r, x + r, v, -7.88, z, t)
                face.part("buttressCap", "stone").box(
                    x - r - 0.06, x + r + 0.06, v - 0.08, -7.86, t - 0.15, t
                )
    # Recessed entrance and gable between the two tower bases.
    east.part("porch").box(-3, 3, -18, -13.95, 0.04, 10)
    prism(east.part("gable"), [(-3.1, 10), (3.1, 10), (0, 15.92)], -18.51, -13.9)
    lancet(east, 0, -18.5, 0.08, 3.35, 6.18, door=True)
    for x in (-3, 1.91):
        east.part("jambs").box(x, x + 1.09, -18.5, -17.99, 0, 10)
    east.part("tympanum").box(-1.91, 1.91, -18.5, -17.99, 6.26, 10)
    for x in (-0.84, 0.84):
        lancet(east, x, -18.94, 7.04, 0.94, 3.11)
    for i in range(4):
        east.part("entrySteps", "stone").box(-2.1, 2.1, -19.4 + i * 0.21, -18, 0, 0.02 * (i + 1))
    tw, td = p["tower_size"]
    for sign in (-1, 1):
        c = sign * 5.5
        dz = elevation(b.site, b.x + 16.5) - b.z
        body = east.part(f"tower{sign}")
        body.box(
            c - tw / 2 + (0.5 if sign < 0 else 0),
            c + tw / 2 - (0.5 if sign > 0 else 0),
            -18.5,
            -19 + td,
            -0.02,
            18,
        )
        for side, u, y in [
            ("E", c, -19),
            ("N" if sign == 1 else "S", -16.5 * sign, -8.01),
        ]:
            face = b.face(side)
            for bot, top, n in [(1, 8.9, 1), (9.45, 13, 1), (13.65, 17.6, 2)]:
                for i in range(n):
                    mid = u + (i - (n - 1) / 2) * 1.35
                    lancet(face, mid, y, bot, 1.52 if n == 1 else 0.78, top - bot)
            for dx in (-2.48, 1.98):
                face.part("pier").box(u + dx, u + dx + 0.50, y - 0.21, y + 0.41, 0, 18.15)
            for a, v in [(-2.5, -1.29), (1.29, 2.5)]:
                face.part("cheeks").box(u + a, u + v, y, y + 0.52, 0.55, 18)
            for bot, top in [(0.55, 1), (8.91, 9.45), (13.01, 13.65), (17.61, 18)]:
                face.part("belt").box(u - 2.5, u + 2.5, y, y + 0.52, bot, top)
        for z in (1, 9.3, 13.48, 17.84):
            east.part("cornices").box(c - 2.67, c + 2.67, -19.26, -13.85, z - 0.23, z)
        for x in (c - 2.18, c + 2.18):
            for y in (-18.68, -14.32):
                turn(
                    east.part("pinnacle", "lime", True),
                    x,
                    y,
                    [(17.9, 0.32), (18.74, 0.32), (20.15, 0.025)],
                    4,
                )
        peak = p["spire_top"] + dz
        turn(
            east.part(f"spire{sign}", "tile"),
            c,
            -16.5,
            [(18, 2.58), (18.38, 2.46), (peak - 0.28, 0.13), (peak, 0.017)],
            8,
        )
    return b.finish()
