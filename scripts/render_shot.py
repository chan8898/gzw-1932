"""Render a single verified source frame. The standalone CLI is preview-only."""

import argparse
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from gzw.model import load_project
from gzw_bl import evidence_view
from gzw_bl.scene import input_hash, manifest, pose


def render(scene, args, shot, frame, sha):
    tag = f"{args.shot}_{args.mode}_{args.preset}_{frame:04d}"
    output = ROOT / "out" / getattr(args, "stage", "T1") / scene["region"]
    output = getattr(args, "directory", output)
    output.mkdir(exist_ok=True, parents=True)
    png = output / (tag + ".png")
    meta = output / (tag + ".json")
    start = time.monotonic()
    if args.shot != "QA" and getattr(args, "stage", "T5") in ("T5", "T6"):
        from gzw_bl.take import take

        take(scene, shot, frame)
    else:
        pose(scene, shot, frame)
    if args.shot == "QA":
        scene.camera.data.dof.use_dof = False
    scene.view_settings.exposure = {
        "T2_S02": -0.4,
        "S02": -0.4,
        "S05": -0.25,
        "B02": 0.45,
    }.get(args.shot, -0.4)
    mist = 0 if args.shot == "QA" else 0.58 if args.shot.startswith("S01") else 0.22
    params = {
        "commit": sha,
        "manifest": scene["manifest_hash"],
        "region": scene["region"],
        "blender": bpy.app.version_string,
        "shot": args.shot,
        "frame": frame,
        "mode": args.mode,
        "preset": args.preset,
        "spp": scene.cycles.samples,
        "engine": "Cycles CPU",
        "display": "AgX/sRGB",
        "size": [scene.render.resolution_x, scene.render.resolution_y],
        "exposure": scene.view_settings.exposure,
        "mist": mist,
        "denoise": "OIDN 2.5.1 RT high CPU"
        if args.preset in ("preview", "final")
        else None,
        "camera": list(scene.camera.location),
        "rotation_xyz_rad": list(scene.camera.rotation_euler),
        "lens_mm": scene.camera.data.lens if args.shot != "QA" else None,
        "ortho_width_m": scene.camera.data.ortho_scale if args.shot == "QA" else None,
        "shift_y": scene.camera.data.shift_y,
        "focus": scene.camera.data.dof.focus_distance,
        "fstop": scene.camera.data.dof.aperture_fstop,
        "actor_frame": scene.frame_current,
        "look": scene.view_settings.look,
        "seed": scene.cycles.seed,
        "projection": scene.camera.data.type,
    }
    if getattr(args, "stage", None) == "T6":
        params["farm"] = args.farm
        params["adaptive"] = scene.cycles.use_adaptive_sampling
        params["threshold"] = round(scene.cycles.adaptive_threshold, 4)
        params["blur"] = scene.render.use_motion_blur
        params["shutter"] = scene.render.motion_blur_shutter
        params["fps"] = scene.render.fps
        params["bounces"] = scene.cycles.max_bounces
        params["visible"] = sum(
            o.type == "MESH" and not o.hide_render for o in scene.objects
        )
        params["cast"] = sorted(
            o.name
            for o in scene.objects
            if o.type == "ARMATURE" and o.get("shot") == scene.get("active_shot")
        )
        params["engine"] = "Cycles " + args.device
    if meta.exists() and png.is_file() and not args.force:
        prior = json.loads(meta.read_text())
        if prior["params"] == params and prior["sha256"] == checksum(png):
            print("SKIP", tag)
            return
    with tempfile.TemporaryDirectory(dir=output) as tmp:
        path = Path(tmp)
        settings = scene.render.image_settings
        settings.file_format = "OPEN_EXR_MULTILAYER"
        settings.color_depth = "32"
        settings.color_mode = "RGBA"
        scene.render.filepath = str(path / "passes.exr")
        cycle_start = time.monotonic()
        if bpy.ops.render.render(write_still=True) != {"FINISHED"}:
            raise RuntimeError("Cycles render failed")
        cycle_elapsed = time.monotonic() - cycle_start
        subprocess.run(
            [
                os.environ["DEV"],
                str(ROOT / "scripts" / "preview_passes.py"),
                tmp,
                *map(str, params["size"]),
                str(mist),
                "preview" if args.preset == "final" else args.preset,
                args.mode,
            ],
            check=True,
        )
        oidn = path / "oidn_seconds.txt"
        denoise = float(oidn.read_text()) if oidn.exists() else 0.0
        rendered = bpy.data.images.load(str(path / "display.exr"))
        settings.file_format = "PNG"
        settings.color_depth = "8"
        settings.color_mode = "RGB"
        rendered.save_render(str(png), scene=scene)
        bpy.data.images.remove(rendered)
    elapsed = round(time.monotonic() - start, 3)
    meta.write_text(
        json.dumps(
            {
                "params": params,
                "seconds": elapsed,
                "cycles_seconds": round(cycle_elapsed, 4),
                "oidn_seconds": round(denoise, 4),
                "sha256": checksum(png),
            },
            indent=2,
        )
        + "\n"
    )
    print("RENDERED", tag, elapsed, flush=True)


def checksum(path):
    import hashlib

    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--shot", required=True)
    parser.add_argument("--preset", choices=["smoke", "preview"], required=True)
    parser.add_argument(
        "--mode", choices=["white", "evidence", "gray", "trial"], default="white"
    )
    parser.add_argument(
        "--frames", choices=["key", "start", "middle", "end"], default="key"
    )
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    s = bpy.context.scene
    if (
        bpy.app.version != (4, 3, 2)
        or s.render.engine != "CYCLES"
        or s.cycles.device != "CPU"
    ):
        raise RuntimeError("Requires Blender 4.3.2 Cycles CPU")
    project = load_project()
    region = s["region"]
    if (
        (region == "chikan" and (s.get("layout") != "D" or s.get("trial") is not None))
        or input_hash(project, region) != s["data_hash"]
        or manifest(s)["hash"] != s["manifest_hash"]
    ):
        raise ValueError("Stale scene or geometry, rebuild first")
    spec = project.film["render_presets"][args.preset]
    s.cycles.samples = spec["spp"]
    s.render.resolution_x, s.render.resolution_y = spec["size"]
    s.view_layers[0].cycles.denoising_store_passes = args.preset == "preview"
    evidence_view.apply(s, args.mode)
    if args.shot == "QA":
        frames = [0]
        shot = "QA"
    else:
        shot = next(
            (
                q
                for q in project.film["shots"]
                if q["id"] == args.shot and q["region"] == region
            ),
            None,
        )
        if not shot:
            raise ValueError("Shot not in region")
        n = shot["duration_s"] * s.render.fps
        keys = {"start": 0, "middle": n // 2, "end": n - 1}
        if args.frames == "key":
            frames = list(keys.values()) if args.preset == "preview" else [n // 2]
        else:
            frames = [keys[args.frames]]
    sha = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
    ).strip()
    for frame in frames:
        render(s, args, shot, frame, sha)


if __name__ == "__main__":
    main()
