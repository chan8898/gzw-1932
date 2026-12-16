"""D remains pinned. Validate the sampled camera, edit, review handles and subtitle exports."""

import itertools
import json
from copy import deepcopy
from math import dist
from pathlib import Path

import pytest

from gzw.camera import sample
from gzw.edit import cues, indices, layers
from gzw.schema import read_yaml
from gzw.timing import timeline
from scripts.grade import filters, flashes
from scripts.make_subtitles import write
from scripts.t5_seam import check_motion, pair


@pytest.fixture
def sequence(original):
    return {q["id"]: q for q in original.film["shots"]}


@pytest.mark.parametrize(
    "name",
    [
        "S01a",
        "S01b",
        "S02",
        "S03a",
        "S03b",
        "S03c",
        "S04a",
        "S04b",
        "S05",
        "S06",
        "S07",
    ],
)
def test_continuity(sequence, name):
    q = sequence[name]
    n = q["duration_s"] * 24
    keys = indices(name, n)
    assert len(keys) == len(set(keys)) == 24 and {0, n // 2, n - 1} <= set(keys)
    path = [sample(q, f) for f in range(n + 1)]
    for a, b in itertools.pairwise(path):
        assert dist(a[0], b[0]) < 0.08 and abs((b[1] - a[1] + 180) % 360 - 180) < 5
        assert abs(a[3]) <= 0.30001


def test_handles(sequence):
    before = sequence["S06"]
    after = sequence["S07"]
    for i in range(18):
        assert sample(before, 942 + i) == sample(after, i)
    last = sample(after, 623)
    assert dist(last[0], (10.2, -2.65, 1.6)) < 1e-6 and last[1] % 360 == 300
    assert last[4:] == (0.2, 18, 5.6, 28)
    assert sample(before, 0)[:2] == sample(sequence["S05"], 575)[:2]


def test_approved_frames(original):
    cut = timeline(original.film["shots"])
    for f in range(4812):
        sources = layers(cut, f)
        assert sum(s[2] for s in sources) == pytest.approx(1)
        assert all(0 < s[2] <= 1 for s in sources)
        if 3900 <= f < 3918:
            assert [s[:2] for s in sources] == [("S06", f - 2958), ("S07", f - 3900)]
    assert sum(len(layers(cut, f)) == 2 for f in range(4812)) == 180


@pytest.mark.parametrize("fault", ["missing", "out", "overlap"])
def test_broken_edit(original, fault):
    cut = timeline(original.film["shots"])
    if fault == "missing":
        cut["shots"].pop(-2)
    elif fault == "overlap":
        cut["shots"][-2]["overlap_frames"] = 17
    with pytest.raises(ValueError):
        layers(cut, {"missing": 4000, "overlap": 3900, "out": 4812}[fault])


@pytest.mark.parametrize(
    "field",
    [
        "camera",
        "rotation_xyz_rad",
        "shift_y",
        "lens_mm",
        "focus",
        "actor_frame",
        "fstop",
        "pixels",
        "manifest",
    ],
)
def test_pair_rejection(field):
    record = json.loads(Path("docs/T4M_RENDER.json").read_text())["frames"][
        "S06_gray_smoke_0942.png"
    ]
    record["params"].update(focus=6, actor_frame=0, fstop=4)
    other = deepcopy(record)
    pair(record, other)
    if field == "pixels":
        other["sha256"] = "not the same"
    else:
        other["params"][field] = None
    with pytest.raises(ValueError):
        pair(record, other)


@pytest.mark.parametrize(
    "key", ["camera", "shift_y", "focus", "lens_mm", "rotation_xyz_rad"]
)
def test_jump(key):
    start = {
        "camera": [0, 0, 1.6],
        "rotation_xyz_rad": [0, 0, 0],
        "shift_y": 0,
        "lens_mm": 28,
        "focus": 6,
        "fstop": 4,
    }
    end = {**start, "camera": [0.03, 0, 1.6]}
    check_motion([start, end])
    end[key] = [1, 0, 0] if isinstance(end[key], list) else 50
    with pytest.raises(ValueError):
        check_motion([start, end])


def test_srt(original, tmp_path):
    write(original, tmp_path)
    chunks = (tmp_path / "gzw_1932.srt").read_text().strip().split("\n\n")
    assert len(chunks) == 17
    for (_, _, text), chunk in zip(cues(original), chunks, strict=True):
        lines = chunk.splitlines()[2:]
        assert "".join(lines) == text
        assert all(sum("\u4e00" <= c <= "\u9fff" for c in row) <= 22 for row in lines)
    assert "00:03:20,500" in chunks[-1]
    assert "00:02:17,250" in chunks[12]


def test_caption_lock(project, tmp_path):
    project.subtitles["cues"][0]["text"] += "！"
    with pytest.raises(ValueError):
        write(project, tmp_path)


def test_bad_caption(project):
    project.subtitles["cues"][0]["end_s"] = 11
    with pytest.raises(ValueError):
        cues(project)


def test_treatment():
    cfg = read_yaml(Path("data/grade.yaml"))
    events = list(flashes(cfg, 4812, 1932))
    assert events == list(flashes(cfg, 4812, 1932))
    assert all(48 <= b - a <= 96 for (a, _), (b, _) in itertools.pairwise(events))
    assert {v for _, v in events} == {-0.015, 0.015}
    assert ".7152" in filters(cfg, "bw", 4812, 1932)
    assert "s=0.55" in filters(cfg, "color", 4812, 1932)
    with pytest.raises(ValueError):
        filters(cfg, "wrong", 4812, 1932)


@pytest.mark.parametrize(
    "key,bad",
    [
        ("trial_saturation", 1),
        ("grain", 35),
        ("curves", "none"),
        ("timeline_fps", 25),
        ("animatic_fps", 10),
        ("spacing_s", [1, 3]),
        ("crf", 25),
    ],
)
def test_grade_schema(project, key, bad):
    from gzw.schema import check_document, load_schema

    project.grade[key] = bad
    with pytest.raises(ValueError):
        check_document(load_schema(), project.grade, "postprocess", "grade")


@pytest.mark.parametrize("missing", [False, True])
def test_decoded_caption_rejection(missing):
    import numpy as np

    from scripts.t5_video_check import compare

    blank = np.zeros((360, 640, 3), np.uint8)
    text = blank.copy()
    text[292:308, 260:350] = 240
    with pytest.raises(ValueError, match="caption mismatch"):
        compare(blank, blank if missing else text, missing)
    compare(blank, text, True)
    compare(blank, blank, False)


def test_animatic_join_samples():
    a = indices("S06", 960)
    b = indices("S07", 624)
    for f in range(18):
        assert min(a, key=lambda n: abs(n - 942 - f)) - 942 == min(
            b, key=lambda n: abs(n - f)
        )
