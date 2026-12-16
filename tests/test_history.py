"""Every rule is exercised against the real dataset plus a single targeted mutation."""

from copy import deepcopy

import pytest

from gzw.validate import validate

CASES = [
    ("H01", "B01", "year_range", [1933, 1945]),
    ("H02", "B01", "id", "NANHUA"),
    ("H03", "shore", "kind", "structure.T_PIER"),
    ("H04", "steamer_1", "transform.loc", [116, 0, 0]),
    ("H05", "P04", "params.dry", False),
    ("H06", "B06", "params.height", 16.51),
    ("H07", "Q_e", "params.height", 13.01),
    ("H08", "R02", "params.surface", "asphalt"),
    ("H09", "B02", "params.house_number", 1),
    ("H10", "B02", "tags", ["japanese_army"]),
    ("H11", "rick_xy", "kind", "vehicle.motorcycle"),
    ("H12", "T_xy", "kind", "tree.casuarina"),
    ("H13", "B06", "params.bullet_holes", True),
    ("H14", "@S04a", "region", "xiying"),
    ("H15", "@S06", "camera.keys.1.loc", [-5, 0, 3.01]),
    ("H16", "@S02", "daylight", False),
    ("H17", "R06", "name_today", "东堤路"),
    ("H18", "Q_e", "params.style", "满洲窗"),
    ("H19", "R02", "params.width", 12),
    ("H20", "bus", "params.count", 2),
]


@pytest.mark.parametrize("code,target,path,bad", CASES, ids=[c[0] for c in CASES])
def test_rule_pair(project, objects, code, target, path, bad):
    assert validate(project) == []
    nodes = {**objects, **{"@" + s["id"]: s for s in project.film["shots"]}}
    node = nodes[target]
    keys = path.split(".")
    for part in keys[:-1]:
        node = node[int(part) if part.isdigit() else part]
    node[keys[-1]] = bad
    assert any(e.startswith(code + " ") for e in validate(project))


@pytest.mark.parametrize(
    "code,token",
    [
        ("H02", "NANHUA"),
        ("H02", "JINGHUA"),
        ("H02", "NANTIAN"),
        ("H02", "CHANGQIAO_PIER"),
        ("H03", "T_PIER"),
        ("H03", "MILITARY_PIER_1902"),
        ("H03", "ARSENAL_PIER"),
        ("H03", "DRY_DOCK"),
    ],
)
@pytest.mark.parametrize("field", ["id", "kind", "tags"])
def test_id_kind_tag(project, objects, code, token, field):
    objects["L_xy"][field] = (
        [token] if field == "tags" else "building." + token if field == "kind" else token
    )
    assert any(e.startswith(code) for e in validate(project))


@pytest.mark.parametrize(
    "key,param,value",
    [
        ("B01", "height", 15),
        ("B01", "height", 16.5),
        ("B01", "eaves", 11),
        ("B01", "eaves", 12),
        ("B02", "eaves", 8.5),
        ("B02", "eaves", 10),
        ("B08", "height", 13),
        ("B08", "height", 14.5),
        ("B08", "eaves", 9),
        ("B08", "eaves", 10),
        ("T_B01", "height", 16),
        ("Q_e", "height", 13),
        ("R02", "width", 8),
        ("R02", "width", 10),
        ("R05", "width", 3),
        ("R05", "width", 5),
        ("P04", "drop", 4.95),
        ("P04", "drop", 5.05),
    ],
)
def test_inclusive_limits(project, objects, key, param, value):
    objects[key]["params"][param] = value
    assert not validate(project)


def test_boundary(project, objects):
    objects["B01"]["year_range"] = [1932, 1932]
    objects["steamer_1"]["transform"]["loc"][0] = 516
    project.film["shots"][1]["camera"]["keys"][0]["loc"][2] = 3
    assert not validate(project)
    objects["steamer_1"]["transform"]["loc"][0] = 515.999
    assert any(e.startswith("H04") for e in validate(project))


@pytest.mark.parametrize(
    "key,field,wrong,code",
    [
        ("P05", "steps", 35, "DIM"),
        ("P04", "drop", 4.94, "DIM"),
        ("R05", "width", 5.01, "DIM"),
        ("B01", "eaves", 10.9, "H06"),
        ("B08", "height", 14.51, "H07"),
        ("T_ck", "height_range", [10, 16.1], "H07"),
        ("T_xy", "height_range", [10, 16.1], "H06"),
        ("P04", "docked", True, "H05"),
        ("steamer_1", "anchored", False, "H04"),
        ("B06", "sign", {"text": "银行"}, "H09"),
        ("B06", "windows", "后装玻璃窗", "H13"),
        ("B02", "decor", "日本旗", "H10"),
        ("B01", "material", "PVC", "H11"),
        ("R01", "marking", "现代路缘石", "H08"),
        ("R05", "equipment", "消防栓", "H08"),
        ("Q_e", "decoration", "开平碉楼", "H18"),
        ("R02", "plaza", True, "H19"),
        ("bus", "shots", ["S02"], "H20"),
    ],
)
def test_counterexamples(project, objects, key, field, wrong, code):
    objects[key]["params"][field] = wrong
    assert any(e.startswith(code) for e in validate(project))


def test_duplicate_object_across_regions(project, objects):
    objects["SH"]["id"] = "B01"
    assert any(e.startswith("ID") for e in validate(project))


@pytest.mark.parametrize("source", ["E99", "S-P99", "V99", "R99", "B99"])
def test_source(project, objects, source):
    objects["R01"]["sources"].append(source)
    assert any(source in e for e in validate(project))


def test_second_motor_vehicle(project, objects):
    bus = deepcopy(objects["bus"])
    bus["id"] = "another"
    project.scenes["xichi_road"]["objects"].append(bus)
    assert any(e.startswith("H20") for e in validate(project))


def test_no_boats_or_water(project, objects):
    project.scenes["chikan"]["objects"].append(dict(objects["sea"], id="flood"))
    assert any(e.startswith("H05") for e in validate(project))


def test_prison(project, objects):
    original = dict(
        objects["L_xy"],
        id="B04",
        kind="building.prison",
        params={"height": 6, "length": 70, "arches": 18, "roof": "类歇山顶"},
        uncertain_params=[],
    )
    project.scenes["xiying"]["objects"].append(original)
    assert not validate(project)
    original["params"].update(length=37, roof="平顶")
    assert any(e.startswith("H13") for e in validate(project))


def test_text(project):
    for i in [0, -1]:
        project.film["shots"][i]["text"] = "示意图"
    assert not validate(project)
    project.film["shots"][2]["text"] = "船名"
    assert any(e.startswith("H09") for e in validate(project))


@pytest.mark.parametrize("bad", ["湛江市", "湛江", "今湛江市", "今湛江与湛江"])
def test_anachronism(project, bad):
    project.subtitles["cues"][0]["text"] = bad
    assert any(e.startswith("H10") for e in validate(project))


def test_wrong_year(project):
    assert any(e.startswith("H01") for e in validate(project, 1941))


def test_night(project):
    project.common["sun"]["chikan"] = "02:00"
    assert any(e.startswith("H16") for e in validate(project))


@pytest.mark.parametrize(
    "tag",
    [
        "现代路缘石",
        "现代公交车",
        "LED",
        "塑料",
        "大王椰子",
        "木麻黄",
        "开平碉楼",
        "夜景",
        "日本旗",
        "橘红漆",
        "后装玻璃窗",
    ],
)
def test_banned_tags(project, objects, tag):
    objects["B03"]["tags"].append(tag)
    assert validate(project)


def test_vehicle_whitelist(project, objects):
    objects["rick_xy"]["kind"] = "vehicle.unknown"
    assert any(e.startswith("H11") for e in validate(project))


def test_missing_walls(project, objects):
    project.scenes["xiying"]["objects"].remove(objects["B02w"])
    assert any(e.startswith("H19") for e in validate(project))


def test_region_vehicle(project, objects):
    project.scenes["xichi_road"]["objects"].remove(objects["bus"])
    project.scenes["chikan"]["objects"].append(objects["bus"])
    assert any(e.startswith("H20") for e in validate(project))


def test_modern_caption(project):
    project.subtitles["cues"][3]["text"] = "中山二路"
    assert any(e.startswith("H10") for e in validate(project))


def test_height_and_width_ranges(project, objects):
    objects["R05"]["params"]["width_range"] = [3, 6]
    objects["kiln"]["params"]["height"] = 9
    assert len([e for e in validate(project) if e.startswith("DIM")]) == 2


@pytest.mark.parametrize(
    "key,param,bad,code",
    [
        ("B05", "towers", 1, "H06"),
        ("steamer_1", "docked", True, "H04"),
        ("steamer_1", "flag", True, "H04"),
        ("P_others", "water", True, "H05"),
        ("ox", "shots", ["S04a"], "H14"),
        ("R02", "centerline", [[0, 0], [0, 0]], "RANGE"),
        ("B08", "bounds", [-4, -24, 1.2, 19.2], "RANGE"),
    ],
)
def test_layout_errors(project, objects, key, param, bad, code):
    objects[key]["params"][param] = bad
    assert any(e.startswith(code) for e in validate(project))


def test_nested_shot_text(project):
    project.film["motion"]["other"] = {"text": "船名"}
    assert any(e.startswith("H09") for e in validate(project))


def test_wrong_street_in_s02(project):
    project.subtitles["cues"][3]["text"] = "延安路 1 号"
    assert any(e.startswith("H10") for e in validate(project))


def test_no_georeferenced_positions(original):
    assert all(o["evidence"]["location"] in ("C", "U") for _, o in original.objects())
