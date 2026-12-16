"""§11.0 in Blender NDC. Intersect the evaluated render geometry, not hidden LODs."""

from math import dist

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

from gzw.visibility import RAIL, RISER, TREAD, check_visibility, summarize
from gzw_bl.scene import pose


def sample(scene, shot, frame=None, camera=pose):
    camera(scene, shot, shot["duration_s"] * scene.render.fps - 1 if frame is None else frame)
    cam = scene.camera

    def ndc(target):
        x, y, z = world_to_camera_view(scene, cam, Vector(target))
        assert z > 0
        return round(x, 7), round(y, 7)

    def tip(name):
        mesh = scene.objects[name]
        assert not mesh.hide_render
        verts = [mesh.matrix_world @ v.co for v in mesh.data.vertices]
        z = max(v.z for v in verts)
        top = [v for v in verts if abs(v.z - z) < 0.0001]
        return sum(top, Vector()) / len(top)

    hidden = [obj for obj in scene.objects if obj.hide_render and not obj.hide_get()]
    for obj in hidden:
        obj.hide_set(True)
    try:
        bpy.context.view_layer.update()
        graph = bpy.context.evaluated_depsgraph_get()

        def first(target):
            d = Vector(target) - cam.location
            hit = scene.ray_cast(graph, cam.location, d.normalized(), distance=d.length + 0.015)
            if not hit[0]:
                return "MISS"
            if hit[4].name == "B01.stairs":
                # Face normal of the first intersection in world coordinates.
                if hit[2].z > 0.99:
                    return TREAD
                assert abs(hit[2].z) < 0.001, "Unexpected stair surface"
                return RISER
            return hit[4].name

        if shot["id"] == "S03c":
            pts = [tip(f"B05.spire{i}.E") for i in (-1, 1)]
            return {"spires": [ndc(v) for v in pts], "hits": [first(v) for v in pts]}
        tower = tip("B01.tower")
        # Use actual tread top polygons. Sample alternating columns across every riser.
        stair = scene.objects["B01.stairs"]
        treads = [p for p in stair.data.polygons if p.normal.z > 0.99]
        assert len(treads) == 401
        targets = [stair.matrix_world @ p.center for p in treads[:-1:2]]
        assert len(targets) == 200
        hits = [first(pt) for pt in targets]
        dial = scene.objects["B01.dial"]
        center = Vector([(min(a) + max(a)) / 2 for a in zip(*dial.bound_box)])
        center.y = min(v[1] for v in dial.bound_box)
        return {
            "front": ndc((-31, 15, 8.75)),
            "corner": ndc((-13, -12, 7.64)),
            "tip": ndc(tower),
            "tip_hit": first(tower),
            "clock_hits": [
                first(center + Vector((x, 0, z)))
                for x, z in [(0, 0), (-0.43, 0), (0.43, 0), (0, 0.43), (0, -0.43)]
            ],
            **summarize(hits),
        }
    finally:
        for obj in hidden:
            obj.hide_set(False)


def verify(result):
    def inside(pt):
        return all(0.03 <= v <= 0.97 for v in pt)

    if "spires" in result:
        assert all(inside(t) for t in result["spires"])
        assert result["hits"] == ["B05.spire-1.E", "B05.spire1.E"]
    else:
        assert 0.55 <= result["front"][0] <= 0.80
        assert 0.03 <= result["corner"][0] <= 0.30
        assert inside(result["tip"]) and result["tip_hit"] == "B01.tower"
        check_visibility(result)


def check(scene, project):
    for shot in project.film["shots"]:
        key = shot["id"]
        if key not in ("S02", "S03c"):
            continue
        cam = shot["camera"]
        assert 28 <= cam["lens_mm"] <= 40
        original = ([7, -13, 1.6], 295) if key == "S02" else ([-500, 0, 1.6], 270)
        for k in cam["keys"][-(2 if key == "S02" else 1) :]:
            assert dist(k["loc"], original[0]) <= 3 and abs(k["heading_deg"] - original[1]) <= 8
        result = sample(scene, shot)
        print("NDC", key, result, flush=True)
        verify(result)
        if key == "S02":
            for second in range(17, 24):
                probe = sample(scene, shot, second * scene.render.fps)
                verify(probe)
                print("HOLD", second, probe["first_hits"], probe["external_fraction"], flush=True)


def check_limits(scene, project):
    """Prove that the acceptance predicates actually reject misses and obstructions."""
    from copy import deepcopy

    def rejected(result):
        try:
            verify(result)
        except AssertionError:
            return
        raise AssertionError("Composition false positive: " + repr(result))

    shots = {s["id"]: s for s in project.film["shots"]}
    shot = deepcopy(shots["S02"])
    result = sample(scene, shot)
    verify(
        {
            **result,
            **summarize([TREAD] * 110 + [RISER] * 10 + [RAIL] * 20 + ["wall"] * 60),
            "front": (0.55, 0.5),
            "corner": (0.30, 0.5),
            "tip": (0.97, 0.03),
        }
    )
    for bad in [
        summarize([TREAD] * 139 + ["wall"] * 61),
        {"blocked": 61},
        summarize([TREAD] * 199),
        summarize([TREAD] * 201),
        summarize([TREAD] * 199 + ["MISS"]),
        {"rays": 199},
        {"front": (0.5499, 0.5)},
        {"front": (0.8001, 0.5)},
        {"corner": (0.0299, 0.5)},
        {"corner": (0.3001, 0.5)},
        {"tip": (0.5, 0.9701)},
        {"tip_hit": "B01.roof"},
        {"clock_hits": ["B01.cornice"]},
        {"clock_hits": []},
        {"clock_hits": ["B01.dial"] * 4},
        {"clock_hits": ["B01.dial"] * 6},
        {"clock_hits": ["B01.ticks"] * 4 + ["B01.cornice"]},
        {"clock_hits": ["B01.ticks"] * 4 + ["MISS"]},
    ]:
        rejected({**result, **bad})
    # Historical test fixture: the uncorrected pose clips the lower part of the clock.
    shot["camera"]["lens_mm"] = 35
    for k in shot["camera"]["keys"][-2:]:
        k.update(loc=[7, -13, 1.6], heading_deg=295)
    original = sample(scene, shot)
    assert "B01.cornice" in original["clock_hits"]
    rejected(original)
    spires = sample(scene, shots["S03c"])
    for side in (0, 1):
        clipped = deepcopy(spires)
        clipped["spires"][side] = (0.5, 0.97001)
        rejected(clipped)
        blocked = deepcopy(spires)
        blocked["hits"][side] = "MISS"
        rejected(blocked)
    print("PASS composition limits, 23 rejection cases including original S02 clock occlusion")


def chamber(scene, shot, frame=623, camera=pose):
    """S07, 20 by 10 equal-area cells across the first 2.35 x 2.5 m of alley."""
    from gzw.chikan import composition

    camera(scene, shot, frame)
    cam = scene.camera
    hidden = [o for o in scene.objects if o.hide_render and not o.hide_get()]
    for o in hidden:
        o.hide_set(True)
    try:
        bpy.context.view_layer.update()
        graph = bpy.context.evaluated_depsgraph_get()

        def ndc(v):
            q = world_to_camera_view(scene, cam, Vector(v))
            assert q.z > 0
            return q.x, q.y

        def first(v):
            d = Vector(v) - cam.location
            hit = scene.ray_cast(graph, cam.location, d.normalized(), distance=d.length + 0.002)
            return hit[4].name if hit[0] else ""

        def clear(v):
            x, y = ndc(v)
            return 0 <= x <= 1 and 0 <= y <= 1 and not first(v)

        cap = scene.objects["B08.tower"]
        points = [cap.matrix_world @ v.co for v in cap.data.vertices]
        top = max(v.z for v in points)
        crown = [v for v in points if v.z > top - 0.001]
        tip = sum(crown, Vector()) / len(crown)
        margin = min(min(a, 1 - a) for v in points for a in ndc(v))
        stairs = scene.objects["P04"]
        x = max(v.co.x for v in stairs.data.vertices)
        width = stairs.dimensions.y
        flags = [
            clear((x, width * ((i + 0.5) / 20 - 0.5), 0.14 + 2.5 * (j + 0.5) / 10))
            for i in range(20)
            for j in range(10)
        ]
        front = (-4, 10.2, 4.8)
        # Test the actual colonnade, not just the empty plane in front.
        hit = first((-4.6, 10.2, 4.8))
        tip_hit = first(tip)
        stats = ndc(front), ndc(tip), ndc((x, 0, 1.39)), sum(flags), margin, hit, tip_hit
        print("S07", frame, stats, flush=True)
        return (
            composition(stats[0][0], stats[1], stats[2][0], flags)
            and margin >= 0.03
            and hit.startswith("B08")
            and tip_hit == "B08.tower"
        )
    finally:
        for o in hidden:
            o.hide_set(False)


def alley_hold(scene, shot):
    """The camera is locked after the turn. Ray-test fixed geometry once and every moving pose."""
    from mathutils.bvhtree import BVHTree

    pose(scene, shot, 312)
    cam = scene.camera
    eye = cam.location.copy()
    fixed = cam.matrix_world.copy()
    targets = [
        Vector((-4, 2.35 * ((i + 0.5) / 20 - 0.5), 0.14 + 2.5 * (j + 0.5) / 10))
        for i in range(20)
        for j in range(10)
    ]
    mobile = [o for o in scene.objects if o.type == "MESH" and o.get("shot") == "S07"]
    assert mobile and not any(o.hide_render or o.modifiers for o in mobile)
    hide = [
        o for o in scene.objects if (o.hide_render or o.get("shot") == "S07") and not o.hide_get()
    ]
    for o in hide:
        o.hide_set(True)
    try:
        graph = bpy.context.evaluated_depsgraph_get()
        rays = []
        for v in targets:
            x, y, z = world_to_camera_view(scene, cam, v)
            d = v - eye
            if (
                z > 0
                and 0 <= x <= 1
                and 0 <= y <= 1
                and not scene.ray_cast(graph, eye, d.normalized(), distance=d.length + 0.002)[0]
            ):
                rays.append((d.normalized(), d.length + 0.002))
    finally:
        for o in hide:
            o.hide_set(False)
    counts = []
    for frame in range(312, 624):
        scene.frame_set(frame)
        assert cam.matrix_world == fixed
        points, faces = [], []
        for o in mobile:
            mat = o.matrix_world
            bounds = [mat @ Vector(v) for v in o.bound_box]
            if min(v.y for v in bounds) > 1.175 or max(v.y for v in bounds) < eye.y:
                continue
            n = len(points)
            points.extend(mat @ v.co for v in o.data.vertices)
            faces.extend(tuple(n + k for k in p.vertices) for p in o.data.polygons)
        tree = BVHTree.FromPolygons(points, faces) if faces else None
        counts.append(sum(not tree or tree.ray_cast(eye, d, l)[0] is None for d, l in rays))
    print(
        "S07 hold",
        len(counts),
        "frames",
        min(counts),
        "at",
        312 + counts.index(min(counts)),
        max(counts),
        counts[-1],
        flush=True,
    )
    return counts
