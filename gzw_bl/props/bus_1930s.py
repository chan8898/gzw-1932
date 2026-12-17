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
    from math import cos, pi, sin

    from ..buildings.architecture import prism

    prism(
        body,
        [(1.044 * cos(j * pi / 32), 2.4 + 0.215 * sin(j * pi / 32)) for j in range(33)],
        -2.9,
        1.73,
    )
    for j in range(17):
        x = (j - 8) * 0.059
        body.tube((x, 2.921, 0.738), (x, 2.921, 1.346), 0.012)
    dark.tube((-1, 2.931, 0.614), (1, 2.931, 0.614), 0.053)
    for sign in (-1, 1):
        body.tube((sign, -2.82, 1.41), (sign, 1.68, 1.41), 0.031)
        body.tube((sign, -1.07, 0.44), (sign, 1.23, 0.44), 0.062)
    for s in (-1, 1):
        m("linen").tube((s * 0.76, 2.51, 1.15), (s * 0.76, 2.72, 1.15), 0.113)
        for y in (-1.86, 1.99):
            for j in range(24):

                def hood(x, k, y=y):
                    a = 0.35 + (pi - 0.7) * k / 24
                    return (x, y + 0.636 * cos(a), 0.48 + 0.636 * sin(a))

                body.quad(
                    hood(s * 0.835, j),
                    hood(s * 1.183, j),
                    hood(s * 1.183, j + 1),
                    hood(s * 0.835, j + 1),
                )
    return chassis(
        m, [(1.035, -1.86, 0.96), (0.94, 1.99, 0.96)], speed, seconds, shot, True
    )
