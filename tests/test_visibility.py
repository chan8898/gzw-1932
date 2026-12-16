"""Visibility thresholds and invalid samples run without Blender."""

import pytest

from gzw.visibility import RAIL, RISER, TREAD, check_visibility, summarize


def packet(hits):
    return {**summarize(hits), "clock_hits": ["B01.dial"] * 4 + ["B01.ticks"]}


def test_stair_assembly_and_direct_tread_are_distinct():
    r = packet([TREAD] * 114 + [RISER] * 21 + [RAIL] * 30 + ["B01w.wall"] * 35)
    check_visibility(r)
    assert (r["treads"], r["risers"], r["rail"], r["blocked"]) == (114, 21, 30, 35)
    assert (r["external_fraction"], r["non_step_fraction"], r["non_tread_fraction"]) == (
        0.175,
        0.325,
        0.43,
    )


@pytest.mark.parametrize("external", [0, 59, 60, 61, 200])
def test_external_boundary(external):
    result = packet([TREAD] * (200 - external) + ["B01.stairs.fake"] * external)
    if external <= 60:
        check_visibility(result)
    else:
        with pytest.raises(AssertionError):
            check_visibility(result)


@pytest.mark.parametrize(
    "hits",
    [
        None,
        [],
        ["B01.dial"] * 4,
        ["B01.ticks"] * 6,
        ["B01.dial"] * 4 + ["MISS"],
        ["B01.dial"] * 4 + ["B01.roof"],
    ],
)
def test_clock_requires_five_valid_samples(hits):
    r = packet([TREAD] * 200)
    if hits is None:
        del r["clock_hits"]
    else:
        r["clock_hits"] = hits
    with pytest.raises(AssertionError):
        check_visibility(r)


@pytest.mark.parametrize("hits", [[], [TREAD] * 199, [TREAD] * 201, [TREAD] * 199 + ["MISS"]])
def test_missing_or_surplus_stair_rays(hits):
    with pytest.raises(AssertionError):
        check_visibility(packet(hits))


@pytest.mark.parametrize(
    "field", ["treads", "risers", "rail", "blocked", "rays", "external_fraction"]
)
def test_inconsistent_summary(field):
    r = packet([TREAD] * 200)
    r[field] += 1
    with pytest.raises(AssertionError):
        check_visibility(r)
