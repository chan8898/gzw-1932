"""Local +Y points to the bow. All dimensions except the hull range are estimates."""

from math import cos, isfinite, sin, tau

PERIOD = 36  # 1.5 seconds at 24 fps
GRIPS = (1.17, 1.355)
STAND = 1.57
BLADE = 2.42


def fulcrum(length):
    if not isfinite(length) or not 5 <= length <= 7:
        raise ValueError("SPEC §8.2 requires a 5–7 m hull")
    return (0, -length / 2 + 0.05, 0.716)


def stroke(frame):
    """Pitch down astern, feather about the shaft and sweep across the wake."""
    phase = tau * (frame % PERIOD) / PERIOD
    return 0.47 + 0.018 * cos(2 * phase), 0.80 * cos(phase), 0.245 * sin(phase)
