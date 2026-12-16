"""Reproducible film treatment on a common sRGB edit. No distressed-film overlays."""

import subprocess

from gzw.seeds import rng_for
from gzw.timing import timeline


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


def outputs(src, project, cfg, root, directory, log, variant="both"):
    total = timeline(project.film["shots"])["total_frames"]
    fps = cfg["timeline_fps"]
    end = cfg["fade_frames"]
    ambience = root / "audio/ambience.wav"
    audio = (
        ["-stream_loop", "-1", "-i", str(ambience)]
        if ambience.exists()
        else ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
    )
    filters_all = []
    maps = []
    paths = []
    # Grade once per look. Burn the same approved cue layout after branching.
    looks = ["bw", "color"] if variant == "both" else [variant]
    if len(looks) > 1:
        filters_all.append("[0:v]split=2[inbw][incolor]")
    for look in looks:
        label = "in" + look if len(looks) > 1 else "0:v"
        treatment = filters(cfg, look, total, project.common["global_seed"])
        filters_all.append(f"[{label}]{treatment},split=2[{look}][copy{look}]")
        filters_all.append(
            f"[copy{look}]ass={directory.relative_to(root).as_posix()}/gzw_1932.ass[{look}_sub]"
        )
        for suffix in ("", "_sub"):
            tag = look + suffix
            path = directory / f"gzw_1932_{tag}.mp4"
            paths.append(path)
            filters_all.append(
                f"[{tag}]fade=in:0:{end},fade=out:{total - end - 1}:{end},format=yuv420p[film{tag}]"
            )
            maps.extend(
                [
                    "-map",
                    f"[film{tag}]",
                    "-map",
                    "1:a",
                    "-t",
                    str(total / fps),
                    "-c:a",
                    "aac",
                    "-b:a",
                    "96k",
                    "-c:v",
                    "libx264",
                    "-profile:v",
                    "high",
                    "-crf",
                    str(cfg["crf"]),
                    "-threads",
                    "2",
                    "-preset",
                    "fast",
                    "-movflags",
                    "+faststart",
                    str(path),
                ]
            )
    graph = ";".join(filters_all)
    log.write_text(graph + "\n")
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-v",
            "error",
            "-i",
            str(src),
            *audio,
            "-filter_complex_threads",
            "2",
            "-filter_complex",
            graph,
            *maps,
        ],
        cwd=root,
        check=True,
    )
    return paths
