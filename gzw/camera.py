"""T5 camera curves. Frames refer to the source shot, including incoming handles."""

from math import sin, tau
from itertools import pairwise


def ease(t):
    t = max(0, min(1, t))
    return t * t * (3 - 2 * t)


def sample(shot, frame):
    name = shot["id"]
    spec = shot["camera"]
    t = frame / 24
    a, b = next((a, b) for a, b in pairwise(spec["keys"]) if a["t"] <= t <= b["t"])
    u = (t - a["t"]) / (b["t"] - a["t"])
    # Cubic Bezier with almost linear travel and eased turning handles.
    w = (
        u
        if name.startswith(("S04", "S01")) or name == "S06"
        else 0.85 * u + 0.15 * ease(u)
    )
    x, y, z = [p + (q - p) * w for p, q in zip(a["loc"], b["loc"], strict=True)]
    yaw = a["heading_deg"] + (
        (b["heading_deg"] - a["heading_deg"] + 180) % 360 - 180
    ) * ease(u)
    pitch = a["pitch_deg"] + (b["pitch_deg"] - a["pitch_deg"]) * ease(u)
    shift, focus, stop = spec["shift_y"], spec.get("focus_m", 15), spec["f_stop"]
    roll = 0
    if name in ("S06", "S07"):
        # Signed frames from S07 start. Join the two tangents before crossing the seam.
        k = frame - 942 if name == "S06" else frame
        if -42 <= k <= 192:
            h = k / 24
            blend = ease((k + 42) / 108)
            # Integrate a smooth velocity change via a quadratic Bezier on [-.75, .75].
            v = 0 if h <= -0.75 else (h + 0.75) ** 2 / 3 if h < 0.75 else h
            x = -2 + 0.75 * h + (12.2 / 8 - 0.75) * v
            y = -2.65 / 8 * v
            # Recover the .5625 m overlap distance before the shared trajectory.
            if h < -0.75:
                x -= 0.5625 * ease((-h - 0.75))
            shift = 0.2 * blend
            focus = 1 / ((1 - blend) / 6 + blend / 18)
            stop = 4 + 1.6 * blend
        if name == "S06" and x < -4:
            # A half-tread ease across each actual riser, with the landing omitted.
            tread = 20.5 / 37
            d = (-4 - x) / tread
            z += (
                5
                / 36
                * sum(
                    ease((d - i) * 1.6 + (0.5 if i else 0))
                    for i in range(37)
                    if i != 18
                )
            )
            phase = d if d < 18 else max(18, d - 1)
            z += 0.015 * sin(tau * phase) * ease(d) * ease(37 - d)
        elif k <= 192 and x >= -4:
            z += 0.015 * sin(tau * 1.8 * k / 24) * ease((192 - k) / 12)
        # Steady the horizon through the focus pull, stop swaying on the hold.
        gain = (
            ease((t - 0.75) * 2) * ease((-4 - x) * 2)
            if name == "S06"
            else ease((k - 69) / 20) * ease((192 - k) / 15)
        )
        roll = 0.3 * sin(tau * 0.9 * k / 24) * gain
        if name == "S06" and x <= -24.5:
            z = 6.6 + 0.015 * sin(tau * 1.8 * (t - 0.75)) * ease((t - 0.75) * 2) * ease(
                (-24.5 - x) * 2
            )
    elif name in ("S02", "S03a", "S03b", "S03c", "S05"):
        end = {"S02": 14, "S05": 22}.get(name, shot["duration_s"])
        gain = ease(t * 2) * ease((end - t) * 2)
        z += 0.015 * sin(tau * 1.8 * t) * gain
        roll = 0.3 * sin(tau * 0.9 * t) * gain
        if name == "S05":
            z += 5
    elif name in ("S01a", "S01b"):
        roll = 0.3 * sin(tau * t / 4)
        z += 0.015 * sin(tau * t / 3)
    return (x, y, z), yaw, pitch, roll, shift, focus, stop, spec["lens_mm"]
