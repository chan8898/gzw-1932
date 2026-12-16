"""Render-time motion, distinct from the archived survey poses."""

from math import radians

import bpy
from mathutils import Euler

from gzw.camera import sample

from .scene import cull


def take(scene, shot, frame):
    name = shot["id"]
    scene["active_shot"] = "S07" if name == "S06" else name
    scene.frame_set(max(0, frame - 942) if name == "S06" else frame)
    cam = scene.camera
    (x, y, z), yaw, pitch, roll, shift, focus, stop, lens = sample(shot, frame)
    if scene["region"] == "xiying":
        z += 3 + min(1, max(0, -x / 600)) if x < 16 else scene.objects["sea"]["tide"]
    cam.location = (x, y, z)
    rot = Euler((radians(90 + pitch), 0, radians(-yaw)))
    rot.rotate_axis("Z", radians(roll))
    cam.rotation_euler = rot
    cam.data.type = "PERSP"
    cam.data.lens = lens
    cam.data.shift_y = shift
    cam.data.dof.use_dof = True
    cam.data.dof.focus_distance = focus
    cam.data.dof.aperture_fstop = stop
    bpy.context.view_layer.update()
    cull(scene)
