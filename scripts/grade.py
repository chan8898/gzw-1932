"""Reproducible film treatment on a common sRGB edit. No distressed-film overlays."""

from gzw.seeds import rng_for


def flashes(cfg, frames, seed):
    fps = cfg["timeline_fps"]
    rng = rng_for("grade/flashes", seed)
    at = 0
    while True:
        at += rng.randint(*(fps * k for k in cfg["spacing_s"]))
        if at >= frames:
            return
        yield at, rng.choice((-1, 1)) * cfg["flicker"]


def filters(cfg, look, total, seed):
    if look == "bw":
        weights = ".2126:.7152:.0722"
        chain = [
            f"colorchannelmixer={weights}:0:{weights}:0:{weights}:0",
            f"curves=all='{cfg['curves']}'",
        ]
        if cfg["warm"]:
            chain.append("colorbalance=rm=0.009:bm=-0.009:pl=1")
    elif look == "color":
        chain = [
            f"hue=s={cfg['trial_saturation']}",
            f"curves=all='{cfg['trial_highlights']}'",
        ]
    else:
        raise ValueError(look)
    chain.extend(
        [
            "format=yuv444p",
            f"noise=alls={cfg['grain']}:allf=t:all_seed={seed}",
            f"vignette={cfg['vignette']}",
        ]
    )
    events = list(flashes(cfg, total, seed))
    for sign in (-1, 1):
        match = "+".join(f"eq(n,{n})" for n, delta in events if delta * sign > 0)
        if match:
            chain.append(f"eq=brightness={sign * cfg['flicker']}:enable='{match}'")
    return ",".join(chain)
