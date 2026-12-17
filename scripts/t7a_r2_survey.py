"""Inspect the locked R1 blend without rendering, editing it on disk, or using R2 assets."""

import json
import sys
from collections import Counter
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from gzw.model import load_project
from gzw.seeds import rng_for
from gzw_bl import evidence_view
from gzw_bl.scene import manifest
from gzw_bl.take import take

R1 = "91d87e552bcd909fa8f20dbc275dda811eff5d76773a02955bc9ea6c3939da65"


def hits(scene):
    # Survey only. No transparency, shutter integration or anti-aliasing. Not G1.
    for ob in scene.objects:
        if ob.type == "MESH":
            ob.hide_set(ob.hide_render)
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    cam = scene.camera
    _tr, br, bl, tl = cam.data.view_frame(scene=scene)
    counts = Counter()
    for y in range(54):
        for x in range(96):
            p = bl + (br - bl) * ((x + 0.5) / 96) + (tl - bl) * ((y + 0.5) / 54)
            direction = (cam.matrix_world.to_3x3() @ p).normalized()
            visible, _, _, _, ob, _ = scene.ray_cast(
                graph, cam.location, direction, distance=cam.data.clip_end
            )
            if visible:
                assert not ob.hide_render, ob.name
                counts[ob.name] += 1
            else:
                counts["sky_or_miss"] += 1
    for ob in scene.objects:
        if ob.type == "MESH":
            ob.hide_set(False)
    return counts


def survey():
    scene = bpy.context.scene
    snapshot = manifest(scene)
    assert snapshot["hash"] == R1
    q = next(q for q in load_project().film["shots"] if q["id"] == "S05")
    assert q["duration_s"] == 24
    evidence_view.apply(scene, "trial")
    scene.render.resolution_x, scene.render.resolution_y = 1920, 1080
    rigs = sorted(
        o.name
        for o in scene.objects
        if o.type == "ARMATURE" and o.name.startswith("S05.")
    )
    assert rigs == [f"S05.actor{i}" for i in range(8)]
    meshes = {
        o.name: o.active_material.name
        for o in scene.objects
        if o.type == "MESH" and o.name.startswith(("SH.", "S05.", "R05"))
    }
    trace = []
    for frame in range(576):
        take(scene, q, frame)
        cam = scene.camera
        distances = {}
        for key in rigs:
            actor = scene.objects[key]
            point = actor.matrix_world.translation
            assert any(
                not m.hide_render for m in actor.children_recursive if m.type == "MESH"
            )
            x, y, z = world_to_camera_view(scene, cam, point + Vector((0, 1e-6, 0.85)))
            if 0 <= x <= 1 and 0 <= y <= 1 and z > 0:
                distances[key] = round((point - cam.location).length, 5)
        trace.append([frame, round(cam.location.y, 6), distances])
    # Before inspecting images: nearest decile by in-frame rig origin, then mid-travel and turn.
    near = sorted(
        (min(d.values()), f) for f, _, d in trace if d and 0 < f < 528 and f != 288
    )[:52]
    rng = rng_for("S05.R2.pressure", 1932)
    chosen = [rng.choice(near)[1]]
    chosen += [
        rng.choice([i for i in range(a, b) if i not in chosen])
        for a, b in ((312, 504), (534, 555))
    ]
    views = {}
    for f in [0, 288, 575] + chosen:
        take(scene, q, f)
        counts = hits(scene)
        views[f] = {"objects": counts, "materials": Counter()}
        for name, count in counts.items():
            mat = (
                scene.objects[name].active_material.name
                if name in scene.objects
                else name
            )
            views[f]["materials"][mat] += count
        print("survey", f, views[f]["materials"], flush=True)
    path = ROOT / "out/T7A_R2/survey.json"
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_text(
        json.dumps(
            {
                "r1_manifest": R1,
                "rigs": rigs,
                "surface_bindings": meshes,
                "pressure": chosen,
                "grid": [96, 54],
                "views": views,
                "frame_y_in_frustum_origin_distance_m": trace,
            },
            sort_keys=True,
            ensure_ascii=False,
        )
        + "\n"
    )
    print("PASS R1 survey", chosen, min(near), path)


survey()
