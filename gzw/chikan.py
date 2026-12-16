"""Metres. Unnumbered mouths are U sites, not survey data."""

from math import isfinite

MOUTHS = (-107, -89, -71, -59, -46, -24.5, 0, 29, 47, 65)


def bays(a, b, target=4, limits=(3.6, 4.5)):
    lo, hi = limits
    if not lo <= target <= hi or not a < b:
        raise ValueError("bay interval")
    n = round((b - a) / target)
    if n < 1 or not lo <= (b - a) / n <= hi:
        raise ValueError("unbuildable frontage")
    return [(a + i * (b - a) / n, a + (i + 1) * (b - a) / n) for i in range(n)]


def fit(width, depth, clearance):
    if not all(isfinite(v) for v in (width, depth, clearance)):
        raise ValueError("invalid measurement")
    return 4 <= width <= 5 and abs(depth - 12) < 1e-4 and clearance >= 0


def composition(front, tip, mouth, visible):
    if len(visible) != 200 or not all(type(v) is bool for v in visible):
        raise ValueError("200 binary samples required")
    return (
        0.50 <= front <= 0.78
        and len(tip) == 2
        and all(0.03 <= v <= 0.97 for v in tip)
        and 0.03 <= mouth <= 0.35
        and sum(visible) >= 120
    )
