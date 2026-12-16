"""Additional film checks on the default saved files. All distances in metres."""

import sys
from math import dist, hypot
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests_blender")]
import test_composition
from chikan_paths import extent, tree
from test_street import check_loop, check_roll

from gzw.camera import sample
from gzw.model import load_project
from gzw_bl.scene import input_hash, manifest
from gzw_bl.take import take


def reject(fn, why):
    try:
        fn()
    except AssertionError as e:
        assert why in str(e), e
        print("REJECT", why, flush=True)
        return
    raise AssertionError("accepted " + why)


def visible(s, source):
    return [
        o
        for o in s.objects
        if o.type == "MESH" and not o.hide_render and o.get("source_id") == source
    ]


def on_camera(s, pos):
    x, y, z = world_to_camera_view(s, s.camera, Vector(pos))
    return z > 0 and 0.01 < x < 0.99 and 0.01 < y < 0.99


def offshore(s):
    boats = visible(s, "steamer_1")
    gap = extent(boats)[0][0] - 16
    assert gap >= 500, "H04"
    assert on_camera(s, (730, -60, 4)), "steamer outside"
    assert len(boats) == 4 and len(visible(s, "vendors")) > 4
    chain = s.objects["steamer_1.iron"]
    # The 36 chain links are emitted after the mast stays.
    z = [(chain.matrix_world @ v.co).z for v in list(chain.data.vertices)[-4320:]]
    assert min(z) < 0 < max(z), "anchor"
    return gap


def sea(s, q):
    for name in ("S02", "S03c"):
        view = test_composition.sample(s, q[name], camera=take)
        test_composition.verify(view)
        print("PASS T5 moving end", name, view, flush=True)
    take(s, q["S01a"], 120)
    gap = offshore(s)
    o = s.objects["steamer_1.iron"]
    loc = o.location.copy()
    try:
        o.location.x = 510
        bpy.context.view_layer.update()
        reject(lambda: offshore(s), "H04")
    finally:
        o.location = loc
    for key, tag in [("vendors", "S01a"), ("skiffs", "S01b")]:
        rigs = [
            o for o in s.objects if o.type == "ARMATURE" and o.get("source_id") == key
        ]
        assert len(rigs) == 4
        for r in rigs:
            check_loop(r)
            assert r["mode"] == "row" and r.parent["length_m"] == 6 and r["shot"] == tag
        for frame in (0, 120, 239):
            take(s, q[tag], frame)
            assert s.view_layers[0].use_pass_mist
            assert len(visible(s, key)) > 0
            if tag == "S01a":
                assert 3 <= sum(on_camera(s, r.parent.location) for r in rigs) <= 5
                assert all(
                    10
                    <= hypot(r.parent.location.x - 730, r.parent.location.y + 60)
                    <= 40
                    for r in rigs
                )
            else:
                for j in (1, 2):
                    hull = s.objects[f"junk_{j}.teak"]
                    assert not hull.hide_render and hull["sails"] == 3 - j
                    assert on_camera(s, hull.location + Vector((0, 0, 3)))
    print(
        "PASS S01 nearest steamer",
        gap,
        "m, chain, 4 vendors, 4 skiffs, two visible junks",
        flush=True,
    )


def road(s, q):
    bus = next(o for o in s.objects if o.get("vehicle") == "bus_1930s")
    ox = next(o for o in s.objects if o.get("vehicle") == "oxcart_highwheel")

    def one_bus():
        assert sum(o.get("vehicle") == "bus_1930s" for o in s.objects) == 1, "H20"

    one_bus()
    tmp = bus.copy()
    s.collection.objects.link(tmp)
    try:
        reject(one_bus, "H20")
    finally:
        bpy.data.objects.remove(tmp, do_unlink=True)
    assert check_roll(bus, 0.96, 8) == 768
    assert check_roll(ox, 1.6, 8) == 384
    assert s.render.use_motion_blur and s.render.motion_blur_shutter == 0.5
    assert len([o for o in s.objects if o.name.startswith("Wake.")]) == 28
    assert len(visible(s, "rural_banyan")) > 0
    assert extent([s.objects["kiln.stack"]])[2][1] <= 8
    assert (
        len(
            [
                o
                for o in s.objects
                if o.name.startswith("village.") and o.name.endswith(".roof")
            ]
        )
        == 4
    )
    positions = []
    for f in (0, 96, 191):
        take(s, q["S04a"], f)
        assert not bus.hide_render and ox.hide_render and not visible(s, "ox")
        positions.append(world_to_camera_view(s, s.camera, bus.location).x)
    assert positions[0] < 0 and abs(positions[1] - 0.5) < 0.001 and positions[2] > 1
    take(s, q["S04b"], 0)
    assert not visible(s, "bus") and not ox.hide_render
    for f in range(192):
        s.frame_set(f)
        cam = sample(q["S04b"], f)[0]
        assert abs(dist(ox.location.xy, cam[:2]) - 12) < 1e-4
        assert abs(ox.location.y - f * 0.9 / 24) < 1e-5
    print(
        "PASS S04 H20, 1152 rolling intervals, 28 dust cards, track 192 frames, 12 m, 0.9 m/s",
        flush=True,
    )


def snapshot(s):
    cam = s.camera
    actors = {
        o.name: tuple(tuple(v) for v in o.matrix_world)
        for o in s.objects
        if o.type == "MESH" and "shot" in o and not o.hide_render
    }
    assert actors
    return (
        cam.matrix_world.copy(),
        cam.data.lens,
        cam.data.shift_y,
        cam.data.dof.use_dof,
        cam.data.dof.focus_distance,
        cam.data.dof.aperture_fstop,
        actors,
    )


def seam(s, q):
    for i in range(18):
        take(s, q["S06"], 942 + i)
        source = snapshot(s)
        take(s, q["S07"], i)
        assert snapshot(s) == source
        assert source[3] and source[1] == 28 and 0 < source[2] < 0.2
    print(
        "PASS S06 to S07 camera, lens, shift, aperture, focus, all",
        len(source[-1]),
        "visible actor/vehicle mesh transforms x18",
        flush=True,
    )
    take(s, q["S07"], 623)
    last = snapshot(s)
    assert abs(last[2] - 0.2) < 1e-6
    assert test_composition.chamber(s, q["S07"], camera=take)
    assert test_composition.chamber(s, q["S07"])
    approved = snapshot(s)
    error = max(abs(v - w) for a, b in zip(last[0], approved[0]) for v, w in zip(a, b))
    print("S07 survey vs moving end matrix max delta", error, flush=True)
    assert error < 1e-6 and last[1:] == approved[1:]

    take(s, q["S06"], 942)
    graph = bpy.context.evaluated_depsgraph_get()
    static = [
        o.evaluated_get(graph)
        for o in s.objects
        if o.type == "MESH" and "shot" not in o
    ]
    world = tree(static)
    group = [o for o in s.objects if o.type == "MESH" and o.get("shot") == "S07"]
    sensors = s.camera.data
    radius = max(
        v.length * sensors.clip_start / abs(v.z) for v in sensors.view_frame(scene=s)
    )
    radius = max(radius, 0.135)
    for tag in ("S05", "S06", "S07"):
        n = q[tag]["duration_s"] * 24
        positions = [Vector(sample(q[tag], f)[0]) for f in range(n + 1)]
        margin = 100
        mobile = 100
        cast = (
            group
            if tag != "S05"
            else [o for o in s.objects if o.type == "MESH" and o.get("shot") == tag]
        )
        for f, a in enumerate(positions[:-1]):
            delta = (positions[f + 1] - a).length
            assert delta < 0.08, (tag, f, delta)
            margin = min(margin, world.find_nearest(a)[3] - delta - radius)
            if tag != "S06" or f >= 942 or f == 0:
                s.frame_set(max(0, f - 942) if tag == "S06" else f)
                boxes = [
                    (
                        o.matrix_world.inverted(),
                        min(o.matrix_world.to_scale()),
                        Vector(o.bound_box[0]),
                        Vector(o.bound_box[6]),
                    )
                    for o in cast
                ]
            for inv, k, lo, hi in boxes:
                v = inv @ a
                clearance = (
                    Vector([max(l - b, 0, b - r) for b, l, r in zip(v, lo, hi)]).length
                    * k
                )
                mobile = min(mobile, clearance - radius)
        assert margin > 0 and mobile > 0, (tag, margin, mobile)
        print(
            "PASS animated sweep",
            tag,
            n,
            "near sphere",
            radius,
            "static",
            margin,
            "sampled mobile",
            mobile,
            flush=True,
        )


def run():
    p = load_project()
    q = {s["id"]: s for s in p.film["shots"]}
    for region, check in [("xichi_road", road), ("xiying", sea), ("chikan", seam)]:
        bpy.ops.wm.open_mainfile(
            filepath=str(ROOT / "build" / (region + "_1932.blend"))
        )
        s = bpy.context.scene
        assert s["manifest_hash"] == manifest(s)["hash"] and s[
            "data_hash"
        ] == input_hash(p, region)
        check(s, q)
    print("PASS T5 reloaded travel scenes", flush=True)


if __name__ == "__main__":
    run()
