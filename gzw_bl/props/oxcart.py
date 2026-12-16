from math import sin, tau

from ..craft import Model, linear
from . import chassis


def build(site, key, name, speed, seconds, shot):
    m = Model(site, key, name)
    d = site.common["vehicles"]["oxcart_highwheel"]["diameter"]
    wood = m("teak")
    wood.tube((-1, 0, 0.8), (1, 0, 0.8), 0.08)
    for i in range(7):
        x = -0.7 + i * 0.2
        wood.box(x, x + 0.19, -1.22, 1.21, 0.875, 0.98)
    for s in (-1, 1):
        for i in range(5):
            y = -1.1 + i * 0.56
            wood.tube((s * 0.64, y, 0.92), (s * 0.72, y, 1.57), 0.036)
        wood.tube((s * 0.71, -1.12, 1.46), (s * 0.71, 1.15, 1.46), 0.045)
        wood.tube((s * 0.55, 0.38, 0.86), (s * 0.5, 3.33, 1.36), 0.045)
    wood.tube((-0.63, 3.31, 1.36), (0.63, 3.31, 1.36), 0.056)
    ox = m("bark")
    ox.oval(0, 2.75, 1.02, 0.39, 0.92, 0.49)
    ox.oval(0, 3.44, 1.16, 0.261, 0.48, 0.31)
    ox.oval(0, 3.83, 1.076, 0.245, 0.334, 0.324)
    ox.oval(0, 4.07, 0.92, 0.19, 0.166, 0.164)
    ox.tube((0, 1.97, 1.16), (0.063, 1.694, 0.39), 0.038, 0.012)
    for s in (-1, 1):
        m("cane").tube((s * 0.17, 3.75, 1.25), (s * 0.453, 3.59, 1.48), 0.064, 0.009)
    cart = chassis(m, [(0.872, 0, d)], speed, seconds, shot, True)
    for j in range(4):
        leg = Model(site, key, name + ".leg" + str(j))
        leg("bark").tube((0, 0, 0), (0, 0, -0.46), 0.111, 0.068)
        leg("bark").tube((0, 0, -0.46), (0, 0.03, -0.83), 0.062, 0.04)
        leg("iron").oval(0, 0.048, -0.851, 0.069, 0.084, 0.061)
        for o in leg.emit(shot=shot):
            o.parent = cart
            o.location = ((1 if j % 2 else -1) * 0.21, 2.19 + j // 2 * 1.1, 0.91)
            for i in range(17):
                o.rotation_euler.x = 0.32 * sin(tau * i / 16 + tau * j / 4)
                o.keyframe_insert("rotation_euler", index=0, frame=i * 24 / 16)
            linear(o, True)
    return cart
