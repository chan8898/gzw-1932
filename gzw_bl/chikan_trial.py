"""Only called by the opt-in T4A lab. Build in memory from an untouched C scene."""

import itertools
from copy import deepcopy
from math import pi

import bpy
from mathutils import Matrix

from gzw.chikan_trial import BASE, CENTRES, RUNS, plan
from gzw.model import load_project

from .buildings import shophouse_old
from .scene import build, digest, pose
from .terrain import plane
from .units import Parts, Site


def shots(project):
    return {q["id"]: deepcopy(q) for q in project.film["shots"] if q["region"] == "chikan"}


def alignment(shot):
    """Review copy only, 2.97 m from the specified endpoint. No change to pitch."""
    q = deepcopy(shot)
    for k in q["camera"]["keys"][1:]:
        k["loc"] = [-29.6, 0.1, 1.6]
    return q


def samples(s):
    road = s.objects["R05"]
    vertices = [road.matrix_world @ v.co for v in road.data.vertices]
    return [(a.x, b.x) for a, b in zip(vertices[::2], vertices[1::2])]


def uncertain(o):
    o["form"] = "U"
    o["location_grade"] = "U"
    o["trial"] = "A"
    return o


def candidate(shift=11.0):
    if load_project().layout:
        raise ValueError("A is archived. Reproduce it in a separate worktree at 66fe666.")
    s = build("chikan", 1932)
    project = load_project()
    site = Site(project, "chikan")
    cross = samples(s)
    lots = plan(cross, shift)
    if min(row.clearance for row in lots if row.side == 1) < 0.10:
        raise ValueError("insufficient clearance, diagnostic only")
    s["trial"] = "A"
    s["shift_m"] = shift
    s["data_hash"] = digest([s["data_hash"], BASE, "A", shift, [vars(r) for r in lots]])
    s["trial_base"] = BASE
    # Replace all shop assemblies, preserving IDs and original eave heights.
    for o in list(s.objects):
        if o.name.startswith("SH.") or o.name == "lookout":
            bpy.data.objects.remove(o, do_unlink=True)
        elif o.name == "R05" or o.name.startswith("R05."):
            uncertain(o).location.x -= shift
        elif o.type == "ARMATURE" and o.get("shot") == "S05":
            for fc in o.animation_data.action.fcurves:
                if fc.data_path == "location" and fc.array_index == 0:
                    for k in fc.keyframe_points:
                        k.co.y -= shift
                    fc.update()
            o["route"][0] -= shift
            uncertain(o)
            for part in o.children_recursive:
                uncertain(part)
    land = s.objects["upper"]
    uncertain(land)
    for v in land.data.vertices:
        if v.co.x in (-34, -25):
            v.co.x -= shift
    land.data.update()
    old = {r[0]: r for r in shophouse_old.lots(site)}
    for row in lots:
        *_, e, top = old[row.name]
        shophouse_old.house(
            site,
            row.name,
            -2.24,
            2.24,
            0,
            e,
            top,
            row.name
            in {
                "SH.-1.03",
                "SH.-1.19",
                "SH.-1.25",
                "SH.-1.39",
                "SH.1.12",
                "SH.1.24",
                "SH.1.34",
                "SH.1.39",
            },
            site.rng(row.name + "/brick").random() < 0.16,
        )
        mat = Matrix.Translation((row.front, row.y + 2.24, 0)) @ Matrix.Rotation(
            pi if row.side == 1 else 0.0, 4, "Z"
        )
        for suffix in ("", ".timber", ".roof", ".gable", ".ribs", ".vents"):
            o = s.objects.get(row.name + suffix)
            if o:
                uncertain(o).matrix_world = mat
                o["lot"] = row.name
                o["court"] = row.court
    for j, (a, b, edge) in enumerate([(-133.55, -120, cross[0]), (80, 93.55, cross[-1])]):
        court = Parts()
        plane(court, edge[0] - shift, edge[1] - shift, a, b, 5.012)
        uncertain(site.put("land_ck", f"Trial.court{j}", court, "stone", approx=True))
    for j, (y, half) in enumerate(CENTRES):
        path = Parts()
        # Follow each road section exactly, with a joint at each half metre.
        ends = (
            [y - half]
            + [i / 2 for i in range(-240, 161) if y - half < i / 2 < y + half]
            + [y + half]
        )

        def point(y):
            pos = (y + 120) * 2
            i = int(pos)
            return (cross[i][1] + (cross[i + 1][1] - cross[i][1]) * (pos - i) - shift, y, 5.006)

        for l, r in itertools.pairwise(ends):
            path.quad(point(l), (-24.5, l, 5.006), (-24.5, r, 5.006), point(r))
        uncertain(site.put("land_ck", f"Trial.link{j}", path, "stone", approx=True))
    for j, (y, length) in enumerate(RUNS):
        wall = Parts()
        for i in range(3):
            l = y + length * i / 3
            r = y + length * (i + 1) / 3
            mid = (l + r) / 2
            for a, b, z, t in [
                (l, r, 5, 6.37),
                (l, r, 6.56, 7.1),
                (l, mid - 0.085, 6.37, 6.56),
                (mid + 0.085, r, 6.37, 6.56),
            ]:
                wall.box(-24.79, -24.51, a, b, z, t)
        uncertain(site.put("SH", f"Trial.red{j}", wall, "red_brick", approx=True))
    s.frame_set(0)
    pose(s, shots(project)["S07"], 623)
    return s
