"""Camera-distance LOD selection shared by every view of a given building."""

from math import hypot


def select(scene):
    x, y, _ = scene.camera.location
    for obj in scene.objects:
        if obj.type != "MESH":
            continue
        if "shot" in obj:
            obj.hide_render = obj["shot"] != scene.get("active_shot")
            continue
        if "lod_center" not in obj:
            obj.hide_render = False
            continue
        a, b = obj["lod_center"]
        d = hypot(x - a, y - b)
        level = 3 if d < 110 else 2 if d < 180 else 1
        detail = obj["detail"]
        obj.hide_render = level != 1 if detail == 1 else level < detail
