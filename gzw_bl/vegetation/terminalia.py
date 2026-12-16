from math import sin, tau

from mathutils import Vector

from .lsystem import radial, shoots


def build(m, rng, h):
    wood = m("bark")
    wood.sweep(
        [
            (0, 0, -0.08),
            (0.012, 0, 0.17),
            (-0.035, 0.02, 0.85),
            (-0.052, 0.04, 1.9),
            (-0.043, 0.016, 2.55),
            (0, 0, 0.37 * h),
            (0, 0, 0.66 * h),
            (0, 0, h - 0.88),
        ],
        [0.226, 0.22, 0.207, 0.193, 0.181, 0.167, 0.119, 0.048],
        24,
    )
    tips = []
    for layer, ratio in enumerate([0.37, 0.50, 0.63, 0.76, 0.88]):
        radius = [2.05, 2.32, 2.12, 1.72, 1.13][layer]
        for i in range(7):
            a = (i + 0.51 * layer) * tau / 7 + rng.uniform(-0.2, 0.2)
            start = Vector((0, 0, h * ratio + rng.uniform(-0.17, 0.17)))
            drift = 0.27 * sin(a * 2.4 + layer * 1.93 + h)
            fork = start + radial(a, radius * (0.44 + drift * 0.35), 0.18 + drift)

            end = fork + radial(
                a + 0.19,
                radius * (rng.uniform(0.44, 0.62) + drift * 0.59),
                rng.uniform(-0.24, 0.12),
            )
            wood.sweep(
                [
                    start,
                    start.lerp(fork, 0.45) + radial(a + 1.5, 0.085, 0.05),
                    fork,
                    fork.lerp(end, 0.62) + radial(a - 0.95, 0.064, -0.06),
                    end,
                ],
                [0.105, 0.087, 0.068, 0.048, 0.033],
                10,
            )
            tips.extend([(fork, a - 0.45), (end, a)])
    shoots(
        m,
        rng,
        tips,
        2,
        0.62,
        0.47,
        m.site.common["vegetation"]["terminalia"]["red_fraction_trial"],
    )
