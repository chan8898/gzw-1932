from itertools import pairwise

from ..craft import Model
from .sampan import hull, stations


def build(site, key, name):
    p = site.params(key)
    if site.xy(key)[0] - site.xy("shore")[0] - p["length"] / 2 < 500:
        raise ValueError("H04")
    m = Model(site, key, name)
    hull(m("iron"), p["length"], 10.4, 7)
    timber, iron = m("teak"), m("iron")
    profile = list(stations(p["length"], 10.4, 7))
    for (a, r, z), (b, s, h) in pairwise(profile):
        # Taper deck with the shell. Bridge the two inboard lips.
        timber.quad(
            (-r * 0.87, a, z - 0.046),
            (r * 0.87, a, z - 0.046),
            (s * 0.87, b, h - 0.046),
            (-s * 0.87, b, h - 0.046),
        )
        # Inset fittings by their maximum radius. Keep shell and deck full length.
        a = max(a, -p["length"] / 2 + 0.052)
        b = min(b, p["length"] / 2 - 0.052)
        for side in (-1, 1):
            x = side * r * 0.95
            iron.tube((x, a, z), (x, a, z + 0.94), 0.029, n=8)
            for v in (0.33, 0.63, 0.94):
                iron.tube((x, a, z + v), (side * s * 0.95, b, h + v), 0.021, n=7)
            # Sheer strake and plate laps along the rolled side of the hull.
            timber.tube(
                (side * r * 1.001, a, z - 0.09), (side * s * 1.001, b, h - 0.09), 0.052
            )
            if int(64 * (a / 70 + 0.5)) % 3 == 0:
                iron.tube(
                    (side * r * 0.926, a, 0.02), (side * r * 0.974, a, z * 0.605), 0.022
                )
                iron.tube(
                    (side * r * 0.974, a, z * 0.605), (side * r, a, z - 0.05), 0.022
                )
            if 8 < a + 35 < 61 and int(a) % 2 == 0:
                # A bronze-toned rim backed by an unlit port, conforming to the shell.
                u = side * (r * 0.981)
                iron.tube((u, a, 1.98), (u + side * 0.064, a, 1.98), 0.185, n=24)
                timber.hoop(u + side * 0.068, a, 1.98, 0.18, 0.024, 20, True)
    timber.box(-4.36, 4.36, -12.95, 12.95, 3.14, 3.36)
    for i in range(3):
        w = 4.1 - i * 0.64
        y = 13 - 3 * i
        z = 3.34 + i * 2.09
        # Walkable exterior galleries, stanchions, continuous top and mid rails.
        w -= 0.54
        m("linen").box(-w, w, -y, y, z, z + 2.09)
        # Inset fittings by their maximum radius. Keep shell and deck full length.
        a = max(a, -p["length"] / 2 + 0.052)
        b = min(b, p["length"] / 2 - 0.052)
        for side in (-1, 1):
            x = side * (w + 0.78)
            for j in range(-y, y + 1):
                iron.tube(
                    (x, j, z - 0.03), (x, j, z + (1.98 if j % 2 == 0 else 0.95)), 0.028
                )
            for h in (0.28, 0.61, 0.95):
                iron.tube((x, -y, z + h), (x, y, z + h), 0.026)
            for j in range(-y + 1, y, 2):
                for u in (-0.39, 0.39):
                    timber.box(
                        side * w - 0.04,
                        side * w + 0.04,
                        j + u - 0.033,
                        j + u + 0.033,
                        z + 0.94,
                        z + 1.7,
                    )
                timber.box(
                    side * w - 0.056,
                    side * w + 0.056,
                    j - 0.43,
                    j + 0.43,
                    z + 0.91,
                    z + 0.97,
                )
        w += 0.54
        m("iron").box(-w - 0.35, w + 0.35, -y - 0.4, y + 0.4, z + 2, z + 2.19)
        for j in range(-y + 1, y, 2):
            m("iron").box(-w + 0.513, w - 0.513, j - 0.37, j + 0.37, z + 0.97, z + 1.66)
    m("khaki").tube((0, -3, 9.6), (0, -3.47, 15.1), 1.24, n=24)
    m("iron").tube((0, -3.47, 15.1), (0, -3.57, 16.1), 1.25, n=24)
    for y in [-20, 19]:
        m("teak").tube((0, y, 3.31), (0, y, 16.45), 0.23, 0.095)
        for dx in (-1, 1):
            m("iron").tube((0, y, 15.73), (dx * 3.93, y - 4, 3.34), 0.047)
            m("teak").tube((0, y, 4.52), (dx * 3.93, y + 6.1, 9.47), 0.096)
    # Stays, pulleys and ropes tie both derricks back to the mast.
    for y in (-20, 19):
        for dx in (-1, 1):
            iron.tube((0, y, 14.35), (dx * 3.93, y + 6.1, 9.47), 0.035)
            iron.tube((dx * 3.93, y + 6.1, 9.47), (dx * 2.09, y + 4, 3.91), 0.019)
        for j in range(20):
            timber.tube(
                (-0.25, y - 0.26, 4.45 + j * 0.4),
                (0.25, y - 0.26, 4.45 + j * 0.4),
                0.023,
            )
        for x in (-0.25, 0.25):
            iron.tube((x, y - 0.26, 4.23), (x, y - 0.26, 12.35), 0.025)
    for sign in (-1, 1):
        for j in (15, 19, 23):
            iron.tube((0, j, 3.62), (0, j, 5.1), 0.14)
            iron.tube((0, j, 5.1), (sign * 0.47, j, 5.1), 0.08)
        for y in (-20, 19):
            iron.tube((0, y, 16.15), (sign * 2.96, y, 12.96), 0.025)
            if sign > 0:
                iron.tube((sign * 2.96, y, 12.96), (-sign * 2.96, y, 12.96), 0.058)
            iron.tube((sign * 2.9, y, 12.96), (sign * 3.91, y, 3.9), 0.021)
            iron.tube((0, y, 15.24), (0, 34 if y > 0 else -33, 5.27), 0.028)
        iron.tube((0, -3.42, 14.75), (sign * 3.76, -7, 7.61), 0.034)
    for z in (10, 12.4, 14.96, 16.06):
        iron.hoop(0, -3 - (z - 9.6) * 0.087, z, 1.25, 0.042, 44)
    for j in range(36):
        m("iron").hoop(1.42, 32 + 0.079 * j, 3.68 - 0.17 * j, 0.126, 0.033, 10, True)
    return m.emit()
