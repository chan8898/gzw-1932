"""SPEC §11.0 first-hit accounting. Do not treat any mesh with a shared prefix as stairs."""

from collections import Counter

TREAD = "B01.stairs:tread"
RISER = "B01.stairs:riser"
RAIL = "B01.stairs.rail"


def summarize(hits):
    counts = Counter(hits)
    tread, riser, rail = (counts[k] for k in (TREAD, RISER, RAIL))
    n = sum(counts.values())
    external = n - tread - riser - rail
    return {
        "first_hits": dict(sorted(counts.items())),
        "rays": n,
        "treads": tread,
        "risers": riser,
        "rail": rail,
        "blocked": external,
        "external_fraction": external / n if n else None,
        "non_step_fraction": (external + rail) / n if n else None,
        "non_tread_fraction": (n - tread) / n if n else None,
    }


def check_visibility(result):
    counts = result.get("first_hits")
    assert isinstance(counts, dict) and counts
    assert all(isinstance(k, str) and k and k != "MISS" for k in counts)
    assert all(type(n) is int and 0 < n <= 200 for n in counts.values())
    assert sum(counts.values()) == 200
    measured = summarize(Counter(counts).elements())
    assert all(result.get(k) == v for k, v in measured.items())
    # SPEC measures external occlusion of the stair assembly. The direct view
    # of the horizontal tread surfaces is reported separately, including self-occlusion.
    assert result["blocked"] <= 60
    clock = result.get("clock_hits")
    assert isinstance(clock, (list, tuple)) and len(clock) == 5
    assert all(h in ("B01.ticks", "B01.dial") for h in clock)
