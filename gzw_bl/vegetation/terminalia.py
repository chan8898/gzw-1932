from math import tau

from mathutils import Vector

from .lsystem import radial, shoots


def build(m, rng, h):
    wood = m("bark")
    wood.tube((0, 0, -0.08), (0, 0, h - 0.88), 0.225, 0.048, 11)
    tips = []
    for layer, ratio in enumerate([0.37, 0.50, 0.63, 0.76, 0.88]):
        radius = [2.05, 2.32, 2.12, 1.72, 1.13][layer]
        for i in range(7):
            a = (i + 0.51 * layer) * tau / 7 + rng.uniform(-0.2, 0.2)
            start = Vector((0, 0, h * ratio + rng.uniform(-0.17, 0.17)))
            fork = start + radial(a, radius * 0.44, 0.27)
            end = fork + radial(
                a + 0.19, radius * rng.uniform(0.44, 0.62), rng.uniform(-0.24, 0.12)
            )
            wood.tube(start, fork, 0.105, 0.068, 7)
            wood.tube(fork, end, 0.068, 0.033, 6)
            tips.extend([(fork, a - 0.45), (end, a)])
    shoots(
        m, rng, tips, 2, 0.62, 0.47, m.site.common["vegetation"]["terminalia"]["red_fraction_trial"]
    )
