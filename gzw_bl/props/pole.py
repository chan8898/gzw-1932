from mathutils import Vector

from ..craft import Model
from ..terrain import elevation


def build(site):
    p = site.params("pole_xy")
    for vertical in (True, False):
        rng = site.rng("pole_xy/" + str(vertical))
        t, end = (-215, 320) if vertical else (-538, -6)
        n = rng.randint(*p["wires"])
        old = None
        i = 0
        while t < end:
            x, y = (-7.02, t) if vertical else (t, 6.93 if t < -55 else 6.04)
            z = elevation(site, x)
            m = Model(site, "pole_xy", f"pole_xy.{int(vertical)}.{i}")
            top = z + p["height"]
            wood = m("teak")
            wood.tube((x, y, z - 0.05), (x, y, top), 0.137, 0.077, 9)
            axis = Vector((1, 0, 0) if vertical else (0, 1, 0))
            center = Vector((x, y, top - 0.32))
            wood.tube(center - axis * 0.85, center + axis * 0.85, 0.075, n=4)
            for j in range(n):
                q = center + axis * ((j - (n - 1) / 2) * 0.43)
                m("linen").tube(q, q + Vector((0, 0, 0.135)), 0.05)
                if old is not None:
                    a = old + (q - center)
                    last = a + Vector((0, 0, 0.135))
                    for k in range(1, 19):
                        f = k / 18
                        nxt = a.lerp(q, f) + Vector((0, 0, 0.135 - 3.25 * f * (1 - f)))
                        m("iron").tube(last, nxt, 0.012, n=4)
                        last = nxt
            m.emit(wires=n)
            old = center
            t += p["spacing"] + rng.uniform(-p["jitter"], p["jitter"])
            i += 1
