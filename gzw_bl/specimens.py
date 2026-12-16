"""Isolated asset turnouts, never added to the historical regions or saved as film shots."""

from math import atan2, degrees, hypot

import bpy

from . import craft, evidence_view, people, sky
from .props import (
    bus_1930s,
    handcart,
    junk,
    oxcart,
    rickshaw,
    sampan,
    signboard_blank,
    steamer,
)
from .scene import digest, manifest
from .units import Site
from .vegetation import banyan, instance, lsystem, palm, shrub, stock, terminalia

# lateral camera distance, forward offset, target height, view width
PLATES = {
    "Pull": (7.6, 2.9, 1, 4.85),
    "Walk": (7.3, 3.6, 0.89, 3.86),
    "Carry": (7.8, 2.6, 0.91, 3.97),
    "Uniform": (3.6, 7.6, 0.88, 4.3),
    "Handcart": (6.2, 3.5, 0.78, 4.6),
    "Ox": (10, 4, 1, 7.42),
    "S04a": (18, 7, 1.34, 8.75),
    "Sampan": (9, 4, 0.68, 7.9),
    "Junk": (24, 7, 5.3, 22),
    "Steamer": (106, 30, 7.5, 84),
    "Terminalia": (18, 7, 6.12, 25.2),
    "Banyan": (22, 8, 6.35, 26.3),
    "Garden": (14, 6, 3.7, 16.7),
}
MOTION = ("Pull", "Walk", "Carry")


def make(project, name):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    region = {
        "Handcart": "chikan",
        "Carry": "chikan",
        "S04a": "xichi_road",
        "Ox": "xichi_road",
    }.get(name, "xiying")
    site = Site(project, region)
    s = site.scene
    s["year"] = 1932
    s["region"] = region
    s["data_hash"] = digest(["QA only", name, site.common, site.records])
    s.render.engine = "CYCLES"
    s.cycles.device = "CPU"
    s.cycles.seed = site.common["global_seed"]
    s.cycles.use_denoising = False
    s.cycles.use_adaptive_sampling = False
    s.render.fps = 24
    s.render.resolution_percentage = 100
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = "AgX - Medium High Contrast"
    sky.build(site)
    craft.library()
    evidence_view.library()
    # Use the region datum only to level the diagnostic camera.
    x, y, h, width = PLATES[name]
    z = 0
    surface = craft.Model(site, next(iter(site.records)), "Stand")
    surface("khaki" if name in ("Steamer", "Sampan", "Junk") else "linen").box(
        -200, 200, -200, 200, -0.1, 0
    )
    plane = surface.emit()[0]
    if region == "xiying" and x >= 16:
        plane.name = "sea"
        plane["tide"] = 0.0

    def actor(key, role, mode, offset, v, index=1):
        rig = people.build(site, key, name + "." + role, role, mode, name, v, index)
        rig.rotation_euler.z = 0
        for t in [0, 3]:
            rig.location = (0, offset + t * v, 0)
            rig.keyframe_insert("location", frame=t * 24)
        craft.linear(rig)
        return rig

    if name in ("Terminalia", "Garden", "Banyan"):
        lsystem.bake()

        def plant(module, key, pos, height):
            m = craft.Model(site, key, key)
            rng = site.rng(name + key)
            if module == banyan:
                module.build(m, rng, height, 14, wall=-2.15)
                wall = craft.Model(site, "B01w", "TestWall")
                wall("linen").box(-4, 4, -2.4, -2.15, 0, 2.38)
                wall.emit()
            else:
                module.build(m, rng, height)
            parts = instance(site, stock(site, m), key)
            for o in parts:
                o.location.y = pos

        if name == "Garden":
            plant(palm, "palm_B01", 0, 7.5)
            plant(shrub, "B05f", 2, 1)
        elif name == "Banyan":
            plant(banyan, "T_B01", 0, 13)
        else:
            plant(terminalia, "T_xy", 0, 12)
    elif name == "Walk":
        actor("people_xy", "resident", "walk", -0.33, 1.1, 2)
    elif name == "Carry":
        actor("people_ck", "porter", "carry", -0.28, 0.99)
    elif name == "Uniform":
        actor("people_xy", "patrol", "stand", 0, 0)
        for i, (mode, dx) in enumerate([("squat", 1.14), ("stand", -1.12)]):
            a = people.build(site, "people_xy", name + str(i), "resident", mode, name, 0, i + 1)
            a.location.x = dx
            a.rotation_euler.z = -0.5
    elif name == "Sampan":
        sampan.build(site, "vendors", "Skiff", name)
    elif name == "Junk":
        junk.build(site, "junk_1", "Batten")
    elif name == "Steamer":
        steamer.build(site, "steamer_1", "Coastal")
    else:
        fn, key, offset, v = {
            "Pull": (rickshaw, "rick_xy", -1.14, 1.22),
            "Handcart": (handcart, "ck_handcart", 0.21, 1),
            "Ox": (oxcart, "ox", -1.67, 0.9),
            "S04a": (bus_1930s, "bus", 0, 5),
        }[name]
        body = fn.build(site, key, name, v, 3, name)
        if name == "Handcart":
            stand = craft.Model(site, "ck_signboard_blank", "Support")
            for pos in (-0.88, 0.58):
                stand("teak").box(-1.74, -1.636, pos, pos + 0.078, 0, 1.58)
            stand.emit()
            for o in signboard_blank.build(site, "ck_signboard_blank", "Blank"):
                o.location = (-1.586, -0.15, 1.34)
        if name == "Pull":
            actor("people_xy", "puller", "pull", offset + 1.94, v)
        for t in (0, 3):
            body.location = (0, offset + t * v, 0)
            body.keyframe_insert("location", frame=t * 24)
        craft.linear(body)
    cam = bpy.data.cameras.new("QA")
    cam.clip_end = 500
    s.camera = bpy.data.objects.new("QA", cam)
    s.collection.objects.link(s.camera)
    dist = hypot(x, y)
    eye = 1.23 if name in MOTION else 2.56
    if region == "xiying" and x < 16:
        z = 3
    keys = [
        {
            "t": t,
            "loc": [x, y, eye - z],
            "heading_deg": degrees(atan2(-x, -y)) % 360,
            "pitch_deg": degrees(atan2(h - eye, dist)),
        }
        for t in (0, 3)
    ]
    shot = {
        "id": name,
        "camera": {
            "keys": keys,
            "lens_mm": dist * 36 / width,
            "shift_y": 0,
            "focus_m": dist,
            "f_stop": 8,
        },
    }
    s.frame_set(0)
    s["manifest_hash"] = manifest(s)["hash"]
    return s, shot
