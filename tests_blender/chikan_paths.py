"""Additional independent T4 walkthrough checks on a reopened blend."""

import sys
from copy import deepcopy
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests_blender")]
import t4_required
import test_composition

from gzw.model import load_project
from gzw_bl.scene import pose


def tree(meshes):
    verts, faces = [], []
    for obj in meshes:
        n = len(verts)
        verts.extend(obj.matrix_world @ v.co for v in obj.data.vertices)
        faces.extend(tuple(n + k for k in face.vertices) for face in obj.data.polygons)
    return BVHTree.FromPolygons(verts, faces)


def extent(meshes):
    points = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    return [(min(v), max(v)) for v in zip(*points)]


def check(s):
    assert bpy.data.filepath and s["region"] == "chikan"
    shots = {q["id"]: q for q in load_project().film["shots"]}
    old = deepcopy(shots["S07"])
    old["camera"]["lens_mm"] = 32
    for k in old["camera"]["keys"][1:]:
        k["loc"] = [9, -1, 1.6]
    assert not test_composition.chamber(s, old)
    assert test_composition.chamber(s, shots["S07"])
    print("PASS original S07 rejected, chosen S07 accepted", flush=True)
    widths = t4_required.sections(s.objects["R05"])
    for name in ("S05", "S07"):
        shot = shots[name]
        pose(s, shot, 0)
        group = [o for o in s.objects if o.type == "ARMATURE" and o.get("shot") == name]
        actors = {o: [a for a in o.children_recursive if a.type == "MESH"] for o in group}
        cars = (
            {
                k: [o for o in s.objects if o.type == "MESH" and o.name.startswith(k)]
                for k in ("CK.Rick.", "CK.Cart.")
            }
            if name == "S07"
            else {}
        )
        assert all(actors.values()) and all(cars.values()) and len(group) == (12 if cars else 8)
        assert all(not o.modifiers for meshes in [*actors.values(), *cars.values()] for o in meshes)
        n = shot["duration_s"] * 24
        narrow = 0
        clearance = 10
        for frame in range(n):
            s.frame_set(frame)
            envelopes = {key: extent(meshes) for key, meshes in cars.items()}
            for actor, meshes in actors.items():
                (a, b), (l, r), (_, h) = extent(meshes)
                if name == "S05":
                    stations = widths[int((l + 120) * 2) : int((r + 120) * 2) + 2]
                    gap = min(a - max(p.x for p, q in stations), min(q.x for p, q in stations) - b)
                elif a > 4:
                    # Inside the east covered walk, clear of the bases and storefronts.
                    gap = min(a - 4.54, 7 - b, 3.6 - h)
                else:
                    # West pole edge and east colonnade.
                    gap = min(a + 3.40, 3.96 - b)
                assert gap > 0, (actor.name, frame, gap)
                clearance = min(clearance, gap)
                for k, ((x, y), (u, v), _) in envelopes.items():
                    if k == "CK.Rick." and actor["mode"] == "pull":
                        continue  # intentional shaft contact
                    if a < y and x < b and l < v and u < r:
                        narrow += 1
                        assert not tree(meshes).overlap(tree(cars[k])), (frame, actor.name, k)
        print(
            "PASS",
            name,
            n,
            "frames, minimum lateral/overhead margin",
            clearance,
            "vehicle pair BVH checks",
            narrow,
            flush=True,
        )


if __name__ == "__main__":
    check(bpy.context.scene)
