"""Placement tests that never import Blender or mutate the historical dataset."""

import itertools
from math import inf, nan

import pytest

from gzw.chikan_trial import CENTRES, EAST, RUNS, SWEEP, WEST, east_starts, plan, spans


def test_capacity_and_id_mapping():
    assert [int((b - a) // 4.48) for a, b in spans()] == [2, 3, 3, 2, 2, 4, 4, 5, 3, 3, 3]
    starts = list(east_starts())
    assert len(set(starts)) == len(EAST) == 40
    assert len(WEST) == 44
    assert min(b - a for a, b in itertools.pairwise(starts)) >= 4.48499
    assert all(not (a < y + w and y - w < a + 4.48) for a in starts for y, w in CENTRES)
    for y, length in RUNS:
        assert all(not (a < y + length and y < a + 4.48) for a in starts)
        assert all(not (y < k + h and y + length > k - h) for k, h in CENTRES)
    assert sum(length for y, length in RUNS) == pytest.approx(40 * 4.48 * 0.05)


@pytest.mark.parametrize("shift", SWEEP)
def test_a_sweep(shift):
    cross = [(-31, -27)] * 401
    rows = plan(cross, shift)
    assert rows == plan(cross, shift)
    assert [r.name for r in rows] == WEST + EAST
    assert len({r.name for r in rows}) == 84
    assert [r.name for r in rows if r.court] == EAST[:3] + EAST[-3:]
    for row in rows:
        assert abs(row.front - row.rear) == pytest.approx(12)
        assert row.end - row.y == pytest.approx(4.48)
        if row.side == 1:
            assert row.clearance == pytest.approx(shift - 10)


@pytest.mark.parametrize("value", [nan, inf, -0.01, 15.01, -inf])
def test_bad_offset(value):
    with pytest.raises(ValueError):
        plan([(-31, -27)] * 401, value)


@pytest.mark.parametrize("n", [0, 400, 402])
def test_missing_or_added_station(n):
    with pytest.raises(ValueError):
        plan([(-31, -27)] * n, 11)


def test_worst_station_inside_lot():
    cross = [(-31, -27)] * 401
    cross[10] = (-31.4, -26.8)
    rows = plan(cross, 11)
    assert rows[1].front == pytest.approx(-31.4 - 0.36 - 0.27 - 11)
    assert rows[47].front == pytest.approx(-26.8 + 0.27 - 11)
