"""Independently inspect the evaluated rigid meshes, including interpolated poses."""

from math import cos, sin, tau

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from gzw_bl import craft
from gzw_bl.props import sampan
from gzw_bl.units import Site


def center(points):
    return sum(points, Vector()) / len(points)


def inspect_pose(scene, length, t):
    scene.frame_set(int(t), subframe=t % 1)
    hull = scene.objects["Skiff.teak"]
    armatures = [o for o in scene.objects if o.type == "ARMATURE"]
    assert len(armatures) == 1 and armatures[0].parent == hull, "one operator"
    assert abs(hull.dimensions.y - length) < 0.0001 and 5 <= length <= 7, "hull length"
    rig = armatures[0]
    # This isolated fixture may contain only the hull, thwarts, pin, scull and boatman.
    meshes = {o.name.removeprefix("Skiff."): o for o in scene.objects if o.type == "MESH"}
    assert {k for k, v in meshes.items() if v.parent != rig} == {
        "teak",
        "cane",
        "pin.teak",
        "scull.teak",
    }, "single scull"
    assert all(not o.hide_render for o in meshes.values()), "hidden parts"
    pts = {k: [o.matrix_world @ v.co for v in o.data.vertices] for k, o in meshes.items()}
    trees = {
        k: BVHTree.FromPolygons(pts[k], [p.vertices[:] for p in o.data.polygons])
        for k, o in meshes.items()
    }
    scull = "scull.teak"
    oar = meshes[scull]
    pin = center(pts["pin.teak"][-70:])  # actual ten-sided, seven-ring pivot ball
    assert abs(pin.x) < 1e-5 and 0 < pin.y + length / 2 < 0.1 and pin.z > 0.51, "stern pin"
    assert oar.parent == hull and (oar.matrix_world.translation - pin).length < 1e-5, "pivot slip"
    assert trees["pin.teak"].overlap(trees["teak"]) and trees[scull].overlap(trees["pin.teak"]), (
        "pin contact"
    )
    assert not any(trees[scull].overlap(trees[k]) for k in ("teak", "cane")), "scull penetration"

    # Actual flared tip corners and two twelve-sided, two-ring grip collars.
    wood = pts[scull]
    assert len(wood) == 24 + 12 + 48, "single blade"
    tip = center(wood[32:36])
    assert tip.y < -length / 2 - 1.8 and max(p.z for p in wood[32:36]) < -0.15, "immersed blade"
    phase = t * tau / 36
    assert abs(tip.x - 0.524 * sin(phase)) < 0.01, "sweep phase"
    width = wood[33] - wood[32]
    assert (
        width.length > 0.23
        and abs(width.z / width.length + sin(0.8 * cos(phase)) * cos(0.47 + 0.018 * cos(2 * phase)))
        < 0.005
    ), "feather phase"
    trunk = meshes["rower.trunk.indigo"].matrix_world @ Vector((0, 0, 0.49))
    assert abs(trunk.x / rig.scale.x + 0.139 * sin(phase)) < 0.006, "body phase"

    errors = []
    hands = set()
    for side, start in ((-1, 36), (1, 60)):
        hand = f"rower.elbow{side}.skin"
        hands.add(hand)
        # The first 16 vertices and 10 faces form the forearm. The rest form the fist.
        palm = center(pts[hand][16:])
        grip = center(wood[start : start + 24])
        errors.append((palm - grip).length)
        assert errors[-1] < 0.002, "grip slip"
        contacts = trees[hand].overlap(trees[scull])
        assert contacts and all(i >= 10 for i, _ in contacts), "palm only"
        sole = pts[f"rower.foot{side}.cane"][:4]
        for p in sole:
            hit = trees["teak"].ray_cast(p + Vector((0, 0, 0.05)), Vector((0, 0, -1)))[0]
            assert hit and (p - hit).length < 1e-5, "deck contact"
        assert not trees[hand].overlap(trees["rower.trunk.indigo"]), "arm penetration"
    assert not trees["rower.elbow-1.skin"].overlap(trees["rower.elbow1.skin"]), "crossed arms"
    for name, obj in meshes.items():
        if obj.parent == rig:
            if name not in hands:
                assert not trees[scull].overlap(trees[name]), "body penetration"
            for obstacle in ("teak", "cane", "pin.teak"):
                if obstacle == "teak" and name.endswith(".cane") and ".foot" in name:
                    continue  # four sole corners ray-tested above
                assert not trees[name].overlap(trees[obstacle]), "boatman penetration"
    return max(errors), tip, trunk


def negatives(s):
    def reject(reason, t=9, case=""):
        try:
            inspect_pose(s, 6, t)
        except AssertionError as exc:
            assert str(exc) == reason, (reason, exc)
            print("SCULL rejected", case or reason, "frame", t)
        else:
            raise AssertionError("accepted " + reason)

    o = s.objects["Skiff.scull.teak"]
    for obj, reason in ((o, "single scull"), (s.objects["Skiff.rower"], "one operator")):
        extra = obj.copy()
        s.collection.objects.link(extra)
        extra.location.x = 0.72
        if obj == o:
            original = o.location.copy()
            o.location.x = -0.72
            reject(reason, case="paired side oars")
            o.location = original
        else:
            reject(reason)
        bpy.data.objects.remove(extra, do_unlink=True)
    for name, offset, reason in [
        ("pin.teak", (0.72, 0, 0), "stern pin"),
        ("scull.teak", (0.04, 0, 0), "pivot slip"),
        ("rower.elbow-1.skin", (0.04, 0, 0), "grip slip"),
        ("rower.trunk.indigo", (0.25, 0, 0), "body phase"),
        ("rower.foot1.cane", (0, 0.04, 0), "deck contact"),
        ("cane", (0, -1.3, 0.23), "boatman penetration"),
    ]:
        obj = s.objects["Skiff." + name]
        old = obj.location.copy()
        obj.location += Vector(offset)
        reject(reason, 9.5)
        obj.location = old
    # Freeze the actual trunk animation at mid-stroke while the scull keeps moving.
    rig = s.objects["Skiff.rower"]
    s.frame_set(0)
    trunk = [f for f in rig.animation_data.action.fcurves if "trunk" in f.data_path]
    assert len(trunk) == 4
    for fc in trunk:
        fc.mute = True
    reject("body phase", case="frozen torso")
    for fc in trunk:
        fc.mute = False
    inspect_pose(s, 6, 9)
    # Intrude a real shaft vertex through the stern, retaining the pivot and both collars.
    v = o.data.vertices[12]
    old = v.co.copy()
    v.co = (0, 0.11, -0.9)
    reject("scull penetration")
    o.data.vertices[12].co = old
    o.data.update()
    inspect_pose(s, 6, 4.5)
    for axis, reason in [(1, "feather phase"), (2, "sweep phase")]:
        fc = o.animation_data.action.fcurves.find("rotation_euler", index=axis)
        fc.mute = True
        o.rotation_euler[axis] = 0
        reject(reason, 4.5)
        fc.mute = False
    bpy.data.objects.remove(o, do_unlink=True)
    reject("single scull", case="missing scull")


def check(project):
    for length in (5, 7, 6):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        site = Site(project, "xiying")
        craft.library()
        sampan.build(site, "vendors", "Skiff", "Sampan", length)
        s = site.scene
        curves = s.objects["Skiff.scull.teak"].animation_data.action.fcurves
        assert len(curves) == 3
        for fc in curves:
            assert fc.modifiers[0].type == "CYCLES" and tuple(fc.range()) == (0, 36)
            assert len(fc.keyframe_points) == 37 and abs(fc.evaluate(0) - fc.evaluate(36)) < 1e-6
        poses = [inspect_pose(s, length, i / 2) for i in range(73)]
        for i in (1, 2):
            assert (poses[0][i] - poses[-1][i]).length < 1e-5
        print(
            "SCULL PASS",
            length,
            "m poses",
            len(poses),
            "max grip mm",
            round(1000 * max(p[0] for p in poses), 5),
            "tip x range",
            tuple(round(op(p[1].x for p in poses), 4) for op in (min, max)),
        )
    negatives(s)
