"""Red boundary and simplified, unsurveyed pitched roof behind it."""

from ..units import Parts
from .architecture import Building


def build(params, rng):
    site = params["site"]
    p = site.params("W_sqa")
    a, b = p["x_range"]
    y = site.xy("W_sqa")[1]
    wall = Parts()
    wall.box(a, b, y - 0.28, y, 0, p["top_z"] - 0.11)
    wall.box(a, b, y - 0.34, y + 0.015, p["top_z"] - 0.11, p["top_z"])
    site.put("W_sqa", "W_sqa", wall, "red_brick")
    # Shallow staggered joints on the alley side, flush with the surveyed clearance.
    headers = Parts()
    for i in range(81):
        u = a - 0.135 * (i % 2)
        z = i * 0.09
        while u + 0.275 <= b:
            headers.box(max(u, a), u + 0.269, y, y + rng.uniform(0.004, 0.012), z, z + 0.085)
            u += 0.275
    site.put("W_sqa", "W_sqa.headers", headers, "red_brick")
    fence = Parts()
    fence.box(-24, -5, -47.5, -47.2, 0, 6.92)
    site.put("P05", "P05.red", fence, "red_brick", approx=True)
    b = Building(params)
    h = b.p["height"]
    f = b.face()
    f.part("base", "granite").box(-6, 6, -4, 4, 0, 0.46)
    f.part("hall", "red_brick").box(-6, 5.45, -4, 4, 0.46, h - 2)
    b.face("E").windows(-4, 4, -6, 0.46, h - 2, 3, door=1, mat="red_brick")
    f.part("roof", "tile").roof(-6.6, 6.6, -4.7, 4.7, h - 2, h, 0.12)
    f.part("ridge", "tile").box(-5.1, 5.1, -0.10, 0.10, h - 0.08, h)
    return b.finish()
