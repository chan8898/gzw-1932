"""One local timeline per shot, with independent linked actors."""

from math import hypot

from gzw.motion import Path, avoid, bearing, lanes, population

from . import people
from .craft import linear
from .props import rickshaw
from .terrain import elevation


def travel(site, o, path, duration, heading=None, offset=0.012):
    o.rotation_euler.z = bearing(path) if heading is None else heading
    for t in (0, duration):
        x, y = path.at(t)
        o.location = (x, y, elevation(site, x) + offset)
        o.keyframe_insert("location", frame=t * 24)
    linear(o)
    o["route"] = [float(v) for v in (path.x, path.y, path.vx, path.vy)]


def plan(site, shot):
    name = shot["id"]
    duration = shot["duration_s"]
    rng = site.rng("people/" + name)
    limits = site.params("people_xy" if site.region == "xiying" else "people_ck")["density"][name]
    if name == "S05":
        result = []
        for j, y in enumerate([21, 17, 12, 8, 4, 0, -4, -9]):
            # Pedestrians stay ahead of the camera until the turn.
            p = Path(site.xy("R05")[0] + (-0.79 if j % 2 else 0.78), y-1, 0, -rng.uniform(1.16, 1.22))
            p = avoid(p, [v for _, _, v in result], duration)
            result.append(("resident", "walk", p))
        return result
    if name == "S07":
        result = [
            ("puller", "pull", Path(-0.85, -21, 0, 1.12)),
            ("porter", "carry", Path(1.43, 22, 0, -0.84, 0.93)),
        ]
        for j, (x, y, v) in enumerate(
            [
                (5.54, 9, 0.52),
                (-2.64, 13, 0.43),
                (5.23, 21, 0.65),
                (-2.6, -8, -0.6),
                (-2.42, 28, 0.35),
                (5.48, -13, -0.55),
                (0.04, 33, -0.51),
                (5.62, 43, 0),
                (-1.8, -17, -0.51),
                (2.35, -15, 0),
            ]
        ):
            p = avoid(Path(x, y, 0, v), [v for _, _, v in result], duration)
            result.append(("resident", "walk" if p.vy else "stand", p))
        return result
    if name == "S02":
        n = population(rng, limits)
        result = [
            ("puller", "pull", Path(-46.5, -2.53, 1.22)),
            ("patrol", "stand", Path(-17.5, 5.35, 0)),
        ]
        for j, (x, y, v) in enumerate(
            [(-43, -5.4, 1.08), (-27, 5.35, -0.99), (-12, -5.4, 0.0), (-54, 5.35, 0.94)][: n - 2]
        ):
            p = avoid(Path(x, y, v * rng.uniform(0.95, 1.05)), [o for _, _, o in result], duration)
            result.append(("resident", "walk" if p.vx else "stand", p))
        return result
    lo, hi = {"S03a": (-56, -27), "S03b": (-277, -257), "S03c": (-539, -508)}[name]
    return [("resident", "walk", p) for p in lanes(rng, limits, (lo, hi, -5.39, 5.33), duration)]


def build(site, project):
    for shot in project.film["shots"]:
        name = shot["id"]
        if name not in site.params("people_xy")["density"]:
            continue
        seconds = shot["duration_s"]
        for i, (role, mode, p) in enumerate(plan(site, shot)):
            speed = hypot(p.vx, p.vy)
            if mode == "pull":
                car = rickshaw.build(site, "rick_xy", "Rick", speed, seconds, name)
                travel(site, car, p, seconds)
                p = Path(p.x + 1.94, p.y, p.vx)
            actor = people.build(
                site, "people_xy", name + ".actor" + str(i), role, mode, name, speed, i
            )
            travel(site, actor, p, seconds, offset=0.012 if mode == "pull" else 0)
        print(
            "U T3 blocking", name, i + 1, "persons; scripted positions, gait and costume variations"
        )
