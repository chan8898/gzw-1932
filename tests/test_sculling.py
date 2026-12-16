from math import inf, nan, sin

import pytest

from gzw.sculling import BLADE, PERIOD, fulcrum, stroke


@pytest.mark.parametrize("length", [5, 5.25, 6, 6.75, 7])
def test_stern_pivot(length):
    x, y, h = fulcrum(length)
    assert x == 0 and 0 < length / 2 + y < 0.1 and h > 0.51


@pytest.mark.parametrize("length", [4.999, 7.001, 0, -1, inf, -inf, nan])
def test_reject_length(length):
    with pytest.raises(ValueError, match="5–7"):
        fulcrum(length)


def test_scull_cycle():
    assert PERIOD == 36
    for i in range(-72, 73):
        t = i / 2
        dip, roll, sweep = stroke(t)
        assert stroke(t + 36) == pytest.approx((dip, roll, sweep))
        assert stroke(t + 18) == pytest.approx((dip, -roll, -sweep))
        assert fulcrum(6)[2] - BLADE * sin(dip) < -0.3
        velocity = stroke(t + 0.1)[2] - stroke(t - 0.1)[2]
        if abs(velocity) > 1e-6:
            assert velocity * roll > 0
    assert stroke(0)[1] > 0.7 and stroke(9)[2] > 0.2
    assert stroke(9)[1] == pytest.approx(0, abs=1e-6)
