from ..craft import Model
from .sampan import hull


def build(site, key, name, sails=2):
    if sails not in (1, 2):
        raise ValueError(sails)
    m = Model(site, key, name)
    w = m("teak")
    hull(w, site.params(key)["length"], 4.65, 2.5)
    w.box(-1.5, 1.5, -6.11, -3.35, 0.38, 2.09)
    for y, h in [(0.7, 10.2), (-3.8, 7.84)][:sails]:
        w.tube((0, y, 0.07), (0, y, h), 0.14, 0.065)
        previous = None
        for i in range(8):
            t = i / 7
            z = 2.32 + (h - 2.46) * t
            span = h * (0.41 - 0.23 * t * t)
            edge = [
                (0.2, y - 0.81 * span, z - 0.55 * t),
                (-0.41, y, z),
                (0.24, y + 0.36 * span, z - 0.7 * t * t),
            ]
            for j in range(2):
                w.tube(edge[j], edge[j + 1], 0.046)
                if previous:
                    m("sail").quad(previous[j], previous[j + 1], edge[j + 1], edge[j])
            previous = edge
    return m.emit()
