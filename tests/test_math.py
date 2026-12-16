import json
import math
import subprocess
import sys

import pytest

from gzw.geo import bearing, heading_to_yaw, load_geojson_override, offset
from gzw.seeds import object_seed, rng_for
from gzw.sun import solar_position
from gzw.timing import timeline
from gzw.validate import validate


def test_total(project):
    shots = project.film["shots"]
    out = timeline(shots)
    assert sum(s["duration_s"] for s in shots) == 208
    assert sum(s["overlap_frames"] for s in shots) == 180
    assert out["total_frames"] == 4812 and out["duration_s"] == 200.5
    for a, b in zip(out["shots"], out["shots"][1:]):
        assert a["end_frame"] - b["start_frame"] == b["overlap_frames"]


@pytest.mark.parametrize("i,value", [(0, 1), (1, -1), (1, 240), (2, 239)])
def test_bad_transition(project, i, value):
    project.film["shots"][i]["overlap_frames"] = value
    with pytest.raises(ValueError):
        timeline(project.film["shots"])


def test_bad_cue(project):
    project.subtitles["cues"][1]["end_s"] = 11
    assert any(e.startswith("TIME") for e in validate(project))


@pytest.mark.parametrize("time,expected", [((9, 0), (30.3, 129)), ((10, 40), (45, 153))])
def test_sun(time, expected):
    assert solar_position(*time) == pytest.approx(expected, abs=1.5)


@pytest.mark.parametrize("heading,xy", [(0, (0, 1)), (90, (1, 0)), (180, (0, -1)), (270, (-1, 0))])
def test_compass(heading, xy):
    assert offset(0, 0, heading, 1) == pytest.approx(xy)
    assert heading_to_yaw(heading) == pytest.approx(-math.radians(heading))
    assert bearing(*xy) == pytest.approx(heading)


def test_seed_cross_process():
    value = object_seed("B01", 1932)
    other = subprocess.check_output(
        [sys.executable, "-c", "from gzw.seeds import object_seed; print(object_seed('B01',1932))"]
    )
    assert int(other) == value != object_seed("B02", 1932)
    assert rng_for("B01", 1932).random() == rng_for("B01", 1932).random()
    assert value != object_seed("B01", 1941)


@pytest.mark.parametrize(
    "kind,coords,ok",
    [
        ("LineString", [[0, 1], [1, 2]], True),
        ("Point", [2, 3, 4], True),
        ("Polygon", [[[0, 0], [1, 0], [1, 1], [0, 0]]], True),
        ("Point", [1], False),
        ("Point", [True, 2], False),
        ("Point", [1, float("inf")], False),
        ("LineString", [], False),
        ("Polygon", [[[0, 0], [1, 1], [2, 1], [1, 3]]], False),
    ],
)
def test_override(tmp_path, kind, coords, ok):
    p = tmp_path / "geo.json"
    g = {"type": kind, "coordinates": coords}
    feature = {"type": "Feature", "properties": {"id": "B01"}, "geometry": g}
    p.write_text(json.dumps({"type": "FeatureCollection", "features": [feature]}))
    if ok:
        assert load_geojson_override(p) == {"B01": g}
    else:
        with pytest.raises(ValueError):
            load_geojson_override(p)
    p.write_text(json.dumps({"type": "FeatureCollection", "features": [feature, feature]}))
    with pytest.raises(ValueError):
        load_geojson_override(p)


def test_invalid_solar_input():
    for h, m in [(24, 0), (-1, 0), (1, 60)]:
        with pytest.raises(ValueError):
            solar_position(h, m)


def test_invalid_angles():
    with pytest.raises(ValueError):
        heading_to_yaw(math.nan)
    with pytest.raises(ValueError):
        bearing(0, 0)


def test_subtitles_cannot_overlap(project):
    project.subtitles["cues"][4]["start_s"] = 7
    assert any(e.startswith("TIME") for e in validate(project))
