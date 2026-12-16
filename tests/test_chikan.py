"""Boundary, missing-input and adverse tests for the T4 physical gates."""

from math import inf, nan

import pytest

from gzw.chikan import bays, composition, fit


@pytest.mark.parametrize(("span", "bay"), [(16, 4), (9, 4.5), (7.2, 3.6), (9, 3.6), (17.75, 4)])
def test_partition(span, bay):
    parts = bays(-8, -8 + span, bay)
    assert parts[0][0] == -8 and parts[-1][1] == pytest.approx(-8 + span)
    assert all(3.6 - 1e-9 <= b - a <= 4.5 for a, b in parts)
    assert sum(b - a for a, b in parts) == pytest.approx(span)


@pytest.mark.parametrize("args", [(0, 7), (0, 0), (8, -2), (1, 9, 3.59), (1, 9, 4.51), (0, 8, nan)])
def test_no_narrow_residual(args):
    with pytest.raises(ValueError):
        bays(*args)


@pytest.mark.parametrize(
    ("width", "depth", "gap", "ok"),
    [
        (4, 12, 0, True),
        (5, 12, 0.1, True),
        (3.999, 12, 0, False),
        (5.001, 12, 1, False),
        (4.48, 2.4, 0.01, False),
        (4.48, 11.999, 0.01, False),
        (4.48, 12.001, 0.01, False),
        (4.48, 12, -0.01, False),
    ],
)
def test_width_depth_and_bank(width, depth, gap, ok):
    assert fit(width, depth, gap) is ok


@pytest.mark.parametrize("args", [(4, 12, nan), (nan, 12, 0), (4, inf, 0)])
def test_invalid_dimension(args):
    with pytest.raises(ValueError):
        fit(*args)


@pytest.mark.parametrize(
    ("x", "tip", "alley", "clear", "ok"),
    [
        (0.5, (0.03, 0.97), 0.03, 120, True),
        (0.78, (0.97, 0.03), 0.35, 200, True),
        (0.499, (0.50, 0.70), 0.2, 200, False),
        (0.781, (0.50, 0.70), 0.2, 200, False),
        (0.62, (0.029, 0.70), 0.2, 200, False),
        (0.62, (0.50, 0.971), 0.2, 200, False),
        (0.62, (0.50, 0.70), 0.029, 200, False),
        (0.62, (0.50, 0.70), 0.351, 200, False),
        (0.62, (0.50, 0.70), 0.2, 119, False),
        (0.62, (0.50, 0.70), 0.2, 0, False),
        (0.62, (0.50, nan), 0.2, 200, False),
    ],
)
def test_hold(x, tip, alley, clear, ok):
    assert composition(x, tip, alley, [True] * clear + [False] * (200 - clear)) is ok


@pytest.mark.parametrize("samples", [[], [True] * 199, [True] * 201, [1] * 200, [None] * 200])
def test_bad_samples(samples):
    with pytest.raises(ValueError):
        composition(0.6, (0.5, 0.7), 0.2, samples)
