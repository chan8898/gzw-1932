"""Opaque shallow water, no imported assets."""

from .terrain import plane
from .units import Parts


def build(site, tide=None):
    if site.region == "xiying":
        tide = site.params("sea")["tide"] if tide is None else tide
        x = site.xy("shore")[0]
        mud = Parts()
        start, end = site.params("shore")["mud_z"]
        for a, b, u, v in [(x, x + 68, start, end), (x + 68, x + 105, end, -0.8)]:
            mud.quad((a, -540, u), (b, -540, v), (b, 540, v), (a, 540, u))
        site.put("shore", "mudflat", mud, "mud", approx=True)
        sea = Parts()
        plane(sea, x, 2600, -1800, 1800, tide)
        site.put("sea", "sea", sea, "sea")["tide"] = tide
    if site.region == "xichi_road":
        pond = Parts()
        x, y = site.xy("pond")
        plane(pond, x - 15, x + 15, y - 10, y + 10, -0.18)
        site.put("pond", "pond", pond, "sea")
        bank = Parts()
        bank.box(x - 15.2, x + 15.2, y - 10.2, y + 10.2, -1, -0.4)
        for side in [-1, 1]:
            a = x + side * 15
            b = y + side * 10
            bank.box(a - 0.1, a + 0.1, y - 10, y + 10, -0.4, 0.04)
            bank.box(x - 15, x + 15, b - 0.1, b + 0.1, -0.4, 0.04)
        site.put("pond", "pond.bank", bank, "soil", approx=True)
