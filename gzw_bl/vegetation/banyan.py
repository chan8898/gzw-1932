from math import sin, tau

from mathutils import Vector

from .lsystem import radial, shoots


def build(m, rng, h=13, crown=14, wall=None):
    wood = m("bark")
    wood.sweep(
        [
            (0, 0, -0.1),
            (0.06, 0, 0.41),
            (0.18, 0.09, 1.22),
            (0.08, 0.12, 2.6),
            (-0.12, 0.02, 3.7),
            (0, -0.09, 4.4),
            (0, 0, 5.3),
        ],
        [0.92, 0.83, 0.69, 0.65, 0.68, 0.62, 0.49],
        32,
    )
    tips = []
    for i in range(18):
        a = (i + 0.31 * sin(i * 3.7)) * tau / 18
        wood.sweep(
            [
                radial(a + 0.14 * sin(k + i), r * (0.91 + 0.081 * sin(3 * i + k)), z)
                for k, (r, z) in enumerate(
                    [
                        (1.12, -0.04),
                        (0.86, 0.48),
                        (0.66, 1.39),
                        (0.56, 2.14),
                        (0.53, 3.36),
                        (0.35, 4),
                    ]
                )
            ],
            [0.19, 0.175, 0.114, 0.16, 0.19, 0.25],
            12,
        )
        start = Vector((0, 0, 3.1 + i % 6 * 0.35))
        fork = radial(a + 0.35, 2.32, 6 + rng.random() * 2)
        end = radial(
            a, (crown / 2 - 1.77) * rng.uniform(0.72, 1), h - rng.uniform(2.0, 5.6)
        )
        wood.sweep(
            [
                start,
                start.lerp(fork, 0.43) + radial(a - 0.8, 0.31, 0.43),
                fork,
                fork.lerp(end, 0.52) + radial(a + 0.3, 0.2, -0.15),
                end,
            ],
            [0.38, 0.29, 0.21, 0.152, 0.08],
        )
        for j in range(5):
            p = fork.lerp(end, j / 4)
            tip = p + radial(a + 0.9 * (-1) ** j, 0.51, rng.random() * 1.15)
            wood.tube(p, tip, 0.115, 0.044, 6)
            tips.append((tip, a))
        for j in range(7):
            p = fork.lerp(end, rng.random())
            drop = rng.uniform(1, 4.3)
            # Sample a bent root curve. In the wall form the last span hugs its plane.
            last = p
            for k in range(1, 10):
                t = k / 9
                q = p + Vector((0.11 * sin(t * 6 + i), 0.05 * sin(t * 7), -drop * t))
                if wall is not None:
                    q.y = p.y + (wall + 0.025 - p.y) * min(1, t * 1.7)
                    q.z = p.z * (1 - t)
                wood.tube(last, q, 0.032 - 0.019 * t, n=5)
                last = q
    shoots(m, rng, tips, 3, 0.83, 0.51)
