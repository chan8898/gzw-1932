from ..craft import Model
from .sampan import hull


def build(site, key, name):
    p = site.params(key)
    if site.xy(key)[0] - site.xy("shore")[0] - p["length"] / 2 < 500:
        raise ValueError("H04")
    m = Model(site, key, name)
    hull(m("iron"), p["length"], 10.4, 7)
    m("teak").box(-4.43, 4.43, -26, 25, 3.05, 3.36)
    for i in range(3):
        w = 4.1 - i * 0.64
        y = 13 - 3 * i
        z = 3.34 + i * 2.09
        m("linen").box(-w, w, -y, y, z, z + 2.09)
        m("iron").box(-w - 0.35, w + 0.35, -y - 0.4, y + 0.4, z + 2, z + 2.19)
        for j in range(-y + 1, y, 2):
            m("iron").box(-w - 0.02, w + 0.02, j - 0.37, j + 0.37, z + 0.97, z + 1.66)
    m("khaki").tube((0, -3, 9.6), (0, -3.47, 15.1), 1.24, n=24)
    m("iron").tube((0, -3.47, 15.1), (0, -3.57, 16.1), 1.25, n=24)
    for y in [-20, 19]:
        m("teak").tube((0, y, 3.31), (0, y, 16.45), 0.23, 0.095)
        for dx in (-1, 1):
            m("iron").tube((0, y, 15.73), (dx * 3.93, y - 4, 3.34), 0.047)
            m("teak").tube((0, y, 4.52), (dx * 3.93, y + 6.1, 9.47), 0.096)
    for j in range(36):
        m("iron").hoop(1.42, 32 + 0.079 * j, 3.68 - 0.17 * j, 0.126, 0.033, 10, True)
    return m.emit()
