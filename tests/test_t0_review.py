"""T0 review regressions at the schema, in-memory and CLI boundaries."""

import shutil
import subprocess
import sys

import pytest
import yaml

from gzw.schema import DATA, check_document, load_schema, read_yaml
from gzw.validate import validate


@pytest.fixture(scope="module")
def schema():
    return load_schema()


@pytest.mark.parametrize(
    "field",
    [
        "size",
        "floors",
        "base",
        "bays_front",
        "center_bays",
        "center_projecting",
        "east_facade",
        "stairs",
        "stair_access",
        "stair_material",
        "stair_rail",
        "platform",
        "veranda",
        "veranda_floors",
        "veranda_full_length",
        "veranda_support",
        "rail",
        "roof_form",
        "slope",
        "tower",
        "tower_position",
        "clock_faces",
        "tower_cap",
    ],
)
def test_b01_missing(project, objects, schema, field):
    obj = objects["B01"]
    obj["params"].pop(field, None)
    # Do not let the U-field list be the sole protection against removal.
    if field in obj["uncertain_params"]:
        obj["uncertain_params"].remove(field)
    assert any("B01" in e and field in e for e in validate(project))
    with pytest.raises(ValueError, match=field):
        check_document(schema, project.scenes["xiying"], "region", "xiying")


@pytest.mark.parametrize(
    "field,bad",
    [
        ("stairs", "直梯"),
        ("rail", ""),
        ("clock_faces", 1),
        ("floors", [3.2, 4.2]),
        ("veranda_floors", [1, 2]),
        ("veranda_full_length", False),
        ("veranda_support", "玻璃"),
        ("tower", [3, 4]),
        ("tower", [0, 0]),
        ("tower_cap", " "),
        ("bays_front", 2),
        ("center_bays", 0),
        ("platform", 0),
        ("veranda", -1),
        ("east_facade", False),
    ],
)
def test_b01_shape(project, objects, field, bad):
    objects["B01"]["params"][field] = bad
    assert any("B01" in e for e in validate(project))


def test_b01_alternative(project, objects):
    objects["B01"]["params"].update(veranda_support="方柱", bays_front=9)
    assert not validate(project)


@pytest.mark.parametrize("key", ["P04", "P05"])
@pytest.mark.parametrize(
    "field,bad",
    [
        ("length", 20.51),
        ("width", 2.34),
        ("drop", 5.051),
        ("steps", 37),
        ("riser", 0.2),
        ("x_range", [-24, -4]),
        ("landings", [1, 3]),
        ("length", None),
        ("width", None),
        ("riser", None),
    ],
)
def test_pier_dimensions(project, objects, key, field, bad):
    p = objects[key]["params"]
    if bad is None:
        del p[field]
    else:
        p[field] = bad
    assert any(e.startswith("DIM") and key in e for e in validate(project))


@pytest.mark.parametrize(
    "key,field,bad",
    [
        ("vendors", "count", [5, 3]),
        ("skiffs", "count", [6, 4]),
        ("palm_B01", "count", [2, 1]),
        ("bus", "count", [2, 1]),
        ("junk_1", "batten_sails", [2, 1]),
        ("pole_xy", "wires", [4, 2]),
        ("P04", "landings", [2, 1]),
        ("L_xy", "floors", [2, 1]),
    ],
)
def test_quantity_order(project, objects, key, field, bad):
    objects[key]["params"][field] = bad
    assert any(e.startswith("RANGE") and field in e for e in validate(project))


@pytest.mark.parametrize("value", [3, [3, 3], [3, 5]])
def test_count_valid(project, objects, value):
    objects["vendors"]["params"]["count"] = value
    assert not validate(project)


@pytest.mark.parametrize("value", [[1], [3, 4, 5], [0, 1], [True, 2], [1.5, 2]])
def test_count_type(project, objects, schema, value):
    objects["vendors"]["params"]["count"] = value
    with pytest.raises(ValueError, match="count"):
        check_document(schema, project.scenes["xiying"], "region", "xiying")


def test_common_quantities(project):
    project.common["people"]["patrol_count"] = [2, 1]
    project.common["vehicles"]["junk_flatbottom"]["batten_sails"] = [2, 1]
    assert len([e for e in validate(project) if e.startswith("RANGE")]) == 2


@pytest.mark.parametrize(
    "code,caption",
    [
        ("H01", "1941 年的赤坎"),
        ("H02", "南华大酒店"),
        ("H02", "京华酒店"),
        ("H02", "南天酒店"),
        ("H02", "长桥码头"),
        ("H02", "NANHUA"),
        ("H03", "T 形深水码头"),
        ("H03", "军港栈桥"),
        ("H08", "沥青路面"),
        ("H09", "门牌 １２ 号"),
        ("H09", "霞飞大马路三号"),
        ("H10", "（中山二路，今民主路）"),
        ("H10", "（今民主路和延安路）"),
        ("H10", "日本国旗"),
        ("H10", "日 军"),
        ("H10", "今湛江 市"),
        ("H10", "japanese_army"),
        ("H10", "湛江市城建志"),
        ("H10", "民主路"),
        ("H11", "现代公交"),
        ("H12", "大王椰子"),
        ("H13", "银行弹孔"),
        ("H16", "夜景"),
        ("H17", "西营海边街"),
        ("H18", "满洲窗"),
        ("H19", "广场"),
    ],
)
def test_caption_bans(project, code, caption):
    project.subtitles["cues"][1]["text"] = caption
    assert any(e.startswith(code + " ") and "S01a" in e for e in validate(project))


@pytest.mark.parametrize(
    "index,addition,code",
    [
        (0, " ／ 现在的湛江", "H10"),
        (3, " ／ 椹川大道", "H10"),
        (4, " ／ 门牌 2 号", "H09"),
        (14, " ／ 东堤路", "H17"),
        (-1, " ／ 长桥码头", "H02"),
    ],
)
def test_caption_exceptions_are_local(project, index, addition, code):
    project.subtitles["cues"][index]["text"] += addition
    assert any(e.startswith(code + " ") for e in validate(project))


def test_credit_metadata_only(project):
    assert not validate(project)
    project.subtitles["cues"][-1]["text"] = project.subtitles["credit_original"]
    assert any(e.startswith("H10 S99") for e in validate(project))


@pytest.mark.parametrize(
    "name,key,field,bad,marker",
    [
        ("xiying_1932", "B01", "stairs", None, "stairs"),
        ("chikan_1932", "P04", "width", 2.36, "P04"),
        ("xiying_1932", "vendors", "count", [5, 3], "RANGE"),
        ("subtitles_zh", "S07", "text", "南华大酒店", "H02"),
    ],
)
def test_review_cli(tmp_path, name, key, field, bad, marker):
    root = tmp_path / "data"
    shutil.copytree(DATA, root)
    path = root / f"{name}.yaml"
    data = read_yaml(path)
    if "objects" in data:
        node = next(o["params"] for o in data["objects"] if o["id"] == key)
    else:
        node = next(o for o in data["cues"] if o["shot"] == key)
    if bad is None:
        del node[field]
    else:
        node[field] = bad
    path.write_text(yaml.safe_dump(data, allow_unicode=True), encoding="utf-8")
    out = tmp_path / "out"
    out.mkdir()
    (out / "timeline.json").write_text("stale")
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "gzw.validate",
            "--year",
            "1932",
            "--data",
            str(root),
            "--out",
            str(out),
        ],
        check=False,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 1 and marker in result.stderr
    assert key in result.stderr
    assert marker in (out / "validation_report.md").read_text()
    assert not (out / "timeline.json").exists()


@pytest.mark.parametrize("field", ["bays_front", "roof_form", "tower_cap"])
def test_gov_house_unknowns_remain_declared(project, objects, schema, field):
    objects["B01"]["uncertain_params"].remove(field)
    with pytest.raises(ValueError, match="B01"):
        check_document(schema, project.scenes["xiying"], "region", "xiying")


@pytest.mark.parametrize("key", ["P04", "P05"])
@pytest.mark.parametrize("drop", [4.95, 5, 5.05])
def test_pier_boundary(project, objects, key, drop):
    objects[key]["params"].update(drop=drop, riser=5 / 36)
    assert not validate(project)


@pytest.mark.parametrize("field,bad", [("floors", [1.5, 2]), ("floors", [2, 3]), ("floors", [1])])
def test_fill_storey_count(project, objects, schema, field, bad):
    objects["L_xy"]["params"][field] = bad
    with pytest.raises(ValueError, match="L_xy"):
        check_document(schema, project.scenes["xiying"], "region", "xiying")


@pytest.mark.parametrize(
    "index,code,caption",
    [
        (0, "H01", "1931 年广州湾"),
        (1, "H01", "１９３９ 年酒店开业"),
        (3, "H10", "右：公使署旧址　左：延安路 1 号 ／ 错用其他字幕的例外"),
        (14, "H10", "海边街（中山二路，今民主路）"),
        (15, "H10", "海边街（克兰满索路，今民主路）"),
        (16, "H10", "今广东湛江市文保资料"),
        (14, "H02", "海边街（今民主路，南华酒店）"),
        (1, "H09", "门牌号：一百二十号"),
        (16, "DATA", "　 "),
    ],
)
def test_specific_cues(project, index, code, caption):
    project.subtitles["cues"][index]["text"] = caption
    assert any(e.startswith(code + " ") for e in validate(project))


@pytest.mark.parametrize(
    "caption",
    [
        "四号古码头",
        "参照五号码头实测",
        "今广东湛江",
        "今湛江地方城建志",
        "广州湾商会会馆（1925 年落成）",
    ],
)
def test_allowed_caption(project, caption):
    project.subtitles["cues"][1]["text"] = caption
    assert not validate(project)
