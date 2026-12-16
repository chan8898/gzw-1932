from math import sin, tau

from mathutils import Vector

from .lsystem import card, radial


def build(m, rng, h):
    p = Vector((0, 0, h - 1.4))
    m("bark").tube((0, 0, -0.04), p, 0.19, 0.117, 12)
    for i in range(1, int(p.z * 6)):
        m("bark").tube((0, 0, i / 6), (0, 0, i / 6 + 0.036), 0.202 - i * 0.00165, n=10)
    for i in range(19):
        a = i * 2.4
        last = p
        tilt = rng.uniform(0.7, 2.2)
        for k in range(1, 22):
            t = k / 21
            q = p + radial(a, t * 2.85, t * tilt - 2.4 * t * t)
            m("bark").tube(last, q, 0.043 - 0.035 * t, n=5)
            for s in (-1, 1):
                span = 0.69 * (0.27 + 0.73 * sin(t * tau / 2))
                card(m("frond"), q, radial(a + 1.16 * s, span, -0.32 * t), 0.14, s * 0.37)
            last = q
