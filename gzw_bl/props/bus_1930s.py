from ..craft import Model
from . import chassis


def build(site, key, name, speed, seconds, shot):
    if (
        site.region != "xichi_road"
        or shot != "S04a"
        or any(o.get("vehicle") == "bus_1930s" for o in site.scene.objects)
    ):
        raise ValueError("H20")
    site.scene.render.use_motion_blur = True
    site.scene.render.motion_blur_shutter = 0.5
    m = Model(site, key, name)
    dark = m("iron")
    dark.box(-0.89, 0.89, -2.8, 2.35, 0.42, 0.72)
    body = m("khaki")
    body.box(-1, 1, -2.84, 1.69, 0.72, 1.49)
    body.box(-0.62, 0.62, 1.69, 2.89, 0.68, 1.4)
    dark.box(-0.54, 0.54, 2.88, 2.91, 0.72, 1.36)
    dark.box(-0.966, 0.966, -2.81, 1.65, 1.49, 2.41)
    for i in range(8):
        y = i * 0.64 - 2.84
        body.box(-1, 1, y, y + 0.069, 1.47, 2.42)
    body.box(-0.036, 0.036, 1.64, 1.685, 1.45, 2.42)
    body.box(-1.044, 1.044, -2.9, 1.73, 2.4, 2.55)
    for s in (-1, 1):
        m("linen").tube((s * 0.76, 2.51, 1.15), (s * 0.76, 2.72, 1.15), 0.113)
        for y in (-1.86, 1.99):
            body.box(s * 1.02 - 0.19, s * 1.02 + 0.19, y - 0.66, y + 0.66, 1.004, 1.08)
    return chassis(m, [(1.035, -1.86, 0.96), (0.94, 1.99, 0.96)], speed, seconds, shot, True)
