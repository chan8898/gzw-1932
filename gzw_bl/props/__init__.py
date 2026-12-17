"""All wheeled vehicles share the same signed no-slip convention."""

from math import cos, sin, tau

from gzw.motion import roll

from ..craft import Model, linear


def wheel(site, key, name, x, y, diameter, distance, frames, solid=False):
    m = Model(site, key, name)
    r = diameter / 2
    wood = m("teak")
    wood.tube((-0.11, 0, 0), (0.11, 0, 0), 0.074, n=12)
    for side in (-1, 1):
        for a, b, flange in (
            (0.05, 0.082, 0.119),
            (0.082, 0.107, 0.092),
            (0.107, 0.128, 0.047),
        ):
            m("iron").tube((side * a, 0, 0), (side * b, 0, 0), flange, n=24)
        for j in range(6):
            dy, dz = 0.092 * cos(j * tau / 6), 0.092 * sin(j * tau / 6)
            wood.tube((side * 0.08, dy, dz), (side * 0.094, dy, dz), 0.008, n=6)
    if solid and diameter < 1:
        m("iron").tube((-0.09, 0, 0), (0.09, 0, 0), r - 0.02, n=36)
        wood.tube((-0.096, 0, 0), (0.096, 0, 0), r * 0.58, n=18)
    elif solid:
        wood.tube((-0.068, 0, 0), (0.068, 0, 0), r - 0.021, n=32)
        for i in range(-3, 4):
            z = i * r * 0.23
            span = ((r - 0.025) ** 2 - z * z) ** 0.5
            for side in (-1, 1):
                m("iron").tube((side * 0.069, -span, z), (side * 0.069, span, z), 0.006)
    else:
        for i in range(24):
            a = tau * i / 24
            wood.tube(
                (0.04 * (-1) ** i, 0, 0),
                (0, (r - 0.02) * cos(a), (r - 0.02) * sin(a)),
                0.009,
                n=5,
            )
    m("iron").hoop(0, 0, 0, r - 0.021, 0.021, 48, True)
    parts = m.emit()
    axle = parts[0]
    for obj in parts[1:]:
        obj.parent = axle
    axle.location = (x, y, r)
    axle["diameter"] = diameter
    for frame, travel in [(0, 0), (frames, distance)]:
        axle.rotation_euler.x = roll(travel, diameter)
        axle.keyframe_insert("rotation_euler", index=0, frame=frame)
    linear(axle)
    return axle


def chassis(m, axles, speed, seconds, shot, solid=False):
    parts = m.emit(shot=shot)
    body = parts[0]
    for obj in parts[1:]:
        obj.parent = body
    body["vehicle"] = m.site.records[m.key]["kind"].split(".")[-1]
    for j, (x, y, diameter) in enumerate(axles):
        for s in (-1, 1):
            wheel_obj = wheel(
                m.site,
                m.key,
                f"{m.name}.wheel{j}.{s}",
                s * x,
                y,
                diameter,
                speed * seconds,
                seconds * 24,
                solid,
            )
            wheel_obj.parent = body
            wheel_obj["shot"] = shot
            for child in wheel_obj.children:
                child["shot"] = shot
    return body
