"""Integration checks against the original tables and file/CLI boundaries."""

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

from gzw.model import FILES, load_project
from gzw.schema import DATA, check_document, load_schema, read_yaml
from gzw.validate import validate


def test_index(original):
    report = next(Path("docs/research").glob("*.md")).read_text().replace("**", "").splitlines()
    ids = {m[1] for line in report if (m := re.match(r"^\| ((?:[EBRV]|S-[A-Z])\d\d) \|", line))}
    assert set(original.sources) == ids and len(ids) == 110
    for id, record in original.sources.items():
        assert report[record["line"] - 1].startswith(f"| {id} |")
        assert record["summary"] and record["assessment"]
    assert original.sources["E06"]["assessment"].startswith("U")
    assert original.sources["E07"]["assessment"].startswith("U")
    assert "未目视" in original.sources["S-P02"]["status"]


def test_spec_rows(legacy_story):
    original = legacy_story
    spec = Path("docs/SPEC.md").read_text().replace("**", "")
    rows = [
        [v.strip() for v in line.strip("|").split("|")]
        for line in spec.splitlines()
        if line.startswith("| S")
    ]
    shots = [row for row in rows if len(row) == 7]
    cues = [row for row in rows if len(row) == 3]
    assert len(shots) == len(original.film["shots"]) == 13
    assert len(cues) == len(original.subtitles["cues"]) == 17
    for row, s in zip(shots, original.film["shots"], strict=True):
        assert row[0] == s["id"] and row[2] == f"{s['duration_s']} s"
        assert row[3:] == [s[k] for k in ("action", "optics", "content", "transition")]
    for (id, t, caption), cue in zip(cues, original.subtitles["cues"], strict=True):
        assert cue["shot"] == id
        if id == "S99":
            assert caption == original.subtitles["credit_original"]
            assert t == "全程" and (cue["start_s"], cue["end_s"]) == (0, 12)
        else:
            assert t == f"{cue['start_s']}–{cue['end_s']}"
            assert caption == cue["text"]


def test_inventory(original, objects):
    assert [len(s["objects"]) for s in original.scenes.values()] == [30, 9, 22]
    assert len(objects) == 61
    assert {
        "R01",
        "R02",
        "R02x",
        "R02y",
        "R05",
        "R06",
        "R_dz",
        "R08",
        "R09",
        "B01",
        "B01c",
        "B01w",
        "T_B01",
        "B03",
        "B02",
        "B02w",
        "B06",
        "B06n",
        "B05",
        "B05f",
        "L_xy",
        "P04",
        "P05",
        "P_others",
        "B08",
        "W_sqa",
        "B_sqa",
        "Q_w",
        "Q_e",
        "SH",
        "L_sm",
    } <= objects.keys()
    assert objects["P04"]["evidence"]["dims"] == "C"
    assert objects["P05"]["evidence"]["dims"] == "A"
    assert [objects[k]["params"]["steps"] for k in ["P04", "P05"]] == [36, 36]
    assert objects["B01"]["transform"] == {"loc": [-31, 25.5, 0], "heading_deg": 180}
    assert objects["B08"]["params"]["bounds"] == [-24, -4, 1.2, 19.2]
    assert (
        objects["steamer_1"]["transform"]["loc"][0] - objects["shore"]["transform"]["loc"][0] == 714
    )
    assert objects["R09"]["params"]["route_length"] == 12000
    assert objects["R09"]["params"]["segment_length"] == 600
    assert all(
        o["params"].get("shots") == ["S04a"]
        for o in objects.values()
        if o["kind"] == "vehicle.bus_1930s"
    )
    assert not validate(original)


def test_every_document():
    validator = load_schema()
    assert set(FILES) == {p.stem for p in DATA.glob("*.yaml")}
    for name in FILES:
        validator.validate(read_yaml(DATA / (name + ".yaml")))


@pytest.fixture(scope="module")
def validator():
    return load_schema()


@pytest.mark.parametrize(
    "coords",
    [
        [1, 2],
        [1, 2, 3, 4],
        [0, "east", 0],
        [True, 0, 0],
        [0, None, 0],
        [float("nan"), 1, 0],
        [1, float("inf"), 0],
    ],
)
def test_coordinates(project, objects, validator, coords):
    objects["B01"]["transform"]["loc"] = coords
    with pytest.raises(ValueError):
        check_document(validator, project.scenes["xiying"], "region", "xiying")


@pytest.mark.parametrize(
    "field,bad",
    [
        ("sources", []),
        ("year_range", [1913]),
        ("year_range", [1932, "1945"]),
        ("evidence", {"dims": "X"}),
        ("transform", {"loc": [0, 0, 0], "heading_deg": 360}),
        ("id", ""),
        ("tags", ["a", "a"]),
    ],
)
def test_invalid_record(project, objects, validator, field, bad):
    objects["B01"][field] = bad
    with pytest.raises(ValueError):
        check_document(validator, project.scenes["xiying"], "region", "xiying")


def test_bad_file(tmp_path):
    shutil.copytree(DATA, tmp_path / "data")
    p = tmp_path / "data/common.yaml"
    p.write_text(p.read_text() + "year: 1941\n")
    with pytest.raises(ValueError, match="重复键"):
        load_project(tmp_path / "data")


def test_cyclic_yaml(tmp_path, validator):
    p = tmp_path / "common.yaml"
    p.write_text("loop: &loop [*loop]")
    with pytest.raises(ValueError, match="循环"):
        check_document(validator, read_yaml(p), "common", "common")


@pytest.mark.parametrize(
    "case,marker",
    [
        ("valid", "数据校验通过"),
        ("year", "H01"),
        ("forbidden", "H02"),
        ("invalid", "DATA"),
        ("missing", "DATA"),
        ("unknown", "REF"),
    ],
)
def test_cli(tmp_path, case, marker):
    data = tmp_path / "data"
    shutil.copytree(DATA, data)
    path = data / "xiying_1932.yaml"
    if case == "missing":
        path.unlink()
    elif case == "invalid":
        path.write_text("a: [")
    elif case in ("forbidden", "unknown"):
        scene = read_yaml(path)
        if case == "forbidden":
            scene["objects"][0]["tags"].append("NANHUA")
        else:
            scene["objects"][0]["sources"] = ["E99"]
        path.write_text(yaml.safe_dump(scene, allow_unicode=True))
    out = tmp_path / "result"
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "gzw.validate",
            "--year",
            "1941" if case == "year" else "1932",
            "--data",
            str(data),
            "--out",
            str(out),
        ],
        check=False,
        capture_output=True,
        text=True,
    )
    assert result.returncode == (0 if case == "valid" else 1)
    assert marker in result.stdout + result.stderr
    report = (out / "validation_report.md").read_text()
    assert "未运行 Blender" in report
    if case == "valid":
        assert json.loads((out / "timeline.json").read_text())["total_frames"] == 4812
    else:
        assert marker in report and "通过" not in report
        assert not (out / "timeline.json").exists()
