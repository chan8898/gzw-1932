from math import sin, tau

from ..craft import Model, linear
from ..people import build as person


def hull(mesh, length, beam, depth):
    rings = []
    for f, w in [(-0.5, 0.48), (-0.39, 0.88), (-0.2, 1), (0.21, 1), (0.39, 0.74), (0.5, 0.028)]:
        r = beam * w / 2
        z = depth * (0.46 + 1.24 * f * f)
        rings.append(
            [
                (x * r, f * length, h)
                for x, h in [
                    (-1, z),
                    (-0.92, 0),
                    (-0.58, -depth * 0.38),
                    (0.58, -depth * 0.38),
                    (0.92, 0),
                    (1, z),
                    (0.86, z),
                    (0.66, 0.073),
                    (-0.66, 0.073),
                    (-0.86, z),
                ]
            ]
        )
    mesh.rings(rings[::-1])


def build(site, key, name, shot, length=6):
    if not 5 <= length <= 7:
        raise ValueError(length)
    m = Model(site, key, name)
    hull(m("teak"), length, 1.46, 0.66)
    for y in (-1.8, -0.63, 0.66, 1.83):
        m("cane").box(-0.59, 0.59, y - 0.122, y + 0.122, 0.255, 0.31)
    boat = m.emit(shot=shot)[0]
    for o in site.scene.objects:
        if o.name == name + ".cane":
            o.parent = boat
    rower = person(site, key, name + ".rower", "resident", "row", shot, variant=1)
    rower.parent = boat
    rower.location = (0, -1.8, 0.06)
    for side in (-1, 1):
        paddle = Model(site, key, name + ".oar" + str(side))
        paddle("teak").tube((-0.53 * side, 0, 0.37), (side * 1.5, 0, -0.48), 0.034)
        paddle("teak").tube((side * 1.13, 0, -0.32), (side * 1.58, 0, -0.53), 0.094)
        o = paddle.emit(shot=shot)[0]
        o.parent = boat
        o.location = (side * 0.72, -1.33, 0.389)
        for i in range(25):
            phase = tau * i / 24
            o.rotation_euler = (0, side * 0.135 * sin(phase), side * 0.46 * sin(phase + 1.57))
            o.keyframe_insert("rotation_euler", frame=i * 2 / site.common["people"]["gait_hz"])
        linear(o, True)
    return boat
