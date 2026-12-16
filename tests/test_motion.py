import math

import pytest

from gzw.motion import Path, avoid, lanes, population, roll
from gzw.seeds import rng_for


@pytest.mark.parametrize("diameter", [1.1, 1.6, 0.96, 0.9])
def test_one_turn_and_reverse(diameter):
    assert roll(math.pi * diameter, diameter) == pytest.approx(-math.tau)
    assert roll(-math.pi * diameter, diameter) == pytest.approx(math.tau)
    assert roll(0, diameter) == 0


@pytest.mark.parametrize("distance,diameter", [(1, 0), (1, -1), (1, math.nan), (math.inf, 1)])
def test_nonphysical_roll(distance, diameter):
    with pytest.raises(ValueError):
        roll(distance, diameter)


def test_avoid_continuous_crossing():
    # Safe at both endpoints, but not halfway through.
    a, b = Path(-3, 0, 1), Path(0, -3, 0, 1)
    assert a.clearance(b, 6) < 0
    fixed = avoid(a, [b], 6)
    assert 0 < fixed.vx < a.vx and fixed.clearance(b, 6) >= 0


def test_overlap_rejected():
    with pytest.raises(ValueError):
        avoid(Path(0, 0, 1), [Path(0.2, 0, 0)], 1)


@pytest.mark.parametrize("limits", [(4, 6), (2, 4), (8, 12), (12, 18)])
def test_clear_lanes(limits):
    def plan():
        return lanes(rng_for("crowd", 1932), limits, (-100, 100, -4, 4), 26)

    paths = plan()
    assert paths == plan() and limits[0] <= len(paths) <= limits[1]
    assert all(p.clearance(q, 26) >= 0 for i, p in enumerate(paths) for q in paths[:i])


@pytest.mark.parametrize("limits", [(0, 1), (6, 4)])
def test_density_error(limits):
    with pytest.raises(ValueError):
        population(rng_for("people", 1932), limits)


def test_short_frontage():
    with pytest.raises(ValueError):
        lanes(rng_for("people", 1932), (3, 3), (0, 2, -1, 1), 12)
