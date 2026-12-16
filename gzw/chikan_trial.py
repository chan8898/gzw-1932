"""Isolated east-row packing experiment. No registration or change to the historical data."""

from dataclasses import dataclass
from math import isfinite

from .chikan import MOUTHS

BASE = "39d1863237b5768333d09c5d36859ff5fb9aa301"
WIDTH = 4.48
DEPTH = 12.0
BANK = -24.5
RUNS = ((-119.97, 2.88), (-23.36, 3.04), (24.8, 3.04))
CENTRES = tuple((y, 1.175 if y in (0, -46) else 1) for y in MOUTHS)
EAST = [f"SH.1.{i:02}" for i in range(44) if i not in (16, 17, 26, 27)]
WEST = [f"SH.-1.{i:02}" for i in range(44)]
SWEEP = (0.0, 9.0, 10.0, 10.5, 10.75, 11.0, 11.25, 11.5, 12.0)


@dataclass(frozen=True)
class Lot:
    name: str
    y: float
    front: float
    side: int

    @property
    def end(self):
        return self.y + WIDTH

    @property
    def rear(self):
        return self.front + self.side * DEPTH

    @property
    def court(self):
        return self.y < -120 or self.end > 80

    @property
    def clearance(self):
        return BANK - self.rear - 0.23


def spans():
    """All 10 straight projections reserved at full width, before the two end courts."""
    left = -120
    for centre, half in CENTRES:
        yield left, centre - half
        left = centre + half
    yield left, 80


def east_starts():
    yield from (-133.5, -129.0, -124.5)
    for a, b in spans():
        count = int((b - a) // WIDTH)
        lo, hi = a + 0.04, b - 0.04
        for y, length in RUNS:
            if a < y < b:
                if y < (a + b) / 2:
                    lo = y + length + 0.04
                else:
                    hi = y - 0.04
        if a == -44.825:
            # Four complete 4.48 m walls in 17.95 m, just north of the well.
            # Centres remain distinct. This millimetric tolerance is a risk, not survey evidence.
            for i in range(4):
                yield -43.4425 + 4.485 * i
            continue
        available = hi - lo - ((count - 1) * 4.5 + WIDTH)
        if available < -1e-6:
            raise ValueError((a, b, count, available))
        for i in range(count):
            yield lo + available / 2 + i * 4.5
    yield from (80.02, 84.52, 89.02)


def plan(samples, shift):
    if not isfinite(shift) or not 0 <= shift <= 15 or len(samples) != 401:
        raise ValueError("trial input")
    rows = []
    for side, ids, starts in [
        (-1, WEST, [-120 + 4.5 * i for i in range(44)]),
        (1, EAST, list(east_starts())),
    ]:
        for name, y in zip(ids, starts, strict=True):
            left = max(0, int((y + 120) * 2))
            right = min(400, int((y + 120 + WIDTH) * 2) + 1)
            if y < -120:
                left = right = 0
            if y > 80:
                left = right = 400
            edges = samples[left : right + 1]
            # Reserve the entire eave, plus 6 cm between eave and road or drain.
            front = (
                max(r for l, r in edges) + 0.27
                if side == 1
                else min(l for l, r in edges) - 0.36 - 0.27
            )
            rows.append(Lot(name, y, front - shift, side))
    return rows
