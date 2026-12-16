"""Build one isolated layout from the best 2D fit. No historical input writes."""

import itertools

import bpy
from mathutils import Matrix

from gzw.chikan import MOUTHS
from gzw.chikan_d import BASE, HALF, STRIP, cameras, shortlist
from gzw.model import load_project

from .buildings import shophouse_old
from .chikan_trial import samples
from .scene import build, digest, pose
from .terrain import plane
from .units import Parts, Site


def mark(o):
    o["trial"] = "D"
    o["form"] = o["location_grade"] = "U"
    return o


def paving(site, p, cross):
    for i, y in enumerate(MOUTHS):
        a, b = y - HALF[i], y + HALF[i]
        part = Parts()
        if i in p["direct"]:
            ends = [a] + [j / 2 for j in range(-240, 161) if a < j / 2 < b] + [b]

            def point(t):
                k = (t + 120) * 2
                n = int(k)
                return (
                    cross[n][1] + (k - n) * (cross[n + 1][1] - cross[n][1]),
                    t,
                    5.006,
                )

            for l, r in itertools.pairwise(ends):
                part.quad(point(l), (-24.5, l, 5.006), (-24.5, r, 5.006), point(r))
        else:
            plane(part, STRIP[0], -24.5, a, b, 5.006)
        mark(site.put("land_ck", f"D.link{i}", part, "stone", approx=True))
    for i, j in p["links"]:
        a, b = sorted((i, j))
        part = Parts()
        plane(part, *STRIP, MOUTHS[a] + HALF[a], MOUTHS[b] - HALF[b], 5.006)
        mark(site.put("land_ck", f"D.branch{i}", part, "stone", approx=True))
    wall = Parts()
    for y, width in p["walls"]:
        for i in range(3):
            a, b = y + width * i / 3, y + width * (i + 1) / 3
            m = (a + b) / 2
            for l, r, z, t in [
                (a, b, 5, 6.37),
                (a, b, 6.56, 7.10),
                (a, m - 0.085, 6.37, 6.56),
                (m + 0.085, b, 6.37, 6.56),
            ]:
                wall.box(-24.79, -24.51, l, r, z, t)
    mark(site.put("SH", "lookout", wall, "red_brick", approx=True))


def grow(o):
    """Guide low aerial roots between return walls, release crowns above eaves."""
    from math import tanh

    k = int(o["tree"][-1])
    # U growth corridors in metres relative to the trunk, fixed XY anchors.
    a, b, c, d, top = [
        (-1.23, 0.95, -0.95, 1.0, 7.65),
        (-4, 4, -1.12, 1.045, 9.5),
        (-2.18, 2.3, -3, 1.27, 7.65),
    ][k]
    mark(o).scale.z *= [1.39, 1.38, 1.24][k]
    if o.data.users > 1:
        o.data = o.data.copy()

    def bend(u, lo, hi):
        limit = hi if u >= 0 else -lo
        return limit * tanh(u / limit)

    for v in o.data.vertices:
        z = v.co.z * o.scale.z
        weight = max(0, min(1, (top + 2 - z) / 2))
        for j, (lo, hi) in enumerate(((a, b), (c, d))):
            u = v.co[j] * o.scale[j]
            v.co[j] = (u + weight * (bend(u, lo, hi) - u)) / o.scale[j]
    o.data.update()


def candidate():
    project = load_project()
    p = shortlist()[0]
    shift = p["shift"]
    seq = cameras(project.film, shift)
    s = build("chikan", 1932)
    site = Site(project, "chikan")
    s["trial"] = "D"
    s["shift_m"] = shift
    s["data_hash"] = digest([s["data_hash"], BASE, p, seq])
    for o in list(s.objects):
        if o.name.startswith("SH.") or o.name == "lookout":
            bpy.data.objects.remove(o, do_unlink=True)
        elif o.name.startswith("R05"):
            mark(o).location.x -= shift
        elif o.get("tree"):
            grow(o)
        elif o.type == "ARMATURE" and o.get("shot") == "S05":
            for fc in o.animation_data.action.fcurves:
                if fc.data_path == "location" and fc.array_index in (0, 1):
                    for k in fc.keyframe_points:
                        k.co.y -= (shift, 1.0)[fc.array_index]
                    fc.update()
            mark(o)["route"][0] -= shift
            o["route"][1] -= 1.0
            for part in o.children_recursive:
                mark(part)
    upper = mark(s.objects["upper"])
    for v in upper.data.vertices:
        if v.co.x in (-34, -25):
            v.co.x -= shift
    upper.data.update()
    bpy.context.view_layer.update()
    paving(site, p, samples(s))
    old = {row[0]: row for row in shophouse_old.lots(site)}
    for key, x, y, w in p["lots"]:
        _, side, _, _, _, e, top = old[key]
        ear = key in {
            "SH.-1.03",
            "SH.-1.19",
            "SH.-1.25",
            "SH.-1.39",
            "SH.1.12",
            "SH.1.24",
            "SH.1.34",
            "SH.1.39",
        }
        shophouse_old.house(
            site,
            key,
            -w / 2,
            w / 2,
            0,
            e,
            top,
            ear,
            site.rng(key + "/brick").random() < 0.16,
        )
        for suffix in ("", ".timber", ".roof", ".vents", ".ribs", ".gable"):
            obj = s.objects.get(key + suffix)
            if obj:
                mark(obj)["lot"] = key
                if side == 1:
                    obj.data.transform(Matrix.Diagonal((-1, -1, 1, 1)))
                obj.location = (x, y + w / 2, 0)
                if suffix == ".ribs":
                    m = obj.modifiers[0]
                    m.count = round(w / 0.2)
                    m.constant_offset_displace.y = -side * (w - 0.12) / (m.count - 1)
    pose(s, seq["S07"], 623)
    return s
