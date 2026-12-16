"""T3 geometry and continuous motion checks in saved Blender scenes."""

from itertools import combinations, pairwise
from math import dist, hypot

import bpy
from mathutils import Vector

from gzw.motion import Path
from gzw_bl import crowd, people
from gzw_bl.props import bus_1930s, junk, sampan, steamer
from gzw_bl.scene import pose
from gzw_bl.specimens import PLATES, make
from gzw_bl.units import Site


def rejects(fn):
    try:
        fn()
    except (ValueError, AssertionError):
        return
    raise AssertionError("Expected rejection")


def trees(s):
    heights = {}
    nursery = bpy.data.collections["Nursery"]
    assert nursery.name not in s.collection.children
    prototype_meshes = {obj.data for obj in nursery.objects}
    leaf_counts = {}
    meshes = set()
    for obj in s.objects:
        if "tree" not in obj:
            continue
        assert obj.data in prototype_meshes and obj.data.users >= 2
        key = obj["tree"]
        surface = obj["surface"]
        top = max((obj.matrix_world @ Vector(c)).z for c in obj.bound_box)
        ground = 3 + min(1, max(0, -obj.location.x / 600))
        heights[key] = max(heights.get(key, 0), top - ground)
        if obj["source_id"] == "T_xy":
            if surface == "bark":
                meshes.add(obj.data.name)
                x, y = obj.location.xy
                if x < -55:
                    assert abs(y) > 6.11 + 0.225
            else:
                leaf_counts[surface] = leaf_counts.get(surface, 0) + len(obj.data.polygons)
        if surface != "bark":
            assert len(obj.data.uv_layers) == 1
            nodes = bpy.data.materials["gray." + surface].node_tree.nodes
            assert nodes["Principled BSDF"].inputs["Alpha"].is_linked
            tex = next(n for n in nodes if n.type == "TEX_IMAGE")
            assert tex.image.packed_file and tex.image.size[:] == (64, 128)
    for key, h in heights.items():
        lo, hi = (
            (10, 14) if key.startswith("T_xy") else (6, 9) if key.startswith("palm") else (13, 13)
        )
        assert lo - 0.001 <= h <= hi + 0.001 and h <= 16, (key, h)
    ratio = leaf_counts["oldleaf"] / sum(leaf_counts.values())
    assert 0.04 < ratio < 0.06 and len(meshes) == 5 and len(heights) > 150 and "T_B01.0" in heights
    assert (
        bpy.data.materials["gray.oldleaf"].diffuse_color[:]
        == bpy.data.materials["gray.leaf"].diffuse_color[:]
    )
    poles = [o for o in s.objects if o.name.startswith("pole_xy") and o["surface"] == "teak"]
    assert len(poles) > 20
    for o in poles:
        assert 2 <= o["wires"] <= 4 and abs(o.dimensions.z - 7.55) < 0.002
    print(
        "PASS trees",
        len(heights),
        "tallest",
        max(heights.values()),
        "linked terminalia",
        len(meshes),
        "old leaves",
        ratio,
        "wood poles",
        len(poles),
    )


def check_loop(rig):
    assert len(rig.data.bones) == 13 and 1.55 <= rig["person_h"] <= 1.72
    rowing = rig["mode"] == "row"
    end = 36 if rowing else 48 / 1.8
    assert rig["hz"] == (24 / end if rowing else 1.8)
    curves = [f for f in rig.animation_data.action.fcurves if f.data_path.startswith("pose.")]
    assert len(curves) == (24 if rowing else 13)
    for f in curves:
        assert f.modifiers[0].type == "CYCLES"
        assert abs(f.range()[1] - end) < 1e-4
        assert abs(f.evaluate(0) - f.evaluate(end)) < 1e-4
    if rig["mode"] in ("pull", "walk", "carry"):
        assert any(
            "hip1" in f.data_path and abs(f.evaluate(0) - f.evaluate(7)) > 0.01 for f in curves
        )


def check_roll(body, diameter, seconds):
    wheels = [o for o in body.children if "diameter" in o]
    assert len(wheels) == (4 if body["vehicle"] == "bus_1930s" else 2)
    end = seconds * 24
    xyz = body.animation_data.action.fcurves
    for o in wheels:
        assert o["diameter"] == diameter
        outer = next(c for c in o.children if c["surface"] == "iron")
        assert abs(outer.dimensions.y - diameter) < 0.004
        angle = o.animation_data.action.fcurves[0]
        for t in range(1, end + 1):
            d = hypot(*(f.evaluate(t) - f.evaluate(t - 1) for f in xyz[:2]))
            assert (
                d > 0
                and abs((angle.evaluate(t) - angle.evaluate(t - 1)) * diameter * 0.5 + d) < 0.00008
            )
    return len(wheels) * end


def route(o):
    seq = o.animation_data.action.fcurves
    xy = [f for f in seq if f.data_path == "location"]
    assert len(xy) == 3 and all(
        len(f.keyframe_points) == 2 and f.keyframe_points[0].interpolation == "LINEAR" for f in xy
    )
    t = xy[0].range()[1]
    return Path(
        *(f.evaluate(0) for f in xy[:2]),
        *((f.evaluate(t) - f.evaluate(0)) * 24 / t for f in xy[:2]),
    )


def clearing(path, t, boxes, margin=0.4):
    # All west/east routes are straight and have no transverse drift.
    assert path.vy == 0
    a, b = sorted([path.x, path.at(t)[0]])
    for name, x0, x1, y0, y1 in boxes:
        gap = hypot(max(x0 - b, a - x1, 0), max(y0 - path.y, path.y - y1, 0))
        assert gap >= margin, (name, path, gap)


def check(s, project):
    trees(s)
    rows = Site(project, "xiying").records
    assert not any(o.type == "FONT" for o in s.objects)
    boxes = []
    for obj in s.objects:
        if obj.type != "MESH":
            continue
        key = obj["source_id"]
        if key.startswith("B") or key == "L_xy":
            pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
            xs, ys, zs = zip(*pts)
            if min(zs) < 5.9:
                boxes.append((obj.name, min(xs), max(xs), min(ys), max(ys)))
        if key == "pole_xy" and obj["surface"] == "teak":
            x, y, _ = obj.data.vertices[0].co
            boxes.append((obj.name, x - 0.24, x + 0.24, y - 0.24, y + 0.24))
        if "tree" in obj and obj["surface"] == "bark":
            x, y, _ = obj.location
            r = 1.4 if key == "T_B01" else 0.24
            boxes.append((obj.name, x - r, x + r, y - r, y + r))
    assert boxes
    car = next(o for o in s.objects if o.get("vehicle") == "rickshaw")
    wheel_samples = check_roll(car, 1.1, 24)
    v = route(car)
    assert abs(v.vx - 1.22) < 1e-5
    clearing(Path(v.x - 0.65, v.y, v.vx), 24 + 3 / v.vx, boxes, 0.76)
    assert len([o for o in s.objects if "vehicle" in o]) == 1
    actors = [o for o in s.objects if o.type == "ARMATURE"]
    assert len({o.data.name for o in actors}) == 1
    assert len({o.data.name for o in s.objects if "actor" in o}) < sum(
        "actor" in o for o in s.objects
    )
    for q in project.film["shots"]:
        key = q["id"]
        if key not in rows["people_xy"]["params"]["density"]:
            continue
        t = q["duration_s"]
        pose(s, q, t * 24 - 1)
        cast = [o for o in actors if o["shot"] == key]
        assert car.hide_render == (key != "S02")
        assert all(
            o.hide_render
            for o in s.objects
            if "shot" in o and o["shot"] != key and o.type == "MESH"
        )
        lo, hi = rows["people_xy"]["params"]["density"][key]
        assert lo <= len(cast) <= hi
        assert sum(o["role"] == "patrol" for o in cast) == int(key == "S02")
        minimum = 1e9
        for o in cast:
            check_loop(o)
            assert o["role"] in project.common["people"]["wardrobe"]
            p = route(o)
            clearing(p, t, boxes)
            if key == "S02":
                if o["mode"] == "pull":
                    assert (
                        abs(p.x - v.x - 1.94) < 0.001 and abs(p.vx - v.vx) < 0.00001 and p.y == v.y
                    )
                else:
                    assert abs(p.y - v.y) > 1.12
            for a, b in pairwise(q["camera"]["keys"]):
                dt = b["t"] - a["t"]
                velocity = [(j - i) / dt for i, j in zip(a["loc"], b["loc"])]
                cam = Path(*a["loc"][:2], *velocity[:2], radius=0)
                minimum = min(minimum, Path(*p.at(a["t"]), p.vx, p.vy).clearance(cam, dt))
        assert minimum >= 6, minimum
        for a, b in combinations(cast, 2):
            assert route(a).clearance(route(b), t) > 0
        print(
            "PASS swept paths", key, len(cast), "minimum camera clearance", round(minimum, 3), "m"
        )
    # Sample an entire gait cycle on the evaluated, reloaded rig. Allow hand thickness
    # at the shaft. Intentional contact is separate from the cabin and rotating wheels.
    driver = next(o for o in actors if o["mode"] == "pull")
    grip_gap = 0
    for frame in range(28):
        s.frame_set(frame)
        for side in (-1, 1):
            hand = s.objects[f"{driver.name}.elbow{side}.skin"]
            point = car.matrix_world.inverted() @ (hand.matrix_world @ Vector((0, 0, -0.298)))
            gap = hypot(point.x - side * 0.214, point.z - 0.79)
            grip_gap = max(grip_gap, gap)
            assert 1.68 <= point.y <= 2.24 and gap < 0.047, (frame, point, gap)
            for part in ("foot", "knee", "hip"):
                limb = s.objects[
                    f"{driver.name}.{part}{side}." + ("cane" if part == "foot" else "indigo")
                ]
                for corner in limb.bound_box:
                    local = car.matrix_world.inverted() @ (limb.matrix_world @ Vector(corner))
                    assert local.y > 0.7
    print("PASS puller 28 poses, max grip error m", grip_gap)
    rejects(lambda: clearing(Path(-30, 8, 1), 4, boxes))
    rejects(lambda: check_roll(car, 1.2, 24))
    # Force a real animation defect, then restore the f-curve.
    wheel = next(o for o in car.children if "diameter" in o)
    curve = wheel.animation_data.action.fcurves[0]
    last = curve.keyframe_points[-1]
    old = last.co.y
    last.co.y = old * 0.95
    rejects(lambda: check_roll(car, 1.1, 24))
    last.co.y = old
    check_roll(car, 1.1, 24)
    print(
        "PASS synchronized wheel intervals",
        wheel_samples,
        "rejected wall penetration, wrong diameter and 5% wheel slip",
    )


def check_library(project):
    for name in PLATES:
        s, shot = make(project, name)
        assert not any(o.type == "FONT" for o in s.objects)
        pose(s, shot, 0)
        for o in s.objects:
            if o.type == "ARMATURE":
                check_loop(o)
                assert dist(s.camera.location, o.matrix_world.translation) >= 6
            if "vehicle" in o:
                d = {"Pull": 1.1, "Ox": 1.6, "Handcart": 0.9, "S04a": 0.96}[name]
                print("PASS wheel", name, d, check_roll(o, d, 3))
            if o.type == "MESH":
                assert not o.data.validate()
        if name == "Ox":
            assert sum(".leg" in o.name and o.animation_data is not None for o in s.objects) == 8
        if name == "S04a":
            assert s.render.use_motion_blur and s.render.motion_blur_shutter == 0.5
            site = Site(project, "xichi_road")
            rejects(lambda site=site: bus_1930s.build(site, "bus", "Again", 1, 3, "S04a"))
        if name == "Sampan":
            assert abs(s.objects["Skiff.teak"].dimensions.y - 6) < 0.001
            assert sum(o.type == "ARMATURE" for o in s.objects) == 1
        if name == "Junk":
            assert abs(s.objects["Batten.teak"].dimensions.y - 16) < 0.001
        if name == "Steamer":
            hull = s.objects["Coastal.iron"]
            assert abs(hull.dimensions.y - 70) < 0.001 and min(v[2] for v in hull.bound_box) < 0
            assert s.objects["Coastal.khaki"].dimensions.z > 5
        if name == "Carry":
            assert sum("load.cane" in o.name for o in s.objects) == 1
        print("PASS specimen", name, s["manifest_hash"])
    site = Site(project, "xiying")
    rejects(lambda: bus_1930s.build(site, "rick_xy", "Bad", 1, 3, "S02"))
    rejects(lambda: sampan.build(site, "vendors", "Bad", "S01a", 8))
    rejects(lambda: junk.build(site, "junk_1", "Bad", 3))
    rejects(lambda: people.build(site, "people_xy", "Bad", "modern", "walk", "S02"))
    rejects(lambda: people.build(site, "people_xy", "Bad", "resident", "run", "S02"))
    site.records["steamer_1"] = {**site.records["steamer_1"], "transform": {"loc": [200, 0, 0]}}
    rejects(lambda: steamer.build(site, "steamer_1", "Bad"))
    for shot in project.film["shots"]:
        if shot["id"] in ("S05", "S07"):
            ck = Site(project, "chikan")
            plans = crowd.plan(ck, shot)
            lo, hi = ck.params("people_ck")["density"][shot["id"]]
            assert lo <= len(plans) <= hi
            print("PASS isolated crowd plan", shot["id"], len(plans))
    print(
        "PASS rejected extra bus, wrong region, long skiff, extra sail, role, action and nearshore steamer"
    )
