"""T1/T2 Blender acceptance. Run with --factory-startup --python-exit-code 1."""

import argparse
import json
import math
import sys
import tempfile
import time
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests_blender")]
import itertools

import chikan_paths
import t4_required
import test_chikan
import test_composition
import test_d_layout
import test_d_motion
import test_d_release
import test_joints
import test_landmarks
import test_sampan
import test_street
import test_variants

from gzw.model import REGIONS, load_project
from gzw_bl import evidence_view
from gzw_bl.scene import build, manifest, pose, save


def close(actual, target, tol=1e-4):
    assert abs(actual - target) < tol, (actual, target)


def hit(obj, x, y):
    ok, point, _, _ = obj.ray_cast(
        obj.matrix_world.inverted() @ Vector((x, y, 55)), (0, 0, -1)
    )
    assert ok, (obj.name, x, y)
    return (obj.matrix_world @ point).z


def widths(obj):
    points = [v.co.copy() for v in obj.data.vertices]
    return [math.hypot(a.x - b.x, a.y - b.y) for a, b in zip(points[::2], points[1::2])]


def check_geometry(s, region, rows):
    obs = s.objects
    for obj in obs:
        if obj.type == "ARMATURE":
            assert obj.get("source_id") in rows and len(obj.data.bones) == 13
            assert obj.animation_data.action
            continue
        assert obj.type in {"MESH", "CAMERA", "LIGHT"}
        if obj.type != "MESH":
            continue
        assert obj["source_id"] in rows
        assert obj["form"] in (rows[obj["source_id"]]["evidence"]["form"], "U")
        assert not obj.data.validate()
        assert all(math.isfinite(c) for v in obj.data.vertices for c in v.co)
        if rows[obj["source_id"]]["kind"].startswith("building."):
            bounds = [obj.matrix_world @ Vector(pt) for pt in obj.bound_box]
            x, _y, z = [sum(axis) / 8 for axis in zip(*bounds)]
            ground = 0
            if region == "xiying":
                ground = 3 + min(1, max(0, -x / 600))
            elif region == "chikan" and x <= -24.5:
                ground = 5
            top = max(p[2] for p in bounds) - ground
            cap = {"xiying": 16.5, "chikan": 13, "xichi_road": 8}[region]
            if obj["source_id"] == "B05":
                cap = 28
            if obj["source_id"] == "B08":
                cap = 14.5
            assert top <= cap + 0.01, (obj.name, top)
    expected = {
        "xiying": {"R01": 12, "R02": 9, "R02x": 8, "R02y": 8},
        "xichi_road": {"R09": 6},
        "chikan": {"R06": 8, "R_dz": 7},
    }[region]
    if region == "chikan":
        grid = [o.name for o in obs if o.name.startswith("R08.")]
        assert len(grid) == 13
        expected.update({key: 8 for key in grid})
    for key, width in expected.items():
        measured = widths(obs[key])
        assert len(measured) >= 2
        for w in measured:
            close(w, width)
    print("PASS widths", region, expected)
    if region == "xiying":
        for x, z in [(0, 3), (-300, 3.5), (-600, 4)]:
            close(hit(obs["land_xy"], x, 25), z)
        close(hit(obs["shore"], 15.8, 10), 3)
        close(hit(obs["mudflat"], 16.001, 1), 0.5, 0.001)
        close(hit(obs["mudflat"], 84, 1), 0)
        close(hit(obs["sea"], 750, -60), 0)
        for key in expected:
            for side in (-1, 1):
                drain = obs[f"{key}.drain.{side}.0"]
                a, b = drain.data.vertices[0].co, drain.data.vertices[5].co
                close(math.hypot(a.x - b.x, a.y - b.y), 0.4)
        assert hit(obs["R01.drain.1.1"], 6.2, 20) < 2.8
        assert not obs["land_xy"].ray_cast((6.2, 20, 30), (0, 0, -1))[0]
        for name, x, h in [
            ("B01", -31, 11.4),
            ("B01.tower", -31, 15.75),
            ("B02", -24, 9.2),
        ]:
            close(max(v[2] for v in obs[name].bound_box) - (3 - x / 600), h)
        print(
            "PASS elevations 3/3.5/4 m, shore 3, mud 0.5..0, sea 0, open drains and landmark envelopes"
        )
    elif region == "chikan":
        assert not any(
            rows[o["source_id"]]["kind"] == "water" for o in obs if o.type == "MESH"
        )
        close(hit(obs["upper"], -35, 3), 5)
        close(hit(obs["lower"], 0, 7), 0)
        close(hit(obs["R05"], -42.25, 16), 5)
        close(hit(obs["terrace.wall"], -24.55, 20), 5)
        measured = widths(obs["R05"])
        assert len(measured) == 401 and 3 <= min(measured) < 4 < max(measured) <= 5
        for key in ("P04", "P05"):
            stair = obs[key]
            assert len({round(v.co.z, 5) for v in stair.data.vertices}) == 37
            for actual, want in zip(stair.dimensions, (20.5, 2.35, 5)):
                close(actual, want)
        close(max(v[2] for v in obs["B08"].bound_box), 9.6)
        close(max(v[2] for v in obs["B08.tower"].bound_box), 13.8)
        print(
            "PASS terrace 5/0 m, P04/P05 36 steps, B08, R05 401 sections",
            min(measured),
            max(measured),
        )
    else:
        close(hit(obs["fields"], 0, 0), 0)
        close(hit(obs["pond"], 45, -100), -0.18)
        vs = [v.co.copy() for v in obs["R09"].data.vertices]
        centers = [(a + b) * 0.5 for a, b in zip(vs[::2], vs[1::2])]
        distance = sum((b - a).length for a, b in itertools.pairwise(centers))
        close(distance, 600, 0.002)
        assert centers[-1].x > 0
        print("PASS field 0 m, pond -0.18 m, road centreline", distance)


def check_views(s, project, region):
    assert s.render.engine == "CYCLES" and s.cycles.device == "CPU"
    assert s.view_settings.view_transform == "AgX" and s.view_layers[0].use_pass_mist
    sky = s.world.node_tree.nodes.get("Sky Texture")
    assert sky.sky_type == "NISHITA"
    sun = s.objects["Sun"].matrix_world.to_3x3() @ Vector((0, 0, 1))
    close(math.asin(sun.z), sky.sun_elevation)
    close(math.cos(math.atan2(sun.x, sun.y) + sky.sun_rotation), 1)
    for key in project.common["materials"]:
        for mode in ("gray", "trial"):
            n = bpy.data.materials[mode + "." + key].node_tree.nodes
            for label in [
                "Rain streaks",
                "Corner AO",
                "Damp",
                "Surface",
                "Micro relief",
                "Patina",
            ]:
                assert n.get(label), label
            assert n["Principled BSDF"].inputs["Base Color"].is_linked
            assert n["Principled BSDF"].inputs["Normal"].is_linked
            assert n["Roof lichen" if key == "tile" else "Base moss"]
    for mode in ["gray", "trial", "evidence", "white"]:
        evidence_view.apply(s, mode)
        for o in s.objects:
            if o.type == "MESH":
                name = (
                    "form." + o["form"]
                    if mode == "evidence"
                    else mode + "." + o["surface"]
                )
                if mode == "evidence" and "tree" in o and o["surface"] != "bark":
                    name += "." + o["surface"]
                    assert (
                        bpy.data.materials[name]
                        .node_tree.nodes["Principled BSDF"]
                        .inputs["Alpha"]
                        .is_linked
                    )
                assert o.data.materials[0].name == name, (o.name, mode, name)
    assert any(
        n.type == "WIREFRAME" for n in bpy.data.materials["form.U"].node_tree.nodes
    )
    for shot in project.film["shots"]:
        if shot["region"] != region:
            continue
        for key in shot["camera"]["keys"]:
            pose(s, shot, round(key["t"] * 24))
            x, y, z = s.camera.location
            if region == "xiying":
                ground = hit(s.objects["sea" if x > 16 else "land_xy"], x, y)
            elif region == "chikan":
                if x <= -24.5:
                    ground = 5
                elif x < -4:
                    ground = hit(s.objects["P04"], x, y)
                else:
                    ground = 0
            else:
                ground = 0
            assert 0 < z - ground <= 3, (shot["id"], z, ground)
    pose(s, "QA", 0)
    assert s.camera.data.type == "ORTHO" and not s.camera.data.dof.use_dof
    print(
        "PASS sky, mist, material modes, evidence, perspective key heights and QA",
        region,
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--year", type=int, required=True)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    project = load_project()
    with tempfile.TemporaryDirectory() as tmp:
        for region in REGIONS:
            rows = {o["id"]: o for o in project.scenes[region]["objects"]}
            path = Path(tmp) / (region + ".blend")
            start = time.monotonic()
            info = save(build(region, args.year), path)
            elapsed = time.monotonic() - start
            assert elapsed < 360 and info["triangles"] <= 20_000_000
            assert bpy.ops.wm.open_mainfile(filepath=str(path)) == {"FINISHED"}
            s = bpy.context.scene
            assert manifest(s) == info
            check_geometry(s, region, rows)
            if region == "xiying":
                test_landmarks.check(s, rows)
                test_joints.check(s)
                test_landmarks.check_rejections(s, rows)
                test_composition.check(s, project)
                test_composition.check_limits(s, project)
                test_street.check(s, project)
            if region == "chikan":
                t4_required.release(s)
                test_d_release.negative(s)
                test_chikan.check(s, project)
                test_d_motion.check(s, project)
                chikan_paths.check(s)
            check_views(s, project, region)
            if region == "chikan":
                pose(s, next(q for q in project.film["shots"] if q["id"] == "S07"), 623)
                test_d_layout.negative(s)
            repeat = manifest(build(region, args.year))
            assert repeat == info
            stored = ROOT / "build" / (region + "_manifest.json")
            if stored.exists():
                assert info == json.loads(stored.read_text()), "Rebuild stale " + region
            print(
                "PASS repeat + reload",
                region,
                info["hash"],
                len(info["objects"]),
                info["triangles"],
                round(elapsed, 3),
            )
        changed = build("xiying", args.year, 0.3)
        close(hit(changed.objects["sea"], 750, -60), 0.3)
        assert (
            manifest(changed)["hash"]
            != json.loads((Path(tmp) / "xiying_manifest.json").read_text())["hash"]
        )
        print("PASS tide changes physical mesh and digest")
    test_variants.check(project)
    test_street.check_library(project)
    test_sampan.check(project)
    test_chikan.specimens(project)
    print("PASS T4 RELEASE full regression with approved D", flush=True)


if __name__ == "__main__":
    main()
