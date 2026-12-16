import itertools

from ..craft import Model
from . import chassis


def build(site, key, name, speed, seconds, shot):
    m = Model(site, key, name)
    d = site.common["vehicles"]["rickshaw"]["diameter"]
    wood = m("teak")
    wood.box(-0.46, 0.46, -0.48, 0.22, 0.56, 0.67)
    wood.box(-0.45, 0.45, 0.24, 0.64, 0.23, 0.29)
    wood.box(-0.46, 0.46, -0.53, -0.45, 0.62, 1.17)
    wood.tube((-0.64, 0, d / 2), (0.64, 0, d / 2), 0.048)
    fabric = m("indigo")
    fabric.box(-0.421, 0.421, -0.46, 0.15, 0.66, 0.75)
    fabric.box(-0.49, 0.49, -0.58, -0.52, 0.92, 1.65)
    profile = [
        (-0.58, 1.62),
        (-0.55, 1.82),
        (-0.39, 1.94),
        (-0.11, 1.97),
        (0.31, 1.93),
        (0.46, 1.88),
        (0.46, 1.79),
    ]
    for (a, z), (b, h) in itertools.pairwise(profile):
        for j in range(16):
            x = -0.56 + j * 0.07

            def canvas(u, v, height):
                return (u, v, height + 0.069 * (1 - (u / 0.56) ** 2))

            fabric.quad(
                canvas(x, a, z),
                canvas(x + 0.07, a, z),
                canvas(x + 0.07, b, h),
                canvas(x, b, h),
            )
        for sign in (-1, 1):
            m("iron").tube((sign * 0.56, a, z), (sign * 0.56, b, h), 0.012)
    for s in (-1, 1):
        x = s * 0.432
        wood.tube((x, -0.3, 0.54), (x, 0.5, 0.253), 0.037)
        wood.tube((x, -0.45, 0.76), (x, -0.4, 1.88), 0.027)
        wood.tube((x, -0.38, 1.03), (x, 0.245, 0.96), 0.037)
        wood.tube((x, 0.21, 0.62), (x, 0.21, 0.97), 0.025)
        for y, z in profile[2:5]:
            m("iron").tube((x, -0.24, 1.0), (s * 0.5, y, z), 0.014)
        wood.tube((x, 0.1, 0.48), (s * 0.217, 1.68, 0.79), 0.033, 0.023)
        wood.tube((s * 0.217, 1.68, 0.79), (s * 0.21, 2.24, 0.79), 0.024)
    return chassis(m, [(0.575, 0, d)], speed, seconds, shot)
