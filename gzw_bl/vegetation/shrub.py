from mathutils import Vector

from .lsystem import radial, shoots


def build(m, rng, h=1):
    tips = []
    for i in range(12):
        p = radial(i * 2.4, 0.45, h * rng.uniform(0.32, 0.64))
        m("bark").tube(Vector((0, 0, 0)), p, 0.045, 0.016, 5)
        tips.append((p, 2.4 * i))
    shoots(m, rng, tips, 2, 0.19, 0.2)
