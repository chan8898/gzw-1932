"""Check actual moving trouser meshes against outer shirt panels on Chikan residents."""

import bpy
from mathutils.bvhtree import BVHTree


def mesh(data, matrix=None):
    # Exclude only the underside cap where the leg must exit the garment.
    if matrix is None:
        assert len(data.polygons[0].vertices) == 40
    return BVHTree.FromPolygons(
        [v.co if matrix is None else matrix @ v.co for v in data.vertices],
        [p.vertices[:] for p in data.polygons if matrix is not None or p.index != 0],
    )


def check():
    scene = bpy.context.scene
    shirts = {}
    subjects = {}
    for rig in scene.objects:
        if rig.get("role") != "resident" or rig.type != "ARMATURE":
            continue
        (top,) = [
            o
            for o in rig.children
            if o.parent_bone == "trunk" and o["surface"] in ("linen", "indigo")
        ]
        if top.data not in shirts:
            shirts[top.data] = mesh(top.data)
        legs = [o for o in rig.children if o.parent_bone.startswith("hip")]
        assert len(legs) == 2
        subjects[rig.name] = (top, legs)
    assert len(subjects) == 18
    for tag in ("S05", "S07"):
        pairs = failures = 0
        examples = []
        # 80 rendered instants span three exact cycles at the approved 1.8 steps/s.
        for f in range(80):
            scene.frame_set(f)
            for name, (top, legs) in subjects.items():
                if not name.startswith(tag):
                    continue
                for leg in legs:
                    pairs += 1
                    matrix = top.matrix_world.inverted() @ leg.matrix_world
                    hits = shirts[top.data].overlap(mesh(leg.data, matrix))
                    if hits:
                        failures += 1
                        if len(examples) < 4:
                            examples.append((f, leg.name, hits[0]))
        print("SEAMS", tag, pairs, failures, examples, flush=True)
        yield failures


if __name__ == "__main__":
    assert sum(check()) == 0, "trousers crossing outer shirt"
