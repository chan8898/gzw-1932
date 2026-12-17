"""P1 non-rendering fit test. Copy only S05 rig controls into an empty in-memory scene."""

import json
import sys
from hashlib import sha256
from pathlib import Path

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from gzw.r2_human import COUNT, DERIVATIVE, encode, fit, inputs
from gzw.r2_intake import CAST, sha

R1 = "91d87e552bcd909fa8f20dbc275dda811eff5d76773a02955bc9ea6c3939da65"


def bind(scene, rig, model):
    name = rig.name + ".fit_test"
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(model["vertices"], [], model["faces"])
    mesh.update()
    assert not mesh.validate() and len(mesh.vertices) == COUNT
    uv = mesh.uv_layers.new(name="Source")
    uv.data.foreach_set("uv", np.asarray(model["uv"], dtype=np.float32).ravel())
    obj = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(obj)
    obj.parent = rig
    assert set(model["weights"]) == set(rig.data.bones.keys())
    for k, assignments in model["weights"].items():
        group = obj.vertex_groups.new(name=k)
        for idx, w in assignments:
            group.add([idx], w, "REPLACE")
    assert all(abs(sum(g.weight for g in v.groups) - 1) < 1e-5 for v in mesh.vertices)
    mod = obj.modifiers.new("StreetRig", "ARMATURE")
    mod.object = rig
    mod.use_deform_preserve_volume = True
    return obj


def coordinates(obj):
    v = obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices
    xyz = np.empty((len(v), 3), dtype=np.float32)
    v.foreach_get("co", xyz.ravel())
    assert len(v) == COUNT and np.isfinite(xyz).all()
    return xyz


def disjoint(mesh, points, faces):
    tree = BVHTree.FromPolygons(points.tolist(), faces)
    return [
        (a, b)
        for a, b in tree.overlap(tree)
        if a < b and not mesh[a].intersection(mesh[b])
    ]


def run():
    assert bpy.app.version == (4, 3, 2)
    cache = ROOT / "cache/T7A_R2/sha256"
    raw = encode(fit(inputs(cache)))
    fingerprint = sha256(raw).hexdigest()
    assert fingerprint == DERIVATIVE
    assert (cache / fingerprint).read_bytes() == raw
    model = json.loads(raw)
    path = ROOT / "build/chikan_1932.blend"
    manifest = json.loads(path.with_name("chikan_manifest.json").read_text())
    assert manifest["hash"] == R1
    # Recompute the manifest from the blend, then discard the open scene.
    from gzw_bl.scene import manifest as evaluated

    bpy.ops.wm.open_mainfile(filepath=str(path), use_scripts=False)
    assert evaluated(bpy.context.scene) == manifest
    rig_h = {
        ob["id"]: ob["properties"]["person_h"]
        for ob in manifest["objects"]
        if ob["id"] in CAST
    }
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    with bpy.data.libraries.load(str(path), link=False) as (src, dst):
        assert {o for o in src.objects if o in CAST} == CAST
        dst.objects = sorted(CAST)
    objs = {}
    metrics = {}
    for rig in dst.objects:
        scene.collection.objects.link(rig)
        assert rig.type == "ARMATURE" and rig["shot"] == "S05" and rig["mode"] == "walk"
        assert rig["person_h"] == rig_h[rig.name] and 1.55 <= rig["person_h"] <= 1.72
        objs[rig.name] = bind(scene, rig, model)
        h = np.ptp(np.array(model["vertices"])[:, 2]) * rig.scale.z
        assert abs(h - rig["person_h"]) < 0.001
        metrics[rig.name] = {
            "rest_m": round(float(h), 7),
            "source_height_m": rig["person_h"],
            "poses": [],
        }
    faces = model["faces"]
    sets = [set(f) for f in faces]
    rest = np.asarray(model["vertices"], dtype=np.float32)
    at_rest = disjoint(sets, rest, faces)
    print("REST non-neighbour overlaps", len(at_rest), at_rest[:4], flush=True)
    for frame in [*range(80), 288]:
        scene.frame_set(frame)
        for key, obj in objs.items():
            p = coordinates(obj)
            delta = np.linalg.norm(p - rest, axis=1)
            assert delta.max() > 0.01
            pairs = disjoint(sets, p, faces)
            metrics[key]["poses"].append(
                [
                    frame,
                    sha256(p.tobytes()).hexdigest(),
                    round(float(p[:, 2].min() * obj.parent.scale.z), 6),
                    len(pairs),
                    pairs[:1],
                ]
            )
    for key, obj in objs.items():
        rows = metrics[key]["poses"]
        assert len({t[1] for t in rows}) > 16
        print(
            key,
            "poses",
            len(rows),
            "minZ m",
            min(t[2] for t in rows),
            "maxZ m",
            max(t[2] for t in rows),
            "max self-overlaps",
            max(t[3] for t in rows),
            flush=True,
        )
    log = ROOT / "out/T7A_R2/renew"
    log.mkdir(parents=True, exist_ok=True)
    # Never overwrite a production blend. Check the saved rig/mesh at frame 288.
    from tempfile import TemporaryDirectory

    with TemporaryDirectory(dir=log) as tmp:
        probe = Path(tmp).resolve() / "fit.blend"
        bpy.ops.wm.save_as_mainfile(filepath=str(probe), check_existing=False)
        bpy.ops.wm.open_mainfile(filepath=str(probe), use_scripts=False)
        scene = bpy.context.scene
        scene.frame_set(288)
        objs = {k: scene.objects[k + ".fit_test"] for k in sorted(CAST)}
        for k, obj in objs.items():
            assert (
                sha256(coordinates(obj).tobytes()).hexdigest()
                == metrics[k]["poses"][-1][1]
            )
        print("PASS isolated pose 288 reload x8")
    test = objs["S05.actor0"]
    test.modifiers.clear()
    bpy.context.view_layer.update()
    assert np.array_equal(coordinates(test), rest)
    print("Detached modifier reproduced rest mesh, rejected as unanimated")
    report = {
        "shot": "S05",
        "scope": "P1 fit test only; no wardrobe, no stage or rendering",
        "blender": bpy.app.version_string,
        "reference_manifest": R1,
        "input_blend_sha256": sha(path),
        "derivative": fingerprint,
        "baseline_nonadjacent_intersections": len(at_rest),
        "pose_fields": [
            "frame",
            "evaluated_local_vertex_sha256",
            "min_local_z_m_scaled",
            "nonadjacent_polygon_pairs",
            "example_pair",
        ],
        "actors": metrics,
    }
    (log / "fit.json").write_text(
        json.dumps(report, sort_keys=True, ensure_ascii=False) + "\n"
    )

    assert not at_rest and all(
        not p[3] for v in metrics.values() for p in v["poses"]
    ), "self-intersection"
    assert all(abs(p[2]) < 0.001 for v in metrics.values() for p in v["poses"]), (
        "support plane"
    )

    print("PASS isolated S05 body fit, 8 x 81 poses, no render")


if __name__ == "__main__":
    run()
