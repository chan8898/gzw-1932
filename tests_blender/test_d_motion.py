"""Check continuous static clearance, moving objects, sightlines and timeline for D."""

import sys
from itertools import pairwise
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests_blender")]
import test_chikan as ck
import test_composition as comp
from chikan_paths import extent, tree
from t4_required import bounds

from gzw.model import load_project
from gzw_bl.scene import manifest, pose


def eye(shot, f):
    t = f / 24
    a, b = next(
        (a, b) for a, b in pairwise(shot["camera"]["keys"]) if a["t"] <= t <= b["t"]
    )
    v = Vector(a["loc"]).lerp(Vector(b["loc"]), (t - a["t"]) / (b["t"] - a["t"]))
    if v.x <= -24.5:
        v.z += 5
    elif v.x < -4 and shot["id"] == "S06":
        v.z += sum(5 / 36 for j in range(36) if v.x < -4 - 20.5 * (j + (j >= 18)) / 37)
    return v


def sweep(s, shot):
    n = shot["duration_s"] * 24
    key = shot["id"]
    for f in {0, n // 2, n - 1, *[round(k["t"] * 24) for k in shot["camera"]["keys"]]}:
        pose(s, shot, f)
        assert (s.camera.location - eye(shot, f)).length < 1e-4
    pose(s, shot, 0)
    dg = bpy.context.evaluated_depsgraph_get()
    static = []
    for o in s.objects:
        if o.type != "MESH" or "shot" in o or o.hide_render:
            continue
        obj = o.evaluated_get(dg)
        x, y, _z = extent([obj])
        if x[0] < 18 and x[1] > -52 and y[0] < 38 and y[1] > -10:
            static.append(obj)
    world = tree(static)
    # Bounding sphere of all four near-plane corners remains valid during turns.
    cam = s.camera.data
    radius = max(v.length * cam.clip_start / abs(v.z) for v in cam.view_frame(scene=s))
    assert 0.1 - 1e-5 <= cam.clip_start < 0.11
    gaps = []
    objects = [o for o in s.objects if o.type == "MESH" and o.get("shot") == key]
    mobile = 999
    cars = [o for o in objects if o.name.startswith(("CK.Rick", "CK.Cart"))]
    walls = [bounds(o) for o in s.objects if o.name == o.get("lot")]
    jumps = []
    for f in range(n):
        a, b = eye(shot, f), eye(shot, f + 1)
        assert not any(
            all(lo < q < hi for (lo, hi), q in zip(box, a)) for box in walls
        ), "in shop"
        jump = (b - a).length
        jumps.append(jump)
        # Distance to a closed mesh is 1-Lipschitz. Even the most conservative
        # horizontal + vertical distance allows the step height changes.
        slack = (
            world.find_nearest(a)[3] - abs(a.z - b.z) - (a.xy - b.xy).length - radius
        )
        assert slack > 0, (key, f, slack)
        gaps.append(slack)
        if objects:
            s.frame_set(f)
            for o in objects:
                # Transform the eye into the local bounding box, including scale.
                local = o.matrix_world.inverted() @ a
                dist = Vector(
                    [
                        max(
                            0,
                            o.bound_box[0][i] - local[i],
                            local[i] - o.bound_box[6][i],
                        )
                        for i in range(3)
                    ]
                )
                minimum = dist.length * min(o.matrix_world.to_scale()) - radius
                assert minimum > 0, (key, f, o.name, minimum)
                mobile = min(mobile, minimum)
            if cars:
                (l, r), _, _ = extent(cars)
                assert l > -3.4 and r < 3.96, (f, l, r)
    assert max(jumps) < 0.17
    print(
        key,
        n,
        "wall frames 0 near radius",
        radius,
        "swept static margin",
        min(gaps),
        "sampled mobile margin",
        mobile if objects else None,
        "max step",
        max(jumps),
        flush=True,
    )


def sightlines(s, seq):
    def hit(v):
        target = Vector(v)
        d = target - s.camera.location
        x, y, z = world_to_camera_view(s, s.camera, target)
        if z <= 0 or not (0 <= x <= 1 and 0 <= y <= 1):
            return "outside"
        hit = s.ray_cast(
            bpy.context.evaluated_depsgraph_get(),
            s.camera.location,
            d.normalized(),
            distance=d.length + 0.002,
        )
        return hit[4].name if hit[0] else "clear"

    pose(s, seq["S05"], 575)
    center = world_to_camera_view(s, s.camera, Vector((-24.5, 0, 5.01)))
    entry = [
        hit((-24.5, y, z))
        for y in (-1, -0.5, 0, 0.5, 1)
        for z in (5.15, 5.65, 6.15, 6.65, 7.15)
    ]
    print("S05 end", tuple(center), entry.count("clear"), "/25", flush=True)
    assert abs(center.x - 0.5) < 1e-4 and entry == ["clear"] * 25
    for f in (0, 288, 624, 959):
        pose(s, seq["S06"], f)
        print(
            "S06",
            f,
            tuple(s.camera.location),
            tuple(world_to_camera_view(s, s.camera, Vector((-4, 0, 1.39)))),
        )
    assert comp.chamber(s, seq["S07"])
    for face in (".E", "", ".N", ".W"):
        target = s.objects["B08.dial" + face]
        center = Vector([(a + b) / 2 for a, b in bounds(target)])
        axis = 0 if face in ("", ".N") else 1
        hits = []
        for h, z in [(0, 0), (0.53, 0), (-0.53, 0), (0, 0.53), (0, -0.53)]:
            point = center.copy()
            point[axis] += h
            point.z += z
            hits.append(hit(point))
        assert len(hits) == 5
        print(
            "Supplement",
            target.name,
            hits,
            sum(name in (target.name, "B08.marks" + face) for name in hits),
            "/5",
            flush=True,
        )
    hold = comp.alley_hold(s, seq["S07"])
    assert len(hold) == 312 and min(hold) >= 120
    print("PASS S07 hold min", min(hold), hold.index(min(hold)) + 312, "end", hold[-1])


def check(s, project):
    seq = {q["id"]: q for q in project.film["shots"]}
    for f in range(18):
        assert eye(seq["S05"], 558 + f) == eye(seq["S06"], f)
    assert eye(seq["S06"], 960) == eye(seq["S07"], 0)
    sightlines(s, seq)
    for name in ("S05", "S06", "S07"):
        sweep(s, seq[name])


if __name__ == "__main__":
    s = bpy.context.scene
    assert s["layout"] == "D" and manifest(s)["hash"] == s["manifest_hash"]
    project = load_project()
    ck.actors(s, {q["id"]: q for q in project.film["shots"]})
    check(s, project)
