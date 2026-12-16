"""Independent screening and timeline regression tests for the isolated D search."""

from copy import deepcopy
from itertools import pairwise

import pytest

from gzw.chikan import MOUTHS
from gzw.chikan_d import cameras, connections, pack, shortlist, stations
from gzw.timing import timeline


@pytest.fixture(scope="module")
def plans():
    return shortlist()


def test_ranking(plans):
    assert len(plans) == 1184
    assert [p["score"] for p in plans] == sorted(p["score"] for p in plans)
    assert plans[0] == shortlist()[0]
    assert plans[0]["direct"] == (1, 4, 5, 6, 7, 9)
    assert plans[0]["shift"] == 13.25
    assert plans[0]["gap"] == 0.20
    assert min(p["shift"] for p in plans) == 13.25


@pytest.mark.parametrize("gap", [0.15, 0.20, 0.25, 0.30])
def test_screened(plans, gap):
    selected = [p for p in plans if p["gap"] == gap]
    assert selected
    for p in selected:
        direct = set(p["direct"])
        assert len(direct) == 6 and {4, 6} <= direct
        assert set(dict(p["links"])) == set(range(10)) - direct
        for i, j in p["links"]:
            assert j in direct and abs(j - i) == 1 and (i, j) != (5, 4)
        assert len({q[0] for q in p["lots"]}) == 84
        for side in [p["lots"][:44], p["lots"][44:]]:
            for _, x, y, w in side:
                assert 4 - 1e-8 <= w <= 5 and -120 <= y < y + w <= 80
            assert all(q[2] - r[2] - r[3] >= gap - 1e-7 for r, q in pairwise(side))
        for _, x, y, w in p["lots"][44:]:
            assert x + 12 + 0.23 <= -26.65 - 0.15
            for j in direct:
                half = 1.175 if j in (4, 6) else 1
                assert y + w <= MOUTHS[j] - half or y >= MOUTHS[j] + half
        assert sum(v for _, v in p["walls"]) == pytest.approx(
            sum(r[3] for r in p["lots"][44:]) * 0.05
        )
        for start, width in p["walls"]:
            assert all(abs(start + width / 2 - y) > width / 2 + 3 for y in MOUTHS)


def test_well_and_disconnected():
    assert len(list(connections((2, 3, 4, 5, 6, 7)))) < 4
    assert (5, 4) not in connections((0, 1, 2, 3, 4, 6))
    assert pack(tuple(range(10)), 0.30) is None


def test_clearance_limit(plans):
    p = plans[0]
    assert p["free"] >= 0.15 > p["free"] - 0.25
    assert len(stations()) == 401
    assert all(3 <= r - l <= 5 for l, r in stations())


def test_only_camera_copies(plans, legacy_story):
    p = legacy_story
    src = deepcopy(p.film)
    seq = cameras(p.film, plans[0]["shift"])
    assert p.film == src
    assert seq["S07"] == next(q for q in src["shots"] if q["id"] == "S07")
    keys = [seq[n]["camera"]["keys"] for n in ("S05", "S06", "S07")]
    for a, b in pairwise(keys):
        for field in ["heading_deg", "loc", "pitch_deg"]:
            assert a[-1][field] == b[0][field]
    assert keys[0][-1]["loc"] == [-42.25, 0, 1.6]
    assert keys[1][2]["loc"] == [-26, 0, 1.6]
    assert all(a["t"] < b["t"] for path in keys for a, b in pairwise(path))


def test_transitions_and_cues(plans, legacy_story):
    p = legacy_story
    seq = cameras(p.film, plans[0]["shift"])
    shots = p.film["shots"]
    old = timeline(shots)
    trial = timeline([seq.get(s["id"], s) for s in shots])
    assert (old["total_frames"], trial["total_frames"]) == (4524, 4812)
    for a, b in zip(old["shots"], trial["shots"], strict=True):
        assert a["overlap_frames"] == b["overlap_frames"]
        assert b["start_frame"] - a["start_frame"] == (
            288 if a["id"] in ("S07", "S99") else 0
        )
    for cue in p.subtitles["cues"]:
        key = cue["shot"]
        if key in seq:
            assert cue["end_s"] + (12 if key == "S06" else 0) <= seq[key]["duration_s"]


@pytest.mark.parametrize("gap", [0.001, 0.15, 0.2, 0.25, 0.30])
def test_ten_projection_capacity(gap):
    from scripts.t4d_screen import capacity

    assert capacity(4, gap) == [2, 3, 3, 2, 2, 4, 5, 6, 3, 3, 3]
    assert sum(capacity(4, gap)) == 36
    assert sum(capacity(4, 0)) == 41
    with pytest.raises(ValueError):
        capacity(4, -gap)


def test_subtitle_text_and_placement(plans, legacy_story):
    from scripts.t4d_screen import transitions

    p = legacy_story
    r = transitions(p, plans[0])
    assert len(r["D"]["S06_S07_dissolve_xy_gap_m"]) == 18
    assert len(r["D"]["cues"]) == 17
    for a, b in zip(r["C"]["cues"], r["D"]["cues"], strict=True):
        assert a["text"] == b["text"] and a["shot"] == b["shot"]
        delta = 12 if a["shot"] in ("S06", "S07", "S99") else 0
        assert b["global_s"] == [v + delta for v in a["global_s"]]
