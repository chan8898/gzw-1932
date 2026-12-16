"""Measure the actual D meshes after reopening. Never substitute plan dimensions."""

import csv
import re
import sys
from itertools import combinations, pairwise
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests_blender")]
import t4_required
import test_chikan as ck
from chikan_paths import tree
from t4_required import bounds
from test_trial import MOUTHS, edge, intervals, passage

from gzw.chikan_d import stations
from gzw_bl.scene import manifest

OUT = ROOT / "out/T4M"
near = ck.near


def visible(o):
    assert not (o.hide_get() or o.hide_render or o.hide_viewport) and o.visible_get(), (
        "hidden"
    )
    if o.name.startswith(("D.", "SH.", "R05", "lookout", "T_ck", "upper")):
        assert (
            o.get("layout") == "D" and o.get("form") == o.get("location_grade") == "U"
        ), "grade"


def lot(s, key):
    o = s.objects[key]
    visible(o)
    (l, r), (a, b), (z, h) = bounds(o)
    assert abs(r - l - 12) < 1e-4, "depth"
    assert 4 <= b - a <= 5, "width"
    assert a >= -120 and b <= 80, "outside"
    near(z, 5)
    near(h, 8.32)
    graph = bpy.context.evaluated_depsgraph_get()
    group = [
        obj for obj in s.objects if obj.name == key or obj.name.startswith(key + ".")
    ]
    assert {key + j for j in ("", ".timber", ".roof", ".ribs", ".vents")} <= {
        m.name for m in group
    }
    for m in group:
        visible(m)
        assert m["lot"] == key
    assert 6 <= bounds(s.objects[key + ".timber"])[2][1] - 5 <= 6.8
    boxes = [bounds(m.evaluated_get(graph)) for m in group]
    x, y, _ = [
        (min(q[0] for q in axis), max(q[1] for q in axis)) for axis in zip(*boxes)
    ]
    assert x[1] <= -24.5, "bank"
    assert a - 0.0001 <= y[0] and y[1] <= b + 0.0001, "tile spill"
    east = key.startswith("SH.1.")
    near(l - x[0], 0.21 if east else 0.23)
    near(x[1] - r, 0.23 if east else 0.21)
    return x, y


def joints(left, right):
    d = right[1][0] - left[1][1]
    assert d >= 0.14999, "joint"
    return d


def clear(rect, other):
    assert not all(intervals(u, v) for u, v in zip(rect, other)), "blocked"


def stairs(s):
    for name, y in MOUTHS:
        assert name in s.objects, "lost stair"
        o = s.objects[name]
        visible(o)
        x, (a, b), z = bounds(o)
        near((a + b) / 2, y)
        near(b - a, 2.35 if name in ("P04", "P05") else 2)
        near(x[0], -24.5)
        near(x[1], -4)
        near(z[0], 0)
        near(z[1], 5)
        if name.startswith("pier"):
            assert len(o.data.vertices) == 96
    ck.dry(s)


def paved(s, key, lo, hi, left, right):
    obj = s.objects[key]
    visible(obj)
    assert not obj.modifiers and obj.matrix_world.is_identity, (
        "changed connector transform"
    )
    assert len(obj.data.polygons) > 0, "missing pavement"
    x, (a, b), z = bounds(obj)
    near(a, lo)
    near(b, hi)
    near(z[0], 5.006)
    near(z[1], 5.006)
    near(x[1], right)
    # No dropped face or crack along either joint, including the curved road edge.
    ys = sorted({v.co.y for v in obj.data.vertices})
    assert len(obj.data.polygons) == len(ys) - 1
    for face, (l, r) in zip(obj.data.polygons, pairwise(ys), strict=True):
        corners = [
            (obj.data.vertices[i].co.x, obj.data.vertices[i].co.y)
            for i in face.vertices
        ]
        assert len(corners) == 4 and face.normal.z > 0.999, "broken face"
        for (px, py), (ex, ey) in zip(
            corners, [(left(l), l), (right, l), (right, r), (left(r), r)], strict=True
        ):
            near(px, ex)
            near(py, ey)
        pts = [(v.co.x, v.co.y) for v in obj.data.vertices if l <= v.co.y <= r]
        for t in (l, r):
            near(min(x for x, y in pts if y == t), left(t))
            near(max(x for x, y in pts if y == t), right)
    for i in range(81):
        y = a + (b - a) * (i + 0.5) / 81
        for j in range(11):
            from_x = left(y)
            assert obj.ray_cast(
                (from_x + (right - from_x) * (j + 0.5) / 11, y, 7), (0, 0, -1)
            )[0], "hole"
    return x, (a, b)


def layout(s, p):
    stairs(s)
    pairs = t4_required.sections(s.objects["R05"])
    obs = s.objects
    for o in obs:
        if o.name.startswith(
            ("R05", "D.", "T_ck", "upper", "lookout", "P04", "P05", "terrace.wall")
        ):
            visible(o)
    for i, ((left, right), (u, v)) in enumerate(zip(pairs, stations(), strict=True)):
        near(left.x, u - 13.25)
        near(right.x, v - 13.25)
        drain = obs["R05.drain"]
        near((drain.matrix_world @ drain.data.vertices[i * 6].co).x, left.x - 0.36)
    near(bounds(obs["terrace.wall"])[0][1], -24.5)
    assert bounds(obs["R06"])[0][0] == -4
    near(bounds(obs["R06"])[2][0], 0.015)
    # Verify the winning topology against a fixed independent schedule.
    direct = {1, 4, 5, 6, 7, 9}
    links = {0: 1, 2: 1, 3: 4, 8: 7}
    assert set(p["direct"]) == direct and dict(p["links"]) == links
    expected = {f"D.link{i}" for i in range(10)} | {f"D.branch{i}" for i in links}
    assert {o.name for o in obs if o.name.startswith("D.")} == expected, (
        "missing or extra connector"
    )
    paths = []
    for i, (key, y) in enumerate(MOUTHS):
        a, b = bounds(obs[key])[1]

        def street(t):
            return edge(pairs, t, 1)

        paths.append(
            paved(
                s,
                f"D.link{i}",
                a,
                b,
                street if i in direct else lambda t: -26.65,
                -24.5,
            )
        )
    for i, j in links.items():
        a, b = sorted((i, j))
        paths.append(
            paved(
                s,
                f"D.branch{i}",
                paths[a][1][1],
                paths[b][1][0],
                lambda t: -26.65,
                -25.05,
            )
        )
        assert j in direct and abs(i - j) == 1
    well = bounds(obs["P05.well"])[:2]
    near(well[0][0], -26.05)
    near(well[1][0], -44.63)
    wall = obs["lookout"]
    assert len(wall.data.vertices) == 3 * 3 * 4 * 8
    fixed = [well]
    length = 0
    for i in range(3):
        pts = [
            wall.matrix_world @ v.co for v in wall.data.vertices[i * 96 : (i + 1) * 96]
        ]
        x, y, z = [(min(v), max(v)) for v in zip(*pts)]
        assert -25.05 < x[0] < x[1] < -24.5
        near(y[0], p["walls"][i][0])
        near(z[0], 5)
        near(z[1], 7.1)
        length += y[1] - y[0]
        fixed.append((x, y))
    for a, b in combinations(fixed + paths, 2):
        clear(a, b)
    boxes = {}
    covers = obs["R05.covers"]
    tiles = []
    for k in range(0, len(covers.data.vertices), 8):
        pts = [covers.matrix_world @ v.co for v in covers.data.vertices[k : k + 8]]
        tiles.append([(min(v), max(v)) for v in zip(*pts)][:2])
    baseline = {r["id"]: r for r in csv.DictReader((ROOT / "docs/T4_LOTS.csv").open())}
    assert set(baseline) == {
        o.name for o in obs if re.fullmatch(r"SH\.-?1\.\d+", o.name)
    }
    rows = []
    for key, front, south, w in p["lots"]:
        box = lot(s, key)
        boxes[key] = box
        x, (a, b) = box
        east = key.startswith("SH.1.")
        wall_x, wall_y, _ = bounds(obs[key])
        near(wall_x[0 if east else 1], front)
        near(a, south)
        near(b - a, w)
        for other in fixed + paths + tiles:
            clear(box, other)
        ys = [a, b] + [l.y for l, _ in pairs if a < l.y < b]
        gap = (
            x[0] - max(edge(pairs, y, 1) for y in ys)
            if east
            else min(edge(pairs, y, 0) for y in ys) - 0.36 - x[1]
        )
        assert gap > 0.1499, "eave/drain"
        old = baseline[key]
        rows.append(
            {
                "id": key,
                "C_x": old["front_x"],
                "C_y": old["south_y"],
                "C_depth": old["depth_m"],
                "D_x": round(front, 5),
                "D_y": round(a, 5),
                "width": round(wall_y[1] - wall_y[0], 5),
                "depth": round(wall_x[1] - wall_x[0], 5),
                "eave_gap": round(gap, 5),
                "bank_gap": round(-24.5 - x[1], 5) if east else "",
                "grade": "U",
            }
        )
    assert len(boxes) == 84
    distances = [
        joints(l, r)
        for seq in (rows[:44], rows[44:])
        for l, r in pairwise([boxes[q["id"]] for q in seq])
    ]
    for a, b in combinations(boxes.values(), 2):
        clear(a, b)
    near(length, 0.05 * sum(row["width"] for row in rows[44:]))
    print(
        "PASS 84 inside, width",
        min(r["width"] for r in rows),
        max(r["width"] for r in rows),
        "joint",
        min(distances),
        "min gap",
        min(r["eave_gap"] for r in rows),
        "rear to bank",
        min(r["bank_gap"] for r in rows[44:]),
        "red",
        length,
        flush=True,
    )
    print("PASS 6 direct + 4 branches, 14 x 891 surface probes, 10 to R06", flush=True)
    return rows


def trees(s):
    graph = bpy.context.evaluated_depsgraph_get()
    plants = [o for o in s.objects if o.get("tree")]
    assert len(plants) == 9
    env = [
        o.evaluated_get(graph)
        for o in s.objects
        if o.type == "MESH"
        and o.name.startswith(
            (
                "Q_w.",
                "W_sqa",
                "B08",
                "B_sqa",
                "P05",
                "terrace",
                "P04",
                "SH.",
                "lookout",
                "D.",
            )
        )
    ]
    canopy = tree(plants)
    obstacle = tree(env)
    assert not canopy.overlap(obstacle), "tree intersection"
    for o in env:
        if o.name.startswith("D."):
            for face in o.data.polygons:
                pts = [o.matrix_world @ o.data.vertices[i].co for i in face.vertices]
                for k in range(11):
                    for j in range(11):
                        a, b, c, d = pts
                        pos = a.lerp(b, k / 10).lerp(d.lerp(c, k / 10), j / 10)
                        assert canopy.ray_cast(pos, (0, 0, 1), 2.1)[0] is None
    print(
        "PASS banyan 9 meshes vs", len(env), "evaluated meshes, paths clear", flush=True
    )


def negative(s):
    obs = s.objects
    name = "SH.1.00"

    def reject(tag, fn, expected):
        try:
            fn()
        except AssertionError as ex:
            assert expected in str(ex), (tag, ex)
            print("REJECT", tag, ex, flush=True)
        else:
            raise AssertionError("accepted " + tag)

    def one():
        lot(s, name)

    for key, field, value, label in [
        (name, "scale", (0.999, 1, 1), "depth"),
        (name, "scale", (1, 0.8, 1), "width"),
        (name, "scale", (1, 1.1, 1), "width"),
        (name, "location", (-39, -119, 0), "outside"),
        (name, "hide_render", True, "hidden"),
        (name + ".roof", "hide_viewport", True, "hidden"),
        (name + ".roof", "location", (-35, -117.4, 0), "bank"),
        (name, "form", "A", "grade"),
        (name, "location_grade", "A", "grade"),
    ]:
        o = obs[key]

        def put(v, o=o, field=field):
            if field in ("form", "location_grade"):
                o[field] = v
            else:
                setattr(o, field, v)
            bpy.context.view_layer.update()

        old = o[field] if field in ("form", "location_grade") else getattr(o, field)
        old = old.copy() if hasattr(old, "copy") else old
        try:
            put(value)
            reject(key + " " + field + " " + str(value), one, label)
        finally:
            put(old)
    left = lot(s, name)
    next_name = "SH.1.01"
    group = [o for o in obs if o.get("lot") == next_name]
    original = [o.location.copy() for o in group]
    try:
        for o in group:
            o.location.y -= 0.195
        bpy.context.view_layer.update()
        reject("5 mm joint", lambda: joints(left, lot(s, next_name)), "joint")
    finally:
        for o, v in zip(group, original, strict=True):
            o.location = v
        bpy.context.view_layer.update()
    obj = obs["P05.well"]
    old = obj.location.copy()
    try:
        obj.location.y -= 1.96
        bpy.context.view_layer.update()
        reject(
            "well on P05",
            lambda: clear(bounds(obj)[:2], bounds(obs["D.link4"])[:2]),
            "blocked",
        )
    finally:
        obj.location = old
        bpy.context.view_layer.update()
    # Unsaved destructive fixture last, after all measurements.
    bpy.data.objects.remove(obs["pier_U7"], do_unlink=True)
    reject("deleted pier", lambda: stairs(s), "lost stair")


def measure(s, plan, classic):
    rows = layout(s, plan)
    for key, y in [("P04", 0), ("P05", -46)]:
        ck.flight(s, key, y)
    ck.corridors(s)
    ck.chamber(s)
    ck.arcade(s)
    assert passage(s, "D") == 0
    trees(s)
    projected = {r["id"]: r["upper_access_overlap"] for r in classic}
    for r in rows:
        r["legacy_projection"] = projected[r["id"]]
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / "lots.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    s = bpy.context.scene
    assert manifest(s)["hash"] == s["manifest_hash"]
    t4_required.release(s)
    negative(s)
