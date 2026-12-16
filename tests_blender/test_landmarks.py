"""Independent dimensions from reloaded, evaluated Blender geometry and historical anchors."""

import bpy
from mathutils import Vector

from gzw_bl import instancing

# Historical footprints (world X, Y) exclude stairs, overhangs, buttresses and applied trim.
EXPECTED = {
    "B01": ("E08", -31, 25.5, 180, 30, 21, 11.4, 15.75),
    "B02": ("E09", -24, -20, 0, 22, 16, 9.2, 11),
    "B03": ("E10", -24, 60, 90, 12, 42, 5.5, 7),
    "B05": ("E12", -580, 0, 90, 38, 16, 10, 16),
    "B06": ("E12", -262, 15, 180, 18, 14, 13.5, 14),
}


def extent(obj):
    corners = [obj.matrix_world @ Vector(v) for v in obj.bound_box]
    return [(min(a), max(a)) for a in zip(*corners)]


def close(x, y, tol=0.0001):
    assert abs(x - y) < tol, (x, y)


def span(axis):
    return axis[1] - axis[0]


def check_landmark(scene, key, row):
    obs = scene.objects
    source, x, y, heading, width, depth, eave, top = EXPECTED[key]
    assert row["evidence"]["existence"] == row["evidence"]["form"] == "A"
    assert row["year_range"][0] <= 1932 <= row["year_range"][1]
    assert row["transform"]["loc"][:2] == [x, y] and row["transform"]["heading_deg"] == heading
    assert source in row["sources"]
    objects = bpy.data.collections[key + ".architecture"].objects
    assert len(objects) > 4
    for obj in objects:
        assert obj["source_id"] == key and obj["form"] in ("A", "U")
        assert obj["sources"].split(",") == row["sources"]
        assert obj["location_grade"] == row["evidence"]["location"]
        assert obj.type == "MESH"
    base = obs[key + (".podium" if key == "B03" else ".plinth")]
    assert base["form"] == "A"
    a, b, _ = extent(base)
    close(sum(a) / 2, x)
    close(sum(b) / 2, y)
    close(span(a), width)
    close(span(b), depth)
    ground = obs["land_xy"].ray_cast((x, y, 60), (0, 0, -1))[1].z
    close(extent(obs[key + (".string" if key == "B05" else ".cornice")])[2][1] - ground, eave)
    close(extent(obs[key + (".tower" if key == "B01" else ".roof")])[2][1] - ground, top)
    if key != "B05":
        assert any(".louvre." in o.name and o.modifiers["Repeat"].count >= 10 for o in objects)
    if key == "B01":
        assert 11 <= eave <= 12 and 15 <= top <= 16.5
        close(span(extent(obs["B01.landing"])[0]), 6)
        close(extent(obs["B01.landing"])[2][1] - ground, 3.2)
        shaft = [v.co for v in obs["B01.shaft"].data.vertices[:8]]
        close(max(v.x for v in shaft) - min(v.x for v in shaft), 4.2)
        close(max(v.y for v in shaft) - min(v.y for v in shaft), 4.2)
        assert len([o for o in objects if o.name.startswith("B01.dial")]) == 4
        for side in ["", ".E"]:
            assert len(obs["B01.balusters" + side].data.vertices) > 1000
        close(extent(obs["B01.walllime"])[1][0] - 15, 2.8)
        close(-16 - extent(obs["B01.walllime.E"])[0][1], 2.8)
        assert obs["B01.tower"]["form"] == obs["B01.roof"]["form"] == "U"
        for sign in (-1, 1):
            close(extent(obs["B01.sideSteps" + str(sign)])[2][1] - ground, 0.395)
    elif key == "B02":
        assert 8.5 <= eave <= 10
        close(-12 - extent(obs["B02.walllime.N"])[1][1], 3.2)
        close(-13 - extent(obs["B02.walllime.E"])[0][1], 3.2)
        assert "B02.rails.N" in obs and "B02.rails.E" in obs
        assert obs["B02.roof"]["form"] == "U"
    elif key == "B03":
        close(span(extent(obs["B03.spandrels.E"])[1]), 42)
        for side in ("", ".W", ".N"):
            assert "B03.arches" + side in obs and "B03.frames" + side in obs
        assert (
            len([o for o in objects if ".barrel." in o.name and o.modifiers[0].count == 150]) == 2
        )
    elif key == "B05":
        for sign in (-1, 1):
            tip = extent(obs[f"B05.spire{sign}.E"])
            cx = sum(tip[0]) / 2
            close(cx, -563.5)
            close(sum(tip[1]) / 2, sign * 5.5)
            close(tip[2][1] - obs["land_xy"].ray_cast((cx, sign * 5.5, 60), (0, 0, -1))[1].z, 28)
            # 4.5 m tower core plus the 0.5 m walls containing the two window reveals.
            core = extent(obs[f"B05.tower{sign}.E"])
            close(-561 - core[0][0], 5)
            close(max(abs(v - sign * 8) for v in core[1]), 5)
        assert obs["B05.buttress"]["surface"] == "lime"
        for mode in ["gray", "trial"]:
            a, b = [
                bpy.data.materials[mode + "." + s].diffuse_color[:]
                for s in ("glassAmber", "glassBlue")
            ]
            assert (a == b) == (mode == "gray")
    else:
        arches = [o for o in objects if o.name.startswith("B06.portal")]
        assert len(arches) == 5 and all(o["surface"] == "granite" for o in arches)
        assert len([o for o in objects if o.name.startswith("B06.column")]) == 2
        assert not row["params"]["bullet_holes"]
        assert "B06.hood" in obs and "B06.well" in obs
        for name in ("timber", "frames", "doors"):
            assert extent(obs["B06." + name])[1][0] - 8 >= 0.5
    print(
        "PASS", key, source, "footprint", width, depth, "eave", eave, "tower/roof", top, flush=True
    )


def check(scene, rows):
    for key in EXPECTED:
        check_landmark(scene, key, rows[key])
    obs = scene.objects
    for key, h in [("B01w", 1.6), ("B02w", 1.6), ("B05f", 1.5)]:
        coords = rows[key]["transform"]["loc"]
        z = obs["land_xy"].ray_cast((*coords[:2], 60), (0, 0, -1))[1].z
        close(max(extent(o)[2][1] for o in obs if o.get("source_id") == key) - z, h)
    close(extent(obs["B01w.wall"])[1][0], 6.88)
    close(extent(obs["B02w.wall"])[1][1], -6.88)
    assert obs["B05f.iron"]["form"] == "B"
    fills = [o for o in obs if o.get("source_id") == "L_xy"]
    assert (
        sum(o.name.endswith(".wall") for o in fills)
        == 2 * sum(o.name.endswith(".veranda") for o in fills)
        > 0
    )
    assert all(o["form"] == "U" for o in fills)
    for distance, level in [(109, 3), (110, 2), (179, 2), (180, 1)]:
        scene.camera.location = (-31 + distance, 25.5, 5)
        instancing.select(scene)
        assert {o["detail"] for o in obs if o.get("source_id") == "B01" and not o.hide_render} == (
            {1} if level == 1 else set(range(2, level + 1))
        )
    print("PASS walls, B05f fence, 50% verandas, LOD boundaries")


def check_rejections(scene, rows):
    """Perturb each real loaded landmark in isolation, then restore before the next test."""
    from copy import deepcopy

    def reject(key, row):
        try:
            check_landmark(scene, key, row)
        except AssertionError:
            return
        raise AssertionError("Unexpected landmark acceptance: " + key)

    for key in EXPECTED:
        altered = deepcopy(rows[key])
        altered["sources"].remove(EXPECTED[key][0])
        reject(key, altered)
        obj = scene.objects[key + (".podium" if key == "B03" else ".plinth")]
        try:
            obj.scale.x = 1.02
            bpy.context.view_layer.update()
            reject(key, rows[key])
        finally:
            obj.scale.x = 1
            bpy.context.view_layer.update()
    print("PASS rejected missing source and 2% footprint drift on each of five landmarks")
