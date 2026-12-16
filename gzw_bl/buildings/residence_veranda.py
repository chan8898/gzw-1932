"""E09. Wide two-storey veranda returning around the north-east corner."""

from .architecture import Building, quoins


def build(params, rng):
    b = Building(params)
    w, d = b.p["size"]
    v = b.p["veranda"]
    h = b.p["eaves"]
    f = b.face()
    f.part("").box(-w / 2 + 0.54, w / 2 - v - 0.54, -d / 2 + 0.54, d / 2 - v - 0.54, 0, h)
    f.part("plinth", "granite").box(-11, 11, -8, 8, -0.07, 0.18)
    for j, (z, top) in enumerate(((0.18, 4.6), (4.6, 9))):
        f.part("floor").box(-11.12, 11.12, -8.12, 8.12, top - 0.23, top)
        f.part("band").box(-11.17, 11.17, -8.17, 8.17, top - 0.21, top - 0.12)
        for side, a, end, y, n in [("N", -11, 11, -8, 6), ("E", -8, 8, -11, 4)]:
            face = b.face(side)
            step = (end - a - 0.56) / n
            for i in range(n + 1):
                x = a + 0.28 + i * step
                if side != "E" or i < n:
                    for r, z0, z1 in [
                        (0.21, z, top - 0.22),
                        (0.28, z, z + 0.48),
                        (0.285, top - 0.52, top - 0.23),
                        (0.255, top - 0.62, top - 0.52),
                    ]:
                        face.part("columns").box(x - r, x + r, y + 0.28 - r, y + 0.28 + r, z0, z1)
                if j and i < n:
                    face.balustrade(x + 0.21, x + step - 0.21, y + 0.28, z)
            left = a + v if side == "N" else a
            right = end - v if side == "E" else end
            face.windows(
                left,
                right,
                y + v,
                z,
                top,
                n - 1,
                door=(n - 1) // 2,
                end_cuts=(0.52, 0.52) if side == "E" else (0, 0),
            )
            quoins(face, left, right, y + v, z, top, "lime")
        f.windows(-11, 11 - v, -8, z, top, 5)
        b.face("W").windows(-8 + v, 8, -11, z, top, 4, end_cuts=(0.52, 0.52))
        quoins(f, -11, 11 - v, -8, z, top)
        quoins(b.face("W"), -8 + v, 8, -11, z, top)
    b.cornice(w, d, h)
    b.hip(w, d, h, b.p["height"])
    return b.finish()
