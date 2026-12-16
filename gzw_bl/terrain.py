"""Actual gaps below drains and at the pond. The two terraces share a vertical face."""

import itertools

from .units import Parts


def elevation(site, x):
    if site.region == "xiying":
        (west, high), (east, low) = site.params("land_xy")["west_profile"]
        return low + (high - low) * max(0, min(1, (east - x) / (east - west)))
    if site.region == "chikan":
        p = site.params("land_ck")
        return p["high_z"] if x <= p["edge_x"] else p["low_z"]
    return 0.0


def plane(parts, x0, x1, y0, y1, z):
    parts.quad((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z))


def build(site, trenches):
    if site.region == "xiying":
        xs = {-850, -600, 0, site.xy("shore")[0]}
        ys = {-640, 640}
        for x0, x1, y0, y1 in trenches:
            xs.update([x0, x1])
            ys.update([y0, y1])
        land = Parts()
        xs, ys = sorted(xs), sorted(ys)
        for a, b in itertools.pairwise(xs):
            for c, d in itertools.pairwise(ys):
                if any(x0 <= a < b <= x1 and y0 <= c < d <= y1 for x0, x1, y0, y1 in trenches):
                    continue
                land.quad(
                    *[(x, y, elevation(site, x)) for x, y in [(a, c), (b, c), (b, d), (a, d)]]
                )
        site.put("land_xy", "land_xy", land, "soil")
        path = Parts()
        plane(path, 6.4, 14, -220, 320, 3.012)
        site.put("land_xy", "walk", path, "road", approx=True)
        shore = Parts()
        shore.box(15.45, 16, -540, 540, 0, site.params("shore")["top_z"])
        site.put("shore", "shore", shore, "granite")
    elif site.region == "chikan":
        p = site.params("land_ck")
        edge = p["edge_x"]
        upper = Parts()
        # R05 and the adjacent shoulders fill the cut between -34 and -25.
        for a, b in [(-450, -34), (-25, edge)]:
            plane(upper, a, b, -450, 450, p["high_z"])
        for c, d in [(-450, -120), (80, 450)]:
            plane(upper, -34, -25, c, d, p["high_z"])
        site.put("land_ck", "upper", upper, "soil")
        low = Parts()
        for a, b in [(edge, -5), (-4.6, 485)]:
            plane(low, a, b, -450, 450, p["low_z"])
        for c, d in [(-450, -250), (250, 450)]:
            plane(low, -5, -4.6, c, d, p["low_z"])
        from gzw.chikan import MOUTHS

        for c, d in [(y - 1.2, y + 1.2) for y in MOUTHS if y not in (0, -46)] + [
            (-47.55, -44.8),
            (-1.55, 19.2),
        ]:
            plane(low, -5, -4.6, c, d, p["low_z"])
        site.put("land_ck", "lower", low, "soil")
        wall = Parts()
        wall.box(edge - 0.16, edge, -450, 450, 0, 5)
        site.put("land_ck", "terrace.wall", wall, "blue_brick")
    else:
        x, y = site.xy("pond")
        land = Parts()
        for rect in [
            (-450, x - 15, -460, 460),
            (x + 15, 450, -460, 460),
            (x - 15, x + 15, -460, y - 10),
            (x - 15, x + 15, y + 10, 460),
        ]:
            plane(land, *rect, 0)
        site.put("fields", "fields", land, "soil")
        fields = Parts()
        for a, b in [(-105, -14), (18, 105)]:
            for i in range(-144, 145):
                y = i * 1.5
                if -116 < y < -84 or 85 < y < 134:
                    continue
                fields.roof(a, b, y, y + 1.25, -0.015, 0.22)
        site.put("fields", "fields.ridges", fields, "furrow")
        # Low rolling fallow margins, never a mountainous horizon.
        slopes = Parts()
        for sign in [-1, 1]:
            for j in range(4):
                x = sign * (130 + 18 * (j % 2))
                y = -280 + j * 145
                slopes.roof(x - 35, x + 35, y, y + 118, -0.12, 1.3 + 0.45 * j, 0.3, across=True)
        site.put("fields", "fields.slopes", slopes, "soil")
