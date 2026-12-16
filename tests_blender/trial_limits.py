"""Bound S05 street access and probe S07 self-occlusion without moving a camera."""

import sys
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests_blender")]
from chikan_paths import tree
from t4_required import bounds, sections

from gzw_bl.scene import manifest


def probe(s):
    assert manifest(s)["hash"] == s["manifest_hash"]
    pairs = sections(s.objects["R05"])
    if s.get("trial") == "A":
        east = max(r.x for l, r in pairs if 0 <= l.y <= 30)
        # Both S05 endpoints specify X=-29. Even the westernmost allowed eye
        # cannot reach the shifted road, regardless of lens or heading.
        print("A S05 east edge max", east, "gap to X=-32", -32 - east)
        assert east < -32

    meshes = [
        o
        for o in s.objects
        if o.type == "MESH" and (o.name == "B08" or o.name.startswith("B08."))
    ]
    assert all(not o.hide_render for o in meshes)
    graph = bpy.context.evaluated_depsgraph_get()
    meshes = [o.evaluated_get(graph) for o in meshes]
    building = tree(meshes)
    tags = [o.name for o in meshes for p in o.data.polygons]
    # Horizontal 0.25 m lattice about SPEC (9,-1). Fixed walking eye height.
    eyes = [
        Vector((9 + i / 4, -1 + j / 4, 1.6))
        for i in range(-12, 13)
        for j in range(-12, 13)
        if i * i + j * j <= 144
    ]
    for side, normal in [
        (".E", (1, 0, 0)),
        ("", (0, -1, 0)),
        (".W", (-1, 0, 0)),
        (".N", (0, 1, 0)),
    ]:
        obj = s.objects["B08.dial" + side]
        center = Vector([(l + r) / 2 for l, r in bounds(obj)])
        axis = Vector(normal)
        tangent = Vector((-axis.y, axis.x, 0))
        pts = [
            center,
            center + tangent * 0.53,
            center - tangent * 0.53,
            center + Vector((0, 0, 0.53)),
            center - Vector((0, 0, 0.53)),
        ]

        def score(origin, pts=pts, obj=obj, side=side):
            hits = 0
            for end in pts:
                d = end - origin
                i = building.ray_cast(origin, d.normalized(), d.length + 0.002)[2]
                assert i is not None
                hits += tags[i] in (obj.name, "B08.marks" + side)
            return hits

        # Positive fixture at the face normal checks that the target is hittable.
        assert score(center + axis * 1.2) == 5
        scores = [score(v) for v in eyes]
        print(
            s.get("trial", "C"),
            obj.name,
            "normal 5/5, grid",
            len(scores),
            "best",
            max(scores),
            "of 5, complete",
            scores.count(5),
            flush=True,
        )
        assert len(scores) == 441 and max(scores) < 5


for path in ("chikan_1932.blend", "T4A/11.0/isolated.blend"):
    bpy.ops.wm.open_mainfile(filepath=str(ROOT / "build" / path))
    probe(bpy.context.scene)
