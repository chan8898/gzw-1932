"""E10. East arcade and secondary infilled arches. The second storey is optional."""

from math import cos, pi, sin

from ..units import Parts
from .architecture import Building, prism


def build(params, rng):
    b = Building(params)
    length, width = b.p["size"]
    floors = b.p["floors"]
    if type(floors) is not int or floors not in (1, 2):
        raise ValueError("One or two floors")
    h = b.p["eaves"] + (floors - 1) * 4.6
    f = b.face()
    f.part("").box(-5.43, 2.65, -20.43, 20.43, 0.1, h)
    f.part("podium", "granite").box(-6, 6, -21, 21, -0.055, 0.88)
    for j in range(floors):
        z = 0.88 + 4.6 * j
        top = z + 4.6
        f.part("belts").box(-6.08, 6.08, -21.08, 21.08, z - 0.16, z)
        for side, y, a, n in [
            ("E", -6, -21, 12),
            ("W", -6, -21, 12),
            ("N", -21, -3.3, 3),
            ("S", -21, -6, 3),
        ]:
            face = b.face(side)
            step = (42 if n == 12 else 9.3) / n
            for i in range(n):
                face.arch(
                    "arches",
                    a + (i + 0.5) * step,
                    y,
                    z,
                    step - 0.60,
                    4.42,
                    0.27,
                    ring=0.30,
                )
            face.windows(
                a,
                a + n * step,
                y + (2.7 if side == "E" else 0.29),
                z,
                top,
                n,
                door=5 if side == "E" else -1,
            )
    b.cornice(width, length, h)
    b.hip(width, length, h, h + 1.5, False)
    for side in ["E", "W"]:
        barrel = Parts()
        prism(
            barrel,
            [(0.079 * cos(t * pi / 12), 0.079 * sin(t * pi / 12)) for t in range(13)],
            0,
            6.23,
        )
        barrel.verts = [(x, y, z + y * 1.5 / 6.23) for x, y, z in barrel.verts]
        b.face(side).repeat("barrel", barrel, "tile", (-14.9, -6.23, h), 150, (0.20, 0, 0))
    return b.finish()
