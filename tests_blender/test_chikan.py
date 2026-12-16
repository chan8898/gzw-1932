"""T4 mesh checks in the reopened scene. T4_REQUIRED remains a separate hard verdict."""

from itertools import combinations, pairwise
from math import dist, isclose

import bpy
import t4_required
import test_composition
import test_street
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

from gzw.motion import Path
from gzw_bl.scene import pose


def near(a, b):
    assert isclose(a, b, abs_tol=1e-4), (a, b)


def flight(s, key, y):
    o = s.objects[key]
    (l, r), (a, b), (z, h) = t4_required.bounds(o)
    for u, v in zip((l, r, a, b, z, h), (-24.5, -4, y - 1.175, y + 1.175, 0, 5)):
        near(u, v)
    worn = s.objects[key + ".worn"]
    # Measure standing surface directly beside the edge and at the worn centre.
    levels = []
    for i in range(36):
        x = -4 - (i + 0.5 + (i >= 18)) * 20.5 / 37

        def height(yy, x=x):
            hit = worn.ray_cast((x, yy, 10), (0, 0, -1))
            assert hit[0]
            return hit[1].z

        middle, edge = height(y), height(y + 0.99)
        assert 0.007 < edge - middle < 0.011
        levels.append(edge)
    assert len(set(levels)) == 36
    assert all(abs((b - a) - 5 / 36) < 0.001 for a, b in zip([0] + levels, levels))
    assert abs(levels[-1] - 5) < 0.05
    assert len(s.objects[key + ".seams"].data.vertices) == 36 * 8
    print("PASS", key, "20.5 x 2.35 m, drop", h - z, "36 worn treads, landing")


def dry(s):
    assert not any(
        o.get("surface") in {"sea", "water"}
        or o.get("source_id") in {"pond", "sea", "skiffs", "vendors"}
        for o in s.objects
    ), "H05"
    mouths = [o for o in s.objects if o.name.startswith("pier_U") or o.name in ("P04", "P05")]
    assert len(mouths) == 10
    for o in mouths:
        x, y, z = t4_required.bounds(o)
        near(x[0], -24.5)
        near(x[1], -4)
        near(z[1] - z[0], 5)
        for other in s.objects:
            if other.name.startswith("R06.drain.") or other.name.endswith(".far"):
                xx, yy, _ = t4_required.bounds(other)
                assert min(y[1], yy[1]) <= max(y[0], yy[0]) or min(x[1], xx[1]) <= max(x[0], xx[0])
    near(t4_required.bounds(s.objects["W_sqa"])[2][1], 7.5)
    near(t4_required.bounds(s.objects["B_sqa.roof"])[2][1], 7)
    near(t4_required.bounds(s.objects["P05.well"])[2][0], 5)
    print("PASS H05 ten dry stairways, no arcade or channel across flights")


def corridors(s):
    obs = s.objects
    measure = t4_required.bounds
    # Match each return to the inner face of the west and east walls.
    for face in ("B08.walllime", "B08.walllime.N"):
        left, right = measure(obs[face])[0]
        near(left, measure(obs["B08.walllime.W"])[0][1])
        near(right, measure(obs["B08.walllime.E"])[0][0])
    # The 2.35 m corridor must remain clear to both landings, including reveals.
    assert min(measure(o)[1][0] for o in obs if o.name.startswith("B08")) >= 1.175
    assert max(measure(o)[1][1] for o in obs if o.name.startswith(("W_sqa", "B_sqa"))) <= -1.175
    assert measure(obs["P05.red"])[1][1] <= -47.175
    assert measure(obs["P05.well"])[1][0] >= -44.825
    assert measure(obs["P05.well"])[0][1] < measure(obs["lookout"])[0][0]
    for name in ("P04", "P05"):
        (x, _), (l, r), _ = measure(obs[name])
        near(x, measure(obs["terrace.wall"])[0][1])
        for o in obs:
            if o.name.startswith("SH.1."):
                assert measure(o)[0][1] <= x and (measure(o)[1][1] <= l or measure(o)[1][0] >= r)
        # Each lookout mesh combines distinct runs. Test on the actual faces.
        obj = obs["lookout"]
        for face in obj.data.polygons:
            ys = [(obj.matrix_world @ obj.data.vertices[i].co).y for i in face.vertices]
            assert min(ys) >= r or max(ys) <= l
    print("PASS B08 return joints, P04/P05 wall, trim, well, parapet and marker clearance")


def chamber(s):
    obs = s.objects
    near(t4_required.bounds(obs["B08"])[2][1], 9.6)
    near(t4_required.bounds(obs["B08.tower"])[2][1], 13.8)
    shaft = t4_required.bounds(obs["B08.shaft"])
    roof = t4_required.bounds(obs["B08"])
    for axis in range(2):
        near(shaft[axis][1] - shaft[axis][0], 3.6)
        near(sum(shaft[axis]), sum(roof[axis]))
    assert len([o for o in obs if o.name.startswith("B08.dial")]) == 4
    assert all(
        obs.get("B08." + label) for label in ("columns.E", "arcade.E", "frames.E", "well", "garden")
    )
    assert 1.19 < roof[1][0] < 1.21 and 19.19 < roof[1][1] < 19.21
    near(roof[0][1], -4)
    top = {}
    for o in obs:
        if o.get("tree"):
            top[o["tree"]] = max(
                top.get(o["tree"], 0),
                max((o.matrix_world @ v.co).z for v in o.data.vertices),
            )
    assert len(top) >= 2 and all(10 <= h <= 16 for h in top.values())
    print("PASS H07 chamber central clock 3.6 m four faces and tree crowns", top)


def arcade(s):
    units = [
        o
        for o in s.objects
        if o.get("source_id") in ("Q_e", "Q_w") and "arch" in o and o.name.endswith(".lime")
    ]
    assert len(units) > 100
    assert {o["motif"] for o in units} == set(range(6))
    assert {o["gate"] for o in units} == {0, 0.5, 1}
    assert all(abs(o["shade"]) <= 0.08 for o in units)
    motifs = set()
    for o in units:
        root = o.name.removesuffix(".lime")
        far = s.objects[root + ".far"]
        assert 3.5999 <= far.dimensions.x <= 4.5001
        near(far.dimensions.z, 9)
        side = 1 if root.startswith("Q_e") else -1
        (x1, x2), _, _ = t4_required.bounds(far)
        near(x1 if side == 1 else x2, 4 * side)
        vertices = [far.matrix_world @ v.co for v in far.data.vertices if v.co.z == 0]
        near(min(abs(v.x) for v in vertices), 7)
        slat = s.objects[root + ".slats"]
        assert slat.modifiers[0].count >= 20 and slat.data.users > 1
        detail = s.objects[root + ".scroll"]
        motifs.add(tuple(tuple(round(x, 4) for x in v.co) for v in detail.data.vertices))
        assert detail.data.users > 1 and detail.dimensions.y > 0.04
    assert len(motifs) == 6
    arches = sum(o["arch"] for o in units)
    signs = sum(o.name.endswith(".blank.teak") for o in s.objects)
    assert 0.4 < arches / len(units) < 0.6 and 0.3 < signs / len(units) < 0.5
    assert not any(o.type == "FONT" for o in s.objects)
    assert sum(o.name.endswith(".posts") and o["source_id"] == "L_sm" for o in s.objects) == 40
    print(
        "PASS Q",
        len(units),
        "detailed bays",
        arches,
        "arches",
        signs,
        "blank signs, six reliefs, three gate poses and 40 blocks",
    )


def actors(s, shots):
    for name, lo, hi in (("S05", 8, 12), ("S07", 12, 18)):
        group = [o for o in s.objects if o.type == "ARMATURE" and o["shot"] == name]
        assert lo <= len(group) <= hi
        paths = []
        seconds = shots[name]["duration_s"]
        for obj in group:
            # Assess both legs over an entire stride. Equal hip angles can occur at
            # two instants on opposite sides of an extremum with a random start phase.
            assert (
                obj["hz"] == 1.8 and len(obj.data.bones) == 13 and 1.55 <= obj["person_h"] <= 1.72
            )
            curves = [
                f for f in obj.animation_data.action.fcurves if f.data_path.startswith("pose.")
            ]
            assert len(curves) == 13
            for fc in curves:
                assert fc.modifiers[0].type == "CYCLES"
                near(fc.range()[1], 48 / 1.8)
                near(fc.evaluate(0), fc.evaluate(48 / 1.8))
                if obj["mode"] != "stand" and "hip" in fc.data_path:
                    angles = [fc.evaluate(i) for i in range(27)]
                    assert max(angles) - min(angles) > 0.45
                    assert (
                        sum(abs(fc.evaluate(i + 7) - a) > 0.01 for i, a in enumerate(angles)) >= 23
                    )
            path = Path(*obj["route"], radius=1.16 if obj["mode"] == "carry" else 0.38)
            paths.append(path)
            for f in (0, seconds * 24):
                s.frame_set(f)
                assert dist(obj.location[:2], path.at(f / 24)) < 1e-4
        clear = min(a.clearance(b, seconds) for a, b in combinations(paths, 2))
        assert clear >= 0
        keys = shots[name]["camera"]["keys"]
        minimum = min(
            dist(
                p.at(i / 24),
                [
                    x + (y - x) * (i / 24 - a["t"]) / (b["t"] - a["t"])
                    for x, y in zip(a["loc"][:2], b["loc"][:2])
                ],
            )
            for p in paths
            for a, b in pairwise(keys)
            for i in range(int(a["t"] * 24), int(b["t"] * 24) + 1)
        )
        assert minimum >= 6
        print(
            "PASS",
            name,
            len(group),
            "actors, swept clearance",
            clear,
            "camera min",
            minimum,
        )
    assert test_street.check_roll(s.objects["CK.Rick.teak"], 1.1, 26) == 1248
    for wheel in s.objects["CK.Cart.teak"].children:
        if "diameter" in wheel:
            fc = wheel.animation_data.action.fcurves[0]
            near(fc.evaluate(0), fc.evaluate(624))
    print("PASS moving rickshaw 1248 wheel intervals and stationary handcart")


def negative(s):
    def rejected(check):
        try:
            check()
        except AssertionError:
            return
        raise AssertionError("bad specimen accepted")

    for name, attr, value, check in [
        ("B08.trim", "location", (0, -0.02, 0), lambda: corridors(s)),
        ("B08.walllime", "location", (0.25, 0, 0), lambda: corridors(s)),
        ("P05.well", "location", (0, -0.3, 0), lambda: corridors(s)),
        ("P04", "scale", (1, 0.98, 1), lambda: flight(s, "P04", 0)),
        ("P05", "scale", (1, 1, 0.94), lambda: flight(s, "P05", -46)),
        ("B08.tower", "location", (0, 0, 1), lambda: chamber(s)),
        ("SH.1.28", "hide_render", True, lambda: t4_required.audit(s)),
        ("R05", "scale", (0.7, 1, 1), lambda: t4_required.sections(s.objects["R05"])),
    ]:
        o = s.objects[name]
        old = getattr(o, attr)
        if hasattr(old, "copy"):
            old = old.copy()
        setattr(o, attr, value)
        bpy.context.view_layer.update()
        rejected(check)
        setattr(o, attr, old)
        bpy.context.view_layer.update()
    obj = s.objects["P04"]
    old = obj["surface"]
    obj["surface"] = "water"
    rejected(lambda: dry(s))
    obj["surface"] = old
    print(
        "PASS rejected trim, open corner, shifted well, narrow P04, low P05, high tower, hidden marker, narrow R05 and water"
    )


def check(s, project):
    shots = {q["id"]: q for q in project.film["shots"]}
    for key, y in (("P04", 0), ("P05", -46)):
        flight(s, key, y)
    dry(s)
    chamber(s)
    corridors(s)
    arcade(s)
    actors(s, shots)
    negative(s)
    for name, frame, target in [
        ("S05", 575, (-24.5, 0, 5)),
        ("S06", 0, (-4, 0, 0.14)),
        ("S06", 624, (-4, 0, 0.14)),
    ]:
        pose(s, shots[name], frame)
        print(
            "P04 projection",
            name,
            frame,
            tuple(world_to_camera_view(s, s.camera, Vector(target))),
        )
    assert test_composition.chamber(s, shots["S07"])
    counts = test_composition.alley_hold(s, shots["S07"])
    assert len(counts) == 312 and min(counts) >= 120
    print("PASS Chikan geometry, composition and rejection checks")


def specimens(project):
    """Build at a local origin only. Never put the counterfactual on the terrace."""
    import tempfile
    from math import pi
    from pathlib import Path as FilePath

    from mathutils import Matrix

    from gzw.chikan import fit
    from gzw_bl import materials
    from gzw_bl.buildings import shophouse_old
    from gzw_bl.units import Site

    bpy.ops.wm.read_factory_settings(use_empty=True)
    site = Site(project, "chikan")
    materials.library(site.common)
    fronts = {}
    for name, side, a, b, front, e, top in shophouse_old.lots(site):
        if side < 0:
            continue
        key = "Fixture." + name
        fronts[key] = front
        half = (b - a) / 2
        shophouse_old.house(site, key, -half, half, 0, e, top, False, False)
        transform = Matrix.Translation((0, len(fronts) * 6, 0)) @ Matrix.Rotation(pi, 4, "Z")
        for obj in site.scene.objects:
            if obj.name == key or obj.name.startswith(key + "."):
                obj.matrix_world = transform
    assert len(fronts) == 40
    with tempfile.TemporaryDirectory() as tmp:
        path = str(FilePath(tmp) / "isolated.blend")
        assert bpy.ops.wm.save_as_mainfile(filepath=path) == {"FINISHED"}
        assert bpy.ops.wm.open_mainfile(filepath=path) == {"FINISHED"}
        overruns = []
        for key, front in fronts.items():
            (x0, x1), (a, b), _ = t4_required.bounds(bpy.context.scene.objects[key])
            near(x0, 0)
            near(x1, 12)
            near(b - a, 4.48)
            gap = -24.5 - (front + x1)
            assert fit(b - a, x1 - x0, 0) and gap < 0 and not fit(b - a, x1 - x0, gap)
            overruns.append(-gap)
        print(
            "PASS isolated east models",
            len(overruns),
            "reloaded 12 x 4.48 m, all rejected on site, bank overrun m",
            min(overruns),
            max(overruns),
        )
