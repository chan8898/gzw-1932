"""Track palm centre to physical timber/cane surface over two complete shots."""

import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from gzw.farm import write
from gzw.model import load_project


def palm(rig, side):
    bone = rig.pose.bones["elbow" + str(side)]
    return rig.matrix_world @ bone.matrix @ Vector((0, -0.298, 0))


def distance(rig, side, target, surface):
    point = target.matrix_world.inverted() @ palm(rig, side)
    nearest = surface.find_nearest(point)[0]
    return (target.matrix_world @ nearest - palm(rig, side)).length


def verify(distances):
    # Model palm half-width 41 mm. This is only a reach bound, not finger collision.
    if not distances or max(distances) > 0.041:
        raise ValueError("palm out of reach")


def run(shot):
    tag = shot["id"]
    bpy.ops.wm.open_mainfile(
        filepath=str(ROOT / "build" / (shot["region"] + "_1932.blend"))
    )
    scene = bpy.context.scene
    rig = scene.objects[tag + ".actor0"]
    assert rig["mode"] == "pull"
    support = scene.objects["Rick.teak" if tag == "S02" else "CK.Rick.teak"]
    pairs = [(rig, side, support) for side in (-1, 1)]
    if tag == "S07":
        porter = scene.objects["S07.actor1"]
        assert porter["mode"] == "carry"
        pairs.append((porter, 1, scene.objects["S07.actor1.load.cane"]))
    surfaces = {
        o: BVHTree.FromPolygons(
            [v.co for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons]
        )
        for _, _, o in pairs
    }
    gaps = {f"{r.name}/{side}": [] for r, side, _ in pairs}
    for frame in range(shot["duration_s"] * 24):
        scene.frame_set(frame)
        for r, side, o in pairs:
            gaps[f"{r.name}/{side}"].append(distance(r, side, o, surfaces[o]))
    result = {
        k: {"n": len(v), "min_m": min(v), "max_m": max(v)} for k, v in gaps.items()
    }
    print("MEASURE", tag, result, flush=True)
    for v in gaps.values():
        verify(v)
    for obj in surfaces:
        # Cane is parented to a rotated torso. Move in world space, not along the pole.
        original = obj.matrix_world.copy()
        raised = original.copy()
        raised.translation.z += 0.25
        obj.matrix_world = raised
        bpy.context.view_layer.update()
        assert (obj.matrix_world.translation - raised.translation).length < 1e-5
        try:
            verify([distance(r, s, o, surfaces[o]) for r, s, o in pairs if o == obj])
        except ValueError:
            print("REJECT raised 250 mm", obj.name, flush=True)
        else:
            raise AssertionError(obj.name)
        finally:
            obj.matrix_world = original
    return result


if __name__ == "__main__":
    write(
        ROOT / "out/T7A/grips.json",
        {
            q["id"]: run(q)
            for q in load_project().film["shots"]
            if q["id"] in ("S02", "S07")
        },
    )
