"""Independent T4A survey of the reloaded physical geometry and deliberate mutations."""

import csv
import json
import re
import sys
from collections import Counter
from itertools import combinations
from math import dist
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests_blender")]
import t4_required
import test_chikan
import test_composition

from gzw.chikan_trial import BASE, EAST, SWEEP, WEST, plan
from gzw.model import load_project
from gzw_bl.chikan_trial import alignment, samples, shots
from gzw_bl.scene import manifest, pose

OUT = ROOT / "out/T4A"
near = test_chikan.near
bounds = t4_required.bounds
MOUTHS = [
    ("pier_U0", -107),
    ("pier_U1", -89),
    ("pier_U2", -71),
    ("pier_U3", -59),
    ("P05", -46),
    ("pier_U4", -24.5),
    ("P04", 0),
    ("pier_U5", 29),
    ("pier_U6", 47),
    ("pier_U7", 65),
]


def write(name, rows):
    with (OUT / name).open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def visible(o):
    assert not (o.hide_get() or o.hide_render or o.hide_viewport), ("hidden", o.name)
    assert o["form"] == o["location_grade"] == "U" and o.get("trial") == "A", ("grade", o.name)


def intervals(a, b):
    return min(a[1], b[1]) > max(a[0], b[0]) + 1e-5


def assembly(s, key):
    obj = s.objects[key]
    assert all(s.objects.get(key + k) for k in (".roof", ".timber", ".vents", ".ribs"))
    group = [o for o in s.objects if o.get("lot") == key]
    assert set(group) == {o for o in s.objects if o.name == key or o.name.startswith(key + ".")}
    for o in group:
        visible(o)
    (l, r), (a, b), (z, _) = bounds(obj)
    assert abs(r - l - 12) < 1e-4, "depth"
    assert 4 <= b - a <= 5 and abs(b - a - 4.48) < 1e-4, "width"
    near(z, 5)
    graph = bpy.context.evaluated_depsgraph_get()
    meshes = [bounds(o.evaluated_get(graph)) for o in group]
    ext = [(min(p[0] for p in axis), max(p[1] for p in axis)) for axis in zip(*meshes)]
    assert ext[0][1] <= -24.5, "eave across bank"
    assert ext[1][0] >= a - 0.0001 and ext[1][1] <= b + 0.0001
    front = l if key in EAST else r
    assert abs(ext[0][0] - l + (0.21 if key in EAST else 0.23)) < 1e-4
    assert abs(ext[0][1] - r - (0.23 if key in EAST else 0.21)) < 1e-4
    return front, r - l, b - a, ext


def clear(box, obstacle):
    assert not all(intervals(a, b) for a, b in zip(box, obstacle)), "blocked"


def edge(pairs, y, side):
    pos = (y + 120) * 2
    i = max(0, min(399, int(pos)))
    return pairs[i][side].x + (pairs[i + 1][side].x - pairs[i][side].x) * (pos - i)


def survey(s, base, save=False):
    assert s["trial_base"] == BASE and s["trial"] == "A" and s["shift_m"] == 11
    obs = s.objects
    assert {o.name for o in obs if re.fullmatch(r"SH\.-?1\.\d+", o.name)} == set(EAST + WEST), (
        "lost ID"
    )
    pairs = t4_required.sections(obs["R05"])
    for (l, r), (old_l, old_r) in zip(pairs, base):
        assert abs(l.x - (old_l - 11)) < 1e-4, "street coordinate"
        near(r.x, old_r - 11)
    drain = obs["R05.drain"]
    for i, (l, _) in enumerate(pairs):
        near((drain.matrix_world @ drain.data.vertices[i * 6].co).x, l.x - 0.36)
    near(bounds(obs["terrace.wall"])[0][1], -24.5)
    for o in obs:
        if o.name.startswith(("R05", "Trial.")) or o.name == "upper":
            visible(o)
    courts = [bounds(obs[f"Trial.court{i}"]) for i in range(2)]
    for c in courts:
        assert 3 <= c[0][1] - c[0][0] <= 5
    runs = [bounds(obs[f"Trial.red{i}"]) for i in range(3)]
    for x, y, z in runs:
        assert x[1] <= -24.5 and z[0] == 5
        near(z[1], 7.10)
    near(sum(b - a for _, (a, b), _ in runs), 40 * 4.48 * 0.05)
    fixed = [*runs, bounds(obs["P05.well"])]
    for a, b in combinations(fixed, 2):
        clear(a, b)
    paths = []
    for j, (key, cy) in enumerate(MOUTHS):
        stair = obs[key]
        x, (a, b), z = bounds(stair)
        near(x[0], -24.5)
        near(x[1], -4)
        near(z[1], 5)
        near((a + b) / 2, cy)
        near(b - a, 2.35 if key in ("P04", "P05") else 2)
        link = obs[f"Trial.link{j}"]
        (l, r), yy, zz = bounds(link)
        near(r, x[0])
        near(yy[0], a)
        near(yy[1], b)
        near(zz[0], 5.006)
        for v in link.data.vertices:
            p = link.matrix_world @ v.co
            if p.x < -25:
                near(p.x, edge(pairs, p.y, 1))
        # No gaps in the actual connector. Cast down onto the mesh every 25 cm.
        for i in range(9):
            y = a + (i + 0.5) * (b - a) / 9
            x = edge(pairs, y, 1)
            for k in range(56):
                assert link.ray_cast((x + (-24.5 - x) * (k + 0.5) / 56, y, 7), (0, 0, -1))[0], (
                    "missing floor"
                )
        path = [(l, r), (a, b), (5, 7.1)]
        for box in fixed:
            clear(path, box)
        paths.append(path)
    rows = []
    boxes = {}
    originals = {r["id"]: r for r in csv.DictReader((ROOT / "docs/T4_LOTS.csv").open())}
    for q in plan(base, 11):
        name = q.name
        front, depth, width, box = assembly(s, name)
        boxes[name] = box
        x, (a, b), _ = box
        if name in EAST:
            for corridor in paths:
                assert not intervals((a, b), corridor[1]), "upper projection"
                clear(box, corridor)
            for obstacle in fixed:
                clear(box, obstacle)
        assert abs(a - q.y) < 0.0001 and abs(front - q.front) < 0.0001, "coordinates"
        if a < -120 or b > 80:
            court = courts[int(a > 80)]
            assert a >= court[1][0] and b <= court[1][1]
            gap = x[0] - court[0][1]
        else:
            ys = [a, b] + [l.y for l, _ in pairs if a < l.y < b]
            gap = (
                x[0] - max(edge(pairs, y, 1) for y in ys)
                if name in EAST
                else min(edge(pairs, y, 0) for y in ys) - 0.36 - x[1]
            )
            for start in range(0, len(obs["R05.covers"].data.vertices), 8):
                cover = obs["R05.covers"]
                pts = [cover.matrix_world @ v.co for v in cover.data.vertices[start : start + 8]]
                if (
                    intervals((a, b), (min(v.y for v in pts), max(v.y for v in pts)))
                    and name in WEST
                ):
                    assert min(v.x for v in pts) > front
        assert gap >= 0, "street encroachment"
        original = originals[name]
        rows.append(
            {
                "original": name,
                "candidate": name,
                "old_x": original["front_x"],
                "old_y": original["south_y"],
                "old_depth": original["depth_m"],
                "old_conflict": original["upper_access_overlap"],
                "new_x": round(front, 5),
                "new_y": round(a, 5),
                "dx": round(front - float(original["front_x"]), 5),
                "dy": round(a - float(original["south_y"]), 5),
                "depth": round(depth, 5),
                "width": round(width, 5),
                "eave_bank_gap": round(-24.5 - x[1], 5) if name in EAST else "",
                "eave_road_or_court_gap": round(gap, 5),
                "overlap_count": 0,
                "frontage": "OUTSIDE" if q.court else "R05",
                "grade": "U",
            }
        )
    for first, second in combinations(boxes.values(), 2):
        clear(first, second)
    assert len(rows) == 84 and sum(bool(r["old_conflict"]) for r in rows) == 14
    assert sum(r["frontage"] == "OUTSIDE" for r in rows) == 6
    if save:
        write("lots.csv", rows)
        print(
            "A 84 reloaded walls + evaluated arrays, 14 to 0 conflicts. 10x504 access hits. Red 8.96 m. Frontages",
            Counter(r["frontage"] for r in rows),
            "min road/eave",
            min(r["eave_road_or_court_gap"] for r in rows),
            "min bank/eave",
            min(r["eave_bank_gap"] for r in rows if r["eave_bank_gap"] != ""),
            flush=True,
        )
    return rows


def negative(s, base):
    obs = s.objects

    def reject(name, key, attr, value, check, expected):
        o = obs[key]
        before = getattr(o, attr) if attr != "form" else o[attr]
        if hasattr(before, "copy"):
            before = before.copy()

        def put(x):
            if attr == "form":
                o[attr] = x
            else:
                setattr(o, attr, x)
            bpy.context.view_layer.update()

        try:
            put(value)
            check()
        except AssertionError as e:
            assert expected in str(e), (name, e)
            print("REJECT", name, str(e))
        else:
            raise AssertionError("accepted: " + name)
        finally:
            put(before)

    key = "SH.1.00"

    def inspect():
        assembly(s, key)

    def all_lots():
        survey(s, base)

    reject("short wall", key, "scale", (0.99, 1, 1), inspect, "depth")
    reject("bank crossing", key, "location", (-35, -131.26, 0), inspect, "bank")
    reject("eave over bank", key + ".roof", "location", (-36.6, -131.26, 0), inspect, "eave")
    reject("hidden wall", key, "hide_render", True, all_lots, "hidden")
    reject("hidden roof", key + ".roof", "hide_viewport", True, inspect, "hidden")
    reject("fabricated grade", key, "form", "A", inspect, "grade")
    reject("blocked P04", "Trial.red2", "location", (0, -25, 0), all_lots, "blocked")
    reject("altered R05", "R05", "location", (-10.8, 0, 0), all_lots, "street coordinate")
    for o in obs:
        if o.get("lot") == key:
            o.location.y += 0.02
    bpy.context.view_layer.update()
    try:
        all_lots()
    except AssertionError as e:
        assert str(e) == "coordinates", e
        print("REJECT displaced full lot", key)
    else:
        raise AssertionError("accepted moved lot")
    finally:
        for o in obs:
            if o.get("lot") == key:
                o.location.y -= 0.02
        bpy.context.view_layer.update()


def optics(s, seq, which):
    q = alignment(seq["S05"])
    for a, b in zip(q["camera"]["keys"], seq["S05"]["camera"]["keys"]):
        assert dist(a["loc"], b["loc"]) <= 3 and abs(a["heading_deg"] - b["heading_deg"]) <= 8

    def cast(target):
        d = Vector(target) - s.camera.location
        hit = s.ray_cast(
            bpy.context.evaluated_depsgraph_get(),
            s.camera.location,
            d.normalized(),
            distance=d.length + 0.002,
        )
        return hit[4].name if hit[0] else "empty"

    def project(target):
        return tuple(round(x, 6) for x in world_to_camera_view(s, s.camera, Vector(target)))

    def ndc(point):
        x, y, z = point
        return 0 <= x <= 1 and 0 <= y <= 1 and z > 0

    def aim(shot):
        pose(s, shot, 575)
        centre = project((-24.5, 0, 5.01))
        targets = [
            (-24.50, y, z)
            for y in (-1.0, -0.5, 0, 0.5, 1.0)
            for z in (5.15, 5.65, 6.15, 6.65, 7.15)
        ]
        clear_count = sum(ndc(project(v)) and cast(v) == "empty" for v in targets)
        print(
            which, "S05 575", tuple(s.camera.location), centre, "entry window", clear_count, "/25"
        )
        return ndc(centre) and abs(centre[0] - 0.5) < 0.05 and clear_count == 25

    assert not aim(seq["S05"])
    complete = aim(q)
    if which in ("CH", "AH"):
        assert complete
    centre = project((-24.5, 0, 5.01))
    assert ndc(centre) and abs(centre[0] - 0.5) < 0.05 and cast((-24.5, 0, 6.15)) == "empty"
    print(
        which,
        "S05 strict all 25 rays",
        complete,
        "obstructions",
        [
            (y, z, cast((-24.5, y, z)))
            for y in (-1, -0.5, 0, 0.5, 1)
            for z in (5.15, 5.65, 6.15, 6.65, 7.15)
            if cast((-24.5, y, z)) != "empty"
        ],
    )
    if which == "A":
        for obj in s.objects:
            if obj.name.startswith("S05.actor"):
                visible(obj)
    for shot, frames in [(q, [575]), (seq["S06"], [0, 336, 671])]:
        for n in frames:
            pose(s, shot, n)
            print(
                which,
                shot["id"],
                n,
                "eye",
                tuple(s.camera.location),
                "P04 lower",
                project((-4, 0, 1.39)),
            )
    print(
        which,
        "S05-S06 endpoint gap",
        dist(q["camera"]["keys"][-1]["loc"], seq["S06"]["camera"]["keys"][0]["loc"]),
    )
    near(dist(seq["S06"]["camera"]["keys"][-1]["loc"], seq["S07"]["camera"]["keys"][0]["loc"]), 0)
    assert test_composition.chamber(s, seq["S07"])
    scores = []
    for face in (".E", "", ".W", ".N"):
        dial = s.objects["B08.dial" + face]
        axis = 0 if face in ("", ".N") else 1
        center = Vector([(a + b) / 2 for a, b in bounds(dial)])
        hits = []
        for dx, dz in [(0, 0), (0.53, 0), (-0.53, 0), (0, 0.53), (0, -0.53)]:
            v = center.copy()
            v[axis] += dx
            v.z += dz
            hits.append(cast(v) if ndc(project(v)) else "outside")
        allowed = {"B08.dial" + face, "B08.marks" + face}
        scores.append(sum(hit in allowed for hit in hits))
        print(which, "clock", dial.name, hits, scores[-1], "/5")
        assert len(hits) == 5
    print(which, "S07 readable full dial", max(scores) == 5)
    return max(scores) == 5


def route(s, seq, which):
    # Exact point-in-solid checks at eye level on each frame of the S05 proposal.
    q = alignment(seq["S05"])
    walls = {o.name: bounds(o) for o in s.objects if o.name in EAST + WEST}
    blocked = []
    core = []
    # Separately count points inside the large masonry box behind the recessed entrance.
    solids = {}
    for key in walls:
        obj = s.objects[key]
        verts = [
            obj.matrix_world @ v.co
            for v in obj.data.vertices[
                0 if which == "C" and key in EAST else 8 : 8 if which == "C" and key in EAST else 16
            ]
        ]
        solids[key] = [(min(axis), max(axis)) for axis in zip(*verts)]
    for f in range(576):
        a, b = q["camera"]["keys"][:2]
        x, y, h = Vector(a["loc"]).lerp(Vector(b["loc"]), min(1, f / (22 * 24)))
        for key, ((l, r), (u, v), (z, t)) in walls.items():
            if l < x < r and u < y < v and z < h + 5 < t:
                blocked.append((f, key))
                if all(p < coord < q0 for (p, q0), coord in zip(solids[key], (x, y, h + 5))):
                    core.append((f, key))
    print(
        which,
        "S05 frames inside wall envelope",
        len(blocked),
        sorted({k for _, k in blocked}),
        flush=True,
    )
    print(which, "inside solid block", len(core), flush=True)
    assert bool(blocked) == (which == "A")
    return len(blocked)


def passage(s, which):
    """Actual overhead intersections above the central walking line."""
    from chikan_paths import tree

    parts = [
        o
        for o in s.objects
        if o.type == "MESH"
        and (
            o.name.startswith(
                ("B08", "W_sqa", "T_ck", "P05.red", "P05.well", "lookout", "Trial.red", "SH.1.")
            )
        )
    ]
    obstacles = {
        k: tree([o for o in parts if (o.name.startswith("T_ck")) == k]) for k in (False, True)
    }
    damage = 0
    for y in (0, -46):
        stone = tree([s.objects[("P04" if y == 0 else "P05") + suffix] for suffix in ("", ".worn")])
        for tree_only, mesh in obstacles.items():
            points = []
            for j in range(81):
                x = -24.498 + j * 20.496 / 80
                for offset in (-0.35, 0, 0.35):
                    ground = stone.ray_cast(Vector((x, y + offset, 10)), Vector((0, 0, -1)))[0]
                    assert ground is not None
                    if (
                        mesh.ray_cast(
                            Vector((x, y + offset, ground.z + 0.02)), Vector((0, 0, 1)), 1.93
                        )[0]
                        is not None
                    ):
                        points.append((x, offset))
            print(
                which,
                "P04" if y == 0 else "P05",
                "tree" if tree_only else "fixed",
                len(points),
                "/243 actual step overhead contacts",
                points[:3],
                flush=True,
            )
            damage += len(points)
    return damage


def rebuild(info):
    import tempfile

    from gzw_bl.chikan_trial import candidate
    from gzw_bl.scene import save

    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / "again.blend"
        second = save(candidate(), path)
        assert second == info
        bpy.ops.wm.open_mainfile(filepath=str(path))
        assert manifest(bpy.context.scene) == info
        print("PASS repeat A + reload", info["hash"], flush=True)


def main():
    project = load_project()
    seq = shots(project)
    approved = json.loads((ROOT / "docs/T4_RENDER_RECORD.json").read_text())["scenes"]["chikan"][
        "manifest"
    ]
    path = ROOT / "build/chikan_1932.blend"
    assert bpy.ops.wm.open_mainfile(filepath=str(path)) == {"FINISHED"}
    s = bpy.context.scene
    assert manifest(s)["hash"] == s["manifest_hash"] == approved
    base = samples(s)
    formal = t4_required.audit(s)
    assert sum(r["status"] == "HOLD" for r in formal) == 40
    assert sum(bool(r["upper_access_overlap"]) for r in formal) == 14
    print("C", approved, "84 walls 40 HOLD 14 overlaps", flush=True)
    sweep = []
    for shift in SWEEP:
        east = [r for r in plan(base, shift) if r.side > 0]
        sweep.append(
            {
                "west_m": shift,
                "worst_wall_m": round(min(-24.5 - r.rear for r in east), 6),
                "worst_eave_m": round(min(r.clearance for r in east), 6),
                "walls_in": sum(r.rear <= -24.5 for r in east),
                "eaves_in": sum(r.clearance >= 0 for r in east),
                "eaves_10cm": sum(r.clearance >= 0.10 for r in east),
            }
        )
        print("SWEEP resegmented", sweep[-1])
    write("sweep.csv", sweep)
    contacts_c = passage(s, "C")
    optics(s, seq, "C")
    route(s, seq, "C")
    path = ROOT / "build/T4A/11.0/isolated.blend"
    assert bpy.ops.wm.open_mainfile(filepath=str(path)) == {"FINISHED"}
    s = bpy.context.scene
    info = manifest(s)
    assert info == json.loads(path.with_name("chikan_manifest.json").read_text())
    print("A reload", info["hash"], flush=True)
    rows = survey(s, base, True)
    contacts_a = passage(s, "A")
    negative(s, base)
    for key, y in (("P04", 0), ("P05", -46)):
        test_chikan.flight(s, key, y)
    test_chikan.dry(s)
    test_chikan.chamber(s)
    test_chikan.arcade(s)
    test_chikan.actors(s, seq)
    readable = optics(s, seq, "A")
    blocked = route(s, seq, "A")
    hold = test_composition.alley_hold(s, seq["S07"])
    assert len(hold) == 312 and min(hold) >= 120
    print(
        "A physical checks completed. Release blockers: 6 outside, S05 blocked frames",
        blocked,
        "dial readable",
        readable,
        "U only",
        flush=True,
    )

    rebuild(info)
    outside = [r["candidate"] for r in rows if r["frontage"] != "R05"]
    if "--release" in sys.argv:
        assert not any((outside, blocked, not readable, contacts_c, contacts_a)), (
            outside,
            blocked,
            readable,
            contacts_c,
            contacts_a,
        )


if __name__ == "__main__":
    main()
