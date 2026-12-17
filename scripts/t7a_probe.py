"""Offline audit of actual .blend assets against a rebuilt, separate T6 checkout."""

import sys
import time
from collections import Counter
from hashlib import sha256
from math import hypot, tau
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from gzw.farm import read, write
from gzw.model import load_project
from gzw.t7a_review import continuity, inventory, surface
from gzw_bl import evidence_view
from gzw_bl.scene import manifest
from gzw_bl.surfaces import FINISH
from gzw_bl.take import take

# Frame numbers include both HD subranges. Adjacent segments are never synthesized.
START = {"S01a": 72, "S02": 330, "S05": 240, "S07": 192}
ROADS = {
    "S02": ("R01", "R02", "land_xy"),
    "S05": ("R05", "R05.flags", "R05.covers", "R05.shoulders"),
    "S07": ("R06", "R06.walks", "lower"),
}


def rejected(label, fn):
    try:
        fn()
    except ValueError as problem:
        print("REJECT", label, str(problem)[:100], flush=True)
        return
    raise AssertionError(label)


def pbr(mat):
    bs = mat.node_tree.nodes["Principled BSDF"]
    if (
        mat.get("grade_micro") != "U"
        or mat["relief_m"] <= 0
        or not bs.outputs[0].is_linked
    ):
        raise ValueError("unverified surface")
    surface(mat.name, {s.name for s in bs.inputs if s.is_linked})


def profile(scene, old, now):
    meshes = [o for o in scene.objects if o.type == "MESH"]
    shared = Counter(o.data for o in meshes)
    mats = {o.active_material for o in meshes}
    images = {
        n.image
        for m in mats
        for n in m.node_tree.nodes
        if n.type == "TEX_IMAGE" and n.image
    }
    tested = []
    for mat in mats:
        if mat.name[6:] in FINISH:
            pbr(mat)
            tested.append(mat.name)
    assert len(tested) > 7
    return dict(
        inventory(old, now),
        manifest=now["hash"],
        baseline=old["hash"],
        triangles_including_instances=now["triangles"],
        mesh_objects=len(meshes),
        unique_meshes=len(shared),
        linked_copies=len(meshes) - len(shared),
        unique_triangles=sum(len(d.loop_triangles) for d in shared),
        trial_materials=len(mats),
        shader_nodes=sum(len(m.node_tree.nodes) for m in mats),
        tested=sorted(tested),
        image_count=len(images),
        image_texels=sum(i.size[0] * i.size[1] for i in images),
        unpacked_texture_bytes_estimate=sum(
            i.size[0] * i.size[1] * i.channels * (4 if i.is_float else 1)
            for i in images
        ),
    )


def support(scene, name):
    road = scene.objects[name]
    return BVHTree.FromPolygons(
        [road.matrix_world @ v.co for v in road.data.vertices],
        [p.vertices[:] for p in road.data.polygons],
    )


def measure(actors, frame, roads, previous, contact):
    for rig in actors:
        if rig["mode"] not in ("walk", "pull", "carry"):
            continue
        u = (frame * rig["hz"] / 48 + rig["phase"] / tau) % 1
        sign = "-1" if u < 0.5 else "1"
        bone = rig.pose.bones["foot" + sign]
        foot = rig.matrix_world @ bone.matrix @ Vector((0, -0.05, -0.045))
        prev = previous.get(rig.name)
        previous[rig.name] = (frame, sign, foot)
        if prev and prev[0] == frame - 1 and prev[1] == sign:
            contact["slip"].append((foot.xy - prev[2].xy).length)

        # Keep the central seam measurement as well as the planted footprint.
        def ground_gap(point):
            origin = point + Vector((0, 0, 0.25))
            hits = [r.ray_cast(origin, Vector((0, 0, -1)), 0.5)[0] for r in roads]
            heights = [v.z for v in hits if v is not None]
            return point.z - max(heights) if heights else None

        sole = rig.matrix_world @ bone.matrix
        probes = [
            ground_gap(sole @ Vector((x, -0.05, z)))
            for x, z in ((-0.045, -0.045), (0.045, -0.045), (0, -0.158), (0, 0.069))
        ]
        footprint = [v for v in probes if v is not None]
        gap = ground_gap(foot)
        if gap is not None and len(footprint) == 4:
            contact["gap"].append(gap)
            contact["footprint"].append(min(gap, *footprint))
        else:
            contact["miss"].append([frame, rig.name])


def view(scene, shot, record):
    tag = shot["id"]
    roads = [support(scene, k) for k in ROADS.get(tag, ())]
    actors = [o for o in scene.objects if o.type == "ARMATURE" and o.get("shot") == tag]
    previous = {}
    contact = {"gap": [], "slip": [], "miss": [], "footprint": []}
    frames = {}
    start = time.monotonic()
    meshes = [o for o in scene.objects if o.type == "MESH"]
    trusted = {
        o.name: (o.data, o.active_material, o["form"], o["location_grade"])
        for o in meshes
    }
    digest = {o["id"]: o["geometry"] for o in record["objects"] if o["type"] == "MESH"}

    def visible():
        return {
            o.name: (o.data, o.active_material, o["form"], o["location_grade"])
            for o in meshes
            if not o.hide_render and o.visible_camera and not o.hide_viewport
        }

    indices = sorted(
        {
            0,
            shot["duration_s"] * 12,
            shot["duration_s"] * 24 - 1,
            *range(START[tag], START[tag] + 72),
        }
    )
    for f in indices:
        take(scene, shot, f)
        x, y, _ = scene.camera.location
        seen = visible()
        # Require all nearby components, even for the far side of each building.
        # More distant objects may be conservatively culled by the camera.
        for obj in meshes:
            if "shot" in obj and (obj["shot"] == tag) != (obj.name in seen):
                raise ValueError(("actor", obj.name, f))
            if "lod_center" in obj:
                a, b = obj["lod_center"]
                if (
                    hypot(a - x, b - y) < 110
                    and obj["detail"] >= 2
                    and obj.name not in seen
                ):
                    raise ValueError(("near building", obj.name, f))
            if not obj.hide_render and obj.name not in seen:
                raise ValueError(("camera visibility disabled", obj.name, f))
            if (
                (
                    (tag == "S05" and obj.get("source_id") == "SH")
                    or (tag == "S01a" and obj.get("source_id") == "steamer_1")
                )
                and "lod_center" not in obj
                and obj.name not in seen
            ):
                raise ValueError(("street or hull hidden", obj.name, f))
        expected = {k: trusted[k] for k in seen}
        continuity({f: expected}, {f: seen})
        if not all(
            any(o.get("actor") == a.name and o.name in seen for o in meshes)
            for a in actors
        ):
            raise ValueError(("missing wardrobe", tag, f))
        if f == START[tag] + 7:
            # Inject after culling so a later call to select() cannot undo the test.
            name = next(
                o.name
                for o in meshes
                if o.name in seen
                and o["source_id"] in ("B01", "B08", "SH", "steamer_1")
            )
            target = scene.objects[name]
            target.hide_render = True
            rejected(
                tag + " hidden " + name,
                lambda f=f, expected=expected: continuity(
                    {f: expected}, {f: visible()}
                ),
            )
            target.hide_render = False
            src = target.data
            target.data = bpy.data.meshes.new("empty substitute")
            rejected(
                tag + " frame-only substitution",
                lambda f=f, expected=expected: continuity(
                    {f: expected}, {f: visible()}
                ),
            )
            temp = target.data
            target.data = src
            bpy.data.meshes.remove(temp)
        measure(actors, f, roads, previous, contact)
        payload = sorted((k, digest[k], v[1].name) for k, v in seen.items())
        frames[f] = [len(seen), sha256(repr(payload).encode()).hexdigest()]
        if f in (0, START[tag] + 1):
            print(
                "PROBE",
                tag,
                f,
                len(seen),
                round(time.monotonic() - start, 3),
                flush=True,
            )
    if contact["miss"]:
        raise ValueError(("missing road/terrain", contact["miss"][:5]))
    metrics = {
        "frames": frames,
        "cast": sorted(a.name for a in actors),
        "road_probe_misses": contact["miss"],
    }
    for kind in ("slip", "gap", "footprint"):
        v = contact[kind]
        if v:
            metrics[kind + "_m"] = {
                "n": len(v),
                "min": min(v),
                "max": max(v),
                "absolute_p95": sorted(map(abs, v))[int(len(v) * 0.95)],
            }
    print(
        "MEASURE",
        tag,
        {k: v for k, v in metrics.items() if k not in ("frames", "road_probe_misses")},
        len(contact["miss"]),
        flush=True,
    )
    return metrics


def run():
    project = load_project()
    for r in ("xichi_road", "xiying", "chikan"):
        bpy.ops.wm.open_mainfile(filepath=str(ROOT / f"build/{r}_1932.blend"))
        scene = bpy.context.scene
        base = read(ROOT / f"out/T7A/stock/build/{r}_manifest.json")
        new = manifest(scene)
        assert new == read(ROOT / f"build/{r}_manifest.json")
        evidence_view.apply(scene, "trial")
        result = profile(scene, base, new)
        print("PROFILE", r, result["tested"], flush=True)
        result["shots"] = {}
        for q in project.film["shots"]:
            if q["region"] == r and q["id"] in START:
                result["shots"][q["id"]] = view(scene, q, new)
        material = bpy.data.materials[result["tested"][0]]
        normal = material.node_tree.nodes["Principled BSDF"].inputs["Normal"]
        material.node_tree.links.remove(normal.links[0])
        rejected("unlinked PBR normal", lambda material=material: pbr(material))
        write(ROOT / f"out/T7A/audit-{r}.json", result)
    print("PASS audited assets, per-frame continuity and negative injections")


if __name__ == "__main__":
    run()
