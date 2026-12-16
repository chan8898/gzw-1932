"""Metres, seconds. Swept-disc velocity obstacles for the straight pedestrian lanes."""

from dataclasses import dataclass, replace
from math import hypot, isfinite, pi


@dataclass(frozen=True)
class Path:
    x: float
    y: float
    vx: float
    vy: float = 0.0
    radius: float = 0.38

    def at(self, t):
        return self.x + t * self.vx, self.y + t * self.vy

    def clearance(self, other, duration):
        dx, dy = self.x - other.x, self.y - other.y
        u, v = self.vx - other.vx, self.vy - other.vy
        t = max(0, min(duration, -(dx * u + dy * v) / (u * u + v * v or 1)))
        return hypot(dx + t * u, dy + t * v) - self.radius - other.radius


def avoid(path, others, duration):
    for factor in (1, 0.9, 0.75, 0.6, 0.45, 0):
        candidate = replace(path, vx=path.vx * factor, vy=path.vy * factor)
        if all(candidate.clearance(o, duration) >= 0 for o in others):
            return candidate
    raise ValueError("No collision-free velocity")


def roll(distance, diameter):
    if not isfinite(distance) or not isfinite(diameter) or diameter <= 0:
        raise ValueError("wheel")
    return -2 * distance / diameter


def population(rng, limits):
    lo, hi = limits
    if lo < 1 or hi < lo:
        raise ValueError(limits)
    return rng.randint(lo, hi)


def lanes(rng, limits, bounds, duration):
    """Alternating direction, parallel arcades; caller supplies measured usable spans."""
    count = population(rng, limits)
    x0, x1, y0, y1 = bounds
    if x1 - x0 < duration * 1.3 + count:
        raise ValueError("Insufficient frontage")
    paths = []
    for j in range(count):
        speed = rng.uniform(0.98, 1.23)
        f = (j // 2 + rng.random() * 0.25) / ((count + 1) // 2)
        offset = (x1 - x0 - duration * 1.3) * f
        preferred = Path(x1 - offset, y1, -speed) if j % 2 else Path(x0 + offset, y0, speed)
        paths.append(avoid(preferred, paths, duration))
    return paths


def bearing(path):
    from math import atan2

    return atan2(-path.vx, path.vy) if path.vx or path.vy else pi
