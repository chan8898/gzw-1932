"""Inspect all ten routes from R05 to R06 on evaluated, reloaded meshes."""

import sys
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests_blender")]
from chikan_paths import tree
from t4_required import bounds
from test_trial import MOUTHS

from gzw_bl.scene import manifest


def static(s):
    dg = bpy.context.evaluated_depsgraph_get()
    items = [
        o.evaluated_get(dg)
        for o in s.objects
        if o.type == "MESH"
        and "shot" not in o
        and not o.name.startswith(
            ("D.", "P04.", "P05.worn", "P05.seams", "pier_U", "R05", "upper", "lower")
        )
        and o.name not in {"P04", "P05"}
    ]
    return tree(items)


def verify(s):
    shell = static(s)
    for i, (key, cy) in enumerate(MOUTHS):
        floor = tree([o for o in s.objects if o.name in (key, key + ".worn")])
        blocked = []
        h = bounds(s.objects[key])[1][1] - cy
        for j in range(121):
            x = -24.49 + j * (20.48 / 120)
            for k in range(11):
                y = cy + (h - 0.10) * (k - 5) / 5
                surface = floor.ray_cast(Vector((x, y, 6)), Vector((0, 0, -1)))[0]
                assert surface is not None, (key, x, y)
                start = surface + Vector((0, 0, 0.02))
                if shell.ray_cast(start, (0, 0, 1), 2.08)[0] is not None:
                    blocked.append((x, y))
        assert not blocked, (key, len(blocked), blocked[:2])
        # R06 extends to the bottom edge and beyond it on the same walking line.
        assert s.objects["R06"].ray_cast((-3.98, cy, 1), (0, 0, -1))[0]
        print(
            key,
            "y",
            cy,
            "1331 step rays, 0 obstructions through +2.10, R06 joined",
            flush=True,
        )
    count = 0
    for o in s.objects:
        if not o.name.startswith("D."):
            continue
        for face in o.data.polygons:
            a, b, c, d = [o.matrix_world @ o.data.vertices[j].co for j in face.vertices]
            for k in range(91):
                for j in range(13):
                    t = (k + 0.5) / 91
                    v = a.lerp(b, t).lerp(d.lerp(c, t), (j + 0.5) / 13)
                    assert (
                        shell.ray_cast(v + Vector((0, 0, 0.02)), (0, 0, 1), 2.08)[0]
                        is None
                    ), (o.name, v)
                    count += 1
    print("PASS upper headroom all direct/branch faces", count, flush=True)


if __name__ == "__main__":
    s = bpy.context.scene
    assert s["layout"] == "D" and manifest(s)["hash"] == s["manifest_hash"]
    verify(s)
