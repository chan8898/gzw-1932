from math import sin, tau

from mathutils import Vector

from .lsystem import radial, shoots


def build(m, rng, h=13, crown=14, wall=None):
    wood = m("bark")
    wood.tube((0, 0, -0.1), (0, 0, 5.3), 0.78, 0.49, 15)
    tips = []
    for i in range(18):
        a = i * tau / 18
        wood.tube(radial(a, 1.12, -0.04), radial(a + 0.6, 0.35, 4), 0.2, 0.29)
        start = Vector((0, 0, 3.1 + i % 6 * 0.35))
        fork = radial(a + 0.35, 2.32, 6 + rng.random() * 2)
        end = radial(a, (crown / 2 - 1.77) * rng.uniform(0.72, 1), h - rng.uniform(2.0, 5.6))
        wood.tube(start, fork, 0.38, 0.2)
        wood.tube(fork, end, 0.21, 0.08)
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
