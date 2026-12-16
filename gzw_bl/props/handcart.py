from ..craft import Model
from . import chassis


def build(site, key, name, speed, seconds, shot):
    m = Model(site, key, name)
    w = m("teak")
    for i in range(6):
        x = -0.48 + i * 0.16
        w.box(x, x + 0.153, -0.8, 0.8, 0.52, 0.58)
    for s in (-1, 1):
        x = 0.409 * s
        w.tube((x, 0.72, 0.46), (x, -1.73, 0.87), 0.044)
        for y in (-0.72, 0.72):
            w.box(x - 0.034, x + 0.034, y - 0.036, y + 0.036, 0.53, 0.9)
    w.tube((-0.68, 0, 0.45), (0.68, 0, 0.45), 0.056)
    return chassis(m, [(0.585, 0, 0.9)], speed, seconds, shot)
