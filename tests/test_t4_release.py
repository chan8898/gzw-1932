"""Review #5 pins the promoted layout, the four diagnoses and the entire cut."""

import csv
import itertools
import json
from pathlib import Path

import pytest

from gzw.baseline import approved, verify_projections
from gzw.chikan_d import cameras
from gzw.timing import timeline
from gzw.validate import validate


@pytest.fixture
def rows():
    with Path("docs/T4D_LOTS.csv").open() as f:
        return {
            r["id"]: {
                "id": r["id"],
                "front_m": float(r["width"]),
                "depth_m": float(r["depth"]),
                "south_y": float(r["D_y"]),
                "north_y": float(r["D_y"]) + float(r["width"]),
                "road_or_drain_gap_m": float(r["eave_gap"]),
                "bank_gap_m": float(r["bank_gap"] or 0),
                "upper_access_overlap": r["legacy_projection"],
                "status": "HOLD" if r["legacy_projection"] else "PASS",
            }
            for r in csv.DictReader(f)
        }


def test_exact_review(rows):
    verify_projections(list(rows.values()))
    with pytest.raises(ValueError, match="inventory"):
        verify_projections(list(rows.values())[1:])


@pytest.mark.parametrize(
    "idx,field,bad",
    [
        ("SH.1.02", "upper_access_overlap", "pier_U2"),
        ("SH.1.09", "upper_access_overlap", ""),
        ("SH.1.12", "upper_access_overlap", "pier_U3 pier_U2"),
        ("SH.1.37", "status", "PASS"),
        ("SH.1.00", "upper_access_overlap", "pier_U0"),
        ("SH.-1.00", "status", "HOLD"),
        ("SH.1.02", "bank_gap_m", -0.02),
        ("SH.1.02", "road_or_drain_gap_m", -0.1),
        ("SH.1.09", "front_m", 3.99),
        ("SH.1.12", "south_y", -121),
        ("SH.1.37", "depth_m", 11.99),
    ],
)
def test_no_other_exception(rows, idx, field, bad):
    rows[idx][field] = bad
    with pytest.raises(ValueError, match=idx):
        verify_projections(list(rows.values()))


@pytest.mark.parametrize(
    "key,bad",
    [
        ("layout", "A"),
        ("layout", "C"),
        ("shift", 11),
        ("links", []),
        ("position_grade", "B"),
        ("network_grade", "A"),
    ],
)
def test_unauthorized(project, key, bad):
    project.layout[key] = bad
    with pytest.raises(ValueError):
        approved(project.layout)
    assert any("T4D" in e for e in validate(project, 1932))


def test_promotion_once(original):
    with pytest.raises(ValueError):
        cameras(original.film, 13.25)


def test_reviewed_cut(original, legacy_story):
    review = json.loads(Path("docs/T4D_TIMING.json").read_text())["D"]
    film = original.film
    cut = timeline(film["shots"], film["fps"])
    assert cut == review["timeline"]
    assert (len(cut["shots"]), cut["total_frames"], cut["duration_s"], cut["fps"]) == (
        13,
        4812,
        200.5,
        24,
    )
    for now, old in zip(film["shots"], legacy_story.film["shots"], strict=True):
        if now["id"] in review["camera"]:
            assert now["camera"] == review["camera"][now["id"]]
        if now["id"] not in {"S05", "S06"}:
            assert now == old
    starts = {q["id"]: q["start_frame"] for q in cut["shots"]}
    assert len(original.subtitles["cues"]) == 17
    for cue, want in zip(original.subtitles["cues"], review["cues"], strict=True):
        tag = cue["shot"]
        assert (tag, cue["text"]) == (want["shot"], want["text"])
        times = [cue["start_s"], cue["end_s"]]
        assert times == want["relative_s"]
        assert [starts[tag] + t * 24 for t in times] == [
            t * 24 for t in want["global_s"]
        ]


@pytest.mark.parametrize("fault", ["overlap", "camera", "subtitle", "rate"])
def test_review_pin(project, fault):
    from gzw.baseline import reviewed_cut

    reviewed_cut(project)
    shots = {s["id"]: s for s in project.film["shots"]}
    if fault == "overlap":
        shots["S07"]["overlap_frames"] -= 1
    elif fault == "camera":
        shots["S05"]["camera"]["keys"][0]["loc"][0] = -29
    elif fault == "subtitle":
        project.subtitles["cues"][-2]["start_s"] += 1
    else:
        project.film["fps"] = 25
    with pytest.raises(ValueError):
        reviewed_cut(project)


def test_promoted_plan(original):
    top = json.loads(Path("docs/T4D_SOLUTION.json").read_text())["top"]
    for field in ("shift", "direct", "links", "lots", "walls", "gap"):
        assert original.layout[field] == top[field]


@pytest.fixture
def plates():
    from PIL import Image

    out = {}
    for tag, start in [("S06", 936), ("S07", 0)]:
        for n in range(start, start + 24):
            p = {
                "camera": [0, 0, 0],
                "lens_mm": 28,
                "shift_y": 0,
                "rotation_xyz_rad": [0, 0, 0],
                "shot": tag,
                "frame": n,
            }
            out[tag, n] = (
                p,
                Image.new("RGB", (320, 180), "white" if tag == "S07" else "black"),
            )
    return out


def test_dissolve(plates):
    from scripts.t4_migration_gallery import compose

    images, rows = compose(plates, [0] * 18)
    assert [r["global"] for r in rows] == list(range(3894, 3924))
    assert [(r["S06"], r["S07"]) for r in rows if "alpha" in r] == [
        (942 + n, n) for n in range(18)
    ]
    assert len(images) == 30
    ramp = [im.getpixel((0, 0))[0] for im in images[5:-5]]
    assert (
        ramp[0] == 0
        and ramp[-1] == 255
        and all(a < b for a, b in itertools.pairwise(ramp))
    )


@pytest.mark.parametrize(
    "fault", ["missing", "wrong_frame", "camera_jump", "wrong_overlap"]
)
def test_broken_dissolve(plates, fault):
    from scripts.t4_migration_gallery import compose

    if fault == "missing":
        del plates["S07", 0]
    elif fault == "wrong_frame":
        plates["S06", 942] = plates["S06", 943]
    elif fault == "camera_jump":
        plates["S07", 17][0]["camera"][0] = 4
    with pytest.raises((AssertionError, KeyError)):
        compose(plates, [0] * (17 if fault == "wrong_overlap" else 18))
