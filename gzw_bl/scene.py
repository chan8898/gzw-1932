"""Region construction, film and diagnostic cameras and canonical geometry digests."""

import hashlib
import itertools
import json
from math import radians
from pathlib import Path

import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

from gzw.model import load_project
from gzw.validate import validate

from . import (
    evidence_view,
    instancing,
    lod1_block,
    materials,
    roads,
    sky,
    terrain,
    water,
)
from .units import Site

VIEWS = {"xiying": "S02", "xichi_road": "S04a", "chikan": "S05"}
# Direction from the target to the QA camera, and orthographic width in metres.
OVERVIEWS = {
    "xiying": ((-284, 37, 0), (0.22, -1, 1.13), 885),
    "chikan": ((83, 0, 0), (1, -0.21, 1.48), 632),
    "xichi_road": ((0, 0, 0), (1, -0.22, 1.2), 693),
}


def digest(payload):
    return hashlib.sha256(
        json.dumps(
            payload, sort_keys=True, allow_nan=False, separators=(",", ":")
        ).encode()
    ).hexdigest()


def object_record(obj):
    row = {
        "id": obj.name,
        "type": obj.type,
        "matrix": [list(r) for r in obj.matrix_world],
        "triangles": 0,
        "properties": {
            k: value.to_list() if hasattr(value, "to_list") else value
            for k, value in obj.items()
        },
    }
    if obj.parent:
        row["parent"] = [obj.parent.name, obj.parent_bone]
    if obj.animation_data and obj.animation_data.action:
        row["animation"] = digest(
            [
                [
                    f.data_path,
                    f.array_index,
                    [[*p.co, p.interpolation] for p in f.keyframe_points],
                    [m.type for m in f.modifiers],
                ]
                for f in obj.animation_data.action.fcurves
            ]
        )
    if obj.type == "ARMATURE":
        row["skeleton"] = [
            [
                b.name,
                list(b.head_local),
                list(b.tail_local),
                b.parent.name if b.parent else None,
            ]
            for b in obj.data.bones
        ]
    if obj.type == "MESH":
        mesh = obj.data
        mesh.calc_loop_triangles()
        row["triangles"] = len(mesh.loop_triangles)
        for m in obj.modifiers:
            assert m.type == "ARRAY"
            row["repeat"] = [m.count, list(m.constant_offset_displace)]
            row["triangles"] *= m.count
        a = np.empty(len(mesh.vertices) * 3, dtype="<f4")
        b = np.empty(len(mesh.loop_triangles) * 3, dtype="<i4")
        mesh.vertices.foreach_get("co", a)
        mesh.loop_triangles.foreach_get("vertices", b)
        row["geometry"] = hashlib.sha256(a.tobytes() + b.tobytes()).hexdigest()
        bounds = np.array([obj.matrix_world @ Vector(v) for v in obj.bound_box])
        row["bbox"] = [bounds.min(axis=0).tolist(), bounds.max(axis=0).tolist()]
        row["material"] = mesh.materials[0].name
    else:
        row["bbox"] = [list(obj.location)] * 2
        row["settings"] = {
            k: getattr(obj.data, k)
            for k in ("lens", "shift_y", "angle", "energy")
            if hasattr(obj.data, k)
        }
    row["hash"] = digest(row)
    return row


def manifest(scene):
    bpy.context.view_layer.update()
    objects = [
        object_record(obj) for obj in sorted(scene.objects, key=lambda obj: obj.name)
    ]
    body = {
        "region": scene["region"],
        "year": scene["year"],
        "seed": scene.cycles.seed,
        "blender": bpy.app.version_string,
        "data_hash": scene["data_hash"],
        "objects": objects,
        "triangles": sum(o["triangles"] for o in objects),
    }
    body["hash"] = digest(body)
    return body


def pose(scene, shot, frame):
    scene.frame_set(frame)
    scene["active_shot"] = shot["id"] if shot != "QA" else "QA"
    cam = scene.camera
    region = scene["region"]
    if shot == "QA":
        target, look, width = OVERVIEWS[region]
        cam.data.type = "ORTHO"
        cam.data.dof.use_dof = False
        cam.data.ortho_scale = width
        cam.data.shift_y = 0
        cam.location = Vector(target) + Vector(look) * 950
        cam.rotation_euler = (-Vector(look)).to_track_quat("-Z", "Y").to_euler()
    else:
        spec = shot["camera"]
        t = frame / scene.render.fps
        keys = spec["keys"]
        a, b = next(
            (a, b) for a, b in itertools.pairwise(keys) if a["t"] <= t <= b["t"]
        )
        f = (t - a["t"]) / (b["t"] - a["t"])
        x, y, z = Vector(a["loc"]).lerp(Vector(b["loc"]), f)
        yaw = a["heading_deg"] + f * (
            (b["heading_deg"] - a["heading_deg"] + 180) % 360 - 180
        )
        pitch = a["pitch_deg"] + f * (b["pitch_deg"] - a["pitch_deg"])
        cam.data.type = "PERSP"
        cam.data.lens = spec["lens_mm"]
        cam.data.shift_y = spec["shift_y"]
        cam.data.dof.aperture_fstop = spec["f_stop"]
        cam.data.dof.focus_distance = spec.get("focus_m", 15)
        cam.data.dof.use_dof = True
        if region == "xiying":
            if x < 16:
                z += 3 + min(1, max(0, -x / 600))
            else:
                z += scene.objects["sea"]["tide"]
        if region == "chikan":
            if x <= -24.5:
                z += 5
            elif shot["id"] == "S06" and x < -4:
                z += sum(
                    5 / 36
                    for i in range(1, 37)
                    if x < -4 - 20.5 * (i - 1 + (i > 18)) / 37
                )
        cam.location = (x, y, z)
        cam.rotation_euler = (radians(90 + pitch), 0, radians(-yaw))
    bpy.context.view_layer.update()
    cull(scene)


def cull(scene):
    cam = scene.camera
    instancing.select(scene)
    # Conservative AABB/frustum rejection. Never discard intersecting or near geometry.
    for obj in scene.objects:
        if obj.type != "MESH":
            continue
        if obj.hide_render:
            continue
        corners = [obj.matrix_world @ Vector(v) for v in obj.bound_box]
        nearest = Vector(
            [
                max(min(axis) - c, 0, c - max(axis))
                for axis, c in zip(zip(*corners), cam.location)
            ]
        )
        if nearest.length <= 150:
            continue
        ndc = [world_to_camera_view(scene, cam, pt) for pt in corners]
        if max(p.z for p in ndc) < 0 or (
            min(p.z for p in ndc) > 0
            and any(max(axis) < 0 or min(axis) > 1 for axis in list(zip(*ndc))[:2])
        ):
            obj.hide_render = True


def input_hash(project, region):
    records = {row["id"]: row for row in project.scenes[region]["objects"]}
    payload = [project.common, records, project.film]
    if region == "chikan":
        payload.append(project.layout)
    return digest(payload)


def build(region, year=1932, tide=None):
    if bpy.app.version != (4, 3, 2):
        raise RuntimeError("Requires Blender 4.3.2")
    project = load_project()
    errors = validate(project, year)
    if errors:
        raise ValueError(errors)
    if tide is not None and (region != "xiying" or not np.isfinite(tide)):
        raise ValueError("tide is a finite Xiying parameter")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    site = Site(project, region)
    s = site.scene
    s["region"], s["year"] = region, year
    s["data_hash"] = input_hash(project, region)
    s.unit_settings.system = "METRIC"
    s.unit_settings.scale_length = 1
    s.render.engine = "CYCLES"
    s.cycles.device = "CPU"
    s.cycles.samples = project.film["render_presets"]["preview"]["spp"]
    s.cycles.use_denoising = False
    s.cycles.use_adaptive_sampling = False
    s.cycles.seed = site.common["global_seed"]
    s.render.fps = project.film["fps"]
    s.render.resolution_x, s.render.resolution_y = project.film["render_presets"][
        "preview"
    ]["size"]
    s.render.resolution_percentage = 100
    s.view_settings.view_transform = "AgX"
    s.display_settings.display_device = "sRGB"
    s.view_settings.look = "AgX - Medium High Contrast"
    materials.library(site.common)
    evidence_view.library()
    sky.build(site)
    trenches = roads.build(site)
    terrain.build(site, trenches)
    water.build(site, tide)
    if region == "chikan":
        from . import chikan

        chikan.build(site, project)
    else:
        lod1_block.build(site)
    if region == "xiying":
        from . import craft, vegetation
        from .props import pole

        craft.library()
        vegetation.build(site)
        pole.build(site)
        from . import crowd

        crowd.build(site, project)
        from .journey import harbour

        harbour(site)
        s.frame_start = 0
        s.frame_end = 575
    if region == "xichi_road":
        from .journey import rural

        rural(site)
    from . import surfaces

    surfaces.apply()
    data = bpy.data.cameras.new("Survey")
    data.clip_end = 5000
    s.camera = bpy.data.objects.new("Survey", data)
    s.collection.objects.link(s.camera)
    shot = next(q for q in project.film["shots"] if q["id"] == VIEWS[region])
    pose(s, shot, {"S02": 575, "S05": 288, "S04a": 0}[shot["id"]])
    for key, o in site.records.items():
        unknown = [name for name, grade in o["evidence"].items() if grade == "U"]
        if unknown or o["uncertain_params"]:
            print("U", key, unknown, {k: o["params"][k] for k in o["uncertain_params"]})
    return s


def save(scene, output):
    path = Path(output).resolve()
    path.parent.mkdir(parents=True, exist_ok=True)
    info = manifest(scene)
    scene["manifest_hash"] = info["hash"]
    if bpy.ops.wm.save_as_mainfile(filepath=str(path)) != {"FINISHED"}:
        raise RuntimeError(path)
    path.with_name(scene["region"] + "_manifest.json").write_text(
        json.dumps(info, sort_keys=True, indent=2) + "\n"
    )
    return info
