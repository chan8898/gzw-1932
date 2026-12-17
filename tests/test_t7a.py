"""Evidence gates are necessary, not sufficient for visual acceptance."""

from copy import deepcopy

import pytest

from gzw.t7a_review import FOCUS, continuity, editorial, inventory, scope, surface
from scripts.t7a_samples import TAKES, check_record, profile, render, spans, unique


@pytest.fixture
def scenes():
    before = {
        "region": "xiying",
        "year": 1932,
        "blender": "4.3.2",
        "data_hash": "same",
        "seed": 1932,
        "objects": [
            {
                "id": k,
                "type": "MESH",
                "geometry": "stock",
                "triangles": 64,
                "properties": {"source_id": k, "location_grade": "U", "form": "A"},
            }
            for k in sorted(FOCUS["xiying"])
        ],
    }
    after = deepcopy(before)
    for o in after["objects"]:
        o["geometry"] = "rebuilt"
    inventory(before, after)
    return before, after


@pytest.mark.parametrize(
    "field,value", [("size", [1920, 1080]), ("filter", "grain"), ("spp", 256)]
)
def test_pseudo_rebuild(scenes, field, value):
    a, _ = scenes
    with pytest.raises(ValueError, match="unchanged geometry"):
        inventory(a, {**a, field: value})


@pytest.mark.parametrize(
    "change",
    [
        "late hotel",
        "date",
        "evidence",
        "removed actor",
        "wrong layout",
        "single building reverted",
        "duplicate object",
    ],
)
def test_reject_history_and_inventory(scenes, change):
    a, b = scenes
    objects = b["objects"]
    if change == "late hotel":
        objects.append({"id": "hotel1939"})
    if change == "date":
        b["year"] = 1942
    if change == "evidence":
        objects[0]["properties"]["location_grade"] = "A"
    if change == "removed actor":
        objects[:] = [o for o in objects if o["id"] != "people_xy"]
    if change == "wrong layout":
        b["data_hash"] = "new"
    if change == "single building reverted":
        objects[0]["geometry"] = "stock"
    if change == "duplicate object":
        objects.append(objects[0])
    with pytest.raises(ValueError):
        inventory(a, b)


@pytest.mark.parametrize("removed", ["Normal", "Base Color", "Roughness"])
def test_plastic_graph(removed):
    links = {"Normal", "Base Color", "Roughness"}
    surface("lime", links)
    with pytest.raises(ValueError):
        surface("lime", links - {removed})


@pytest.mark.parametrize(
    "case", ["hidden building", "swap mesh", "missing frame", "no people"]
)
def test_hero_only_upgrade(case):
    expected = {f: {"SH.1.02": "detailed", "walker": "clothed"} for f in range(72)}
    observed = deepcopy(expected)
    if case == "hidden building":
        del observed[2]["SH.1.02"]
    if case == "swap mesh":
        observed[27]["SH.1.02"] = "low-poly"
    if case == "missing frame":
        del observed[4]
    if case == "no people":
        del observed[32]["walker"]
    with pytest.raises(ValueError):
        continuity(expected, observed)


@pytest.mark.parametrize(
    "field,value",
    [
        ("spp", 32),
        ("size", [960, 540]),
        ("cast", []),
        ("manifest", "other"),
        ("fps", 12),
        ("engine", "Cycles GPU"),
        ("adaptive", False),
        ("blur", False),
        ("shutter", 0),
        ("denoise", None),
        ("frame", 349),
    ],
)
def test_forged_performance(field, value):
    p = {
        "commit": "c",
        "shot": "S02",
        "frame": 350,
        "engine": "Cycles CPU",
        "spp": 64,
        "size": [1920, 1080],
        "adaptive": True,
        "threshold": 0.02,
        "blur": True,
        "shutter": 0.5,
        "fps": 24,
        "manifest": "m",
        "farm": "T7A-motion",
        "mode": "trial",
        "preset": "final",
        "blender": "4.3.2",
        "bounces": 4,
        "denoise": "OIDN 2.5.1 RT high CPU",
        "cast": [f"S02.actor{i}" for i in range(4)],
    }
    row = {"params": p, "oidn_seconds": 1}
    args = ("S02", 350, "S02-HD", "c", "m")
    check_record(row, *args)
    p[field] = value
    with pytest.raises(ValueError):
        check_record(row, *args)


def test_no_duplicate_stills():
    unique(list(range(72)), 72)
    for bad in ([1] * 72, [*range(71), 3], range(71)):
        with pytest.raises(ValueError):
            unique(bad, 72)


def test_matrix_is_bounded(monkeypatch):
    assert len(spans()) == 21
    assert sum(len(indices) for _, indices in spans().values()) == 336
    for key, (start, n, _) in TAKES.items():
        indices = [i for k, frames in spans().values() if key == k for i in frames]
        assert indices == list(range(start, start + n))
        assert n == (24 if key.endswith("-HD") else 72)
    with pytest.raises(ValueError):
        render("all")
    monkeypatch.setenv("GPU", "true")
    with pytest.raises(ValueError):
        render("S02")


@pytest.mark.parametrize(
    "args",
    [
        ("S07", "GPU", "motion"),
        ("S05", "CPU", "production"),
        ("all", "CPU", "plates"),
        ("S02", "CPU", "release"),
    ],
)
def test_scope(args):
    with pytest.raises(ValueError):
        scope(*args)


@pytest.mark.parametrize("index", range(10))
def test_all_manual_vetoes_override_perfect_scores(index):
    vetoes = [False] * 10
    vetoes[index] = True
    with pytest.raises(ValueError):
        editorial(vetoes, [25, 20, 15, 15, 15, 10], ["evidence"] * 6)


def test_no_automatic_acceptance():
    for marks in (
        [25, 20, 15, 15, 15, 7],
        [20, 16, 12, 12, 12, 8],
        [25, 20, 15, 15, 15],
        [],
    ):
        with pytest.raises(ValueError):
            editorial([False] * 10, marks, ["review"] * 6)
    with pytest.raises(ValueError):
        editorial([False] * 10, [25, 20, 15, 15, 15, 10], [""] * 6)
    assert (
        editorial([False] * 10, [24, 18, 13, 13, 13, 9], ["review"] * 6)
        == "requires owner confirmation"
    )


def test_real_progress_parser(tmp_path):
    log = tmp_path / "log"
    log.write_text(
        "Fra:2 | Time:00:00.12 | Updating Scene BVH | Building\nFra:2 | Time:00:01.50 | Sample 0/64\nPEAK_KIB S07 2 987 21\n"
    )
    assert profile(log)["S07/2"]["bvh_start_to_sample_s"] == 1.38
