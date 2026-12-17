"""One Blender process per batch. Work requests contain exact source-frame numbers."""

import json
import resource
import sys
from argparse import Namespace
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
from render_shot import render

from gzw.model import load_project
from gzw.seeds import object_seed
from gzw_bl import evidence_view
from gzw_bl.scene import input_hash, manifest


def device(scene, gpu):
    if not gpu:
        scene.cycles.device = "CPU"
        return "CPU"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for backend in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = backend
            prefs.refresh_devices()
        except (ValueError, TypeError, RuntimeError):
            continue
        if any(d.type == backend for d in prefs.devices):
            for d in prefs.devices:
                d.use = d.type == backend
            scene.cycles.device = "GPU"
            return backend
    raise RuntimeError("explicit GPU runner has no OptiX/CUDA device")


def batch(path):
    p = load_project()
    s = bpy.context.scene
    jobs = json.loads(path.read_text())
    region = s["region"]
    shots = {q["id"]: q for q in p.film["shots"] if q["region"] == region}
    actual = manifest(s)["hash"]
    if (
        s["manifest_hash"] != actual
        or s["data_hash"] != input_hash(p, region)
        or (
            region == "chikan"
            and (s.get("layout") != "D" or s.get("trial") is not None)
        )
    ):
        raise ValueError("stale scene")
    if bpy.app.version != (4, 3, 2) or s.render.engine != "CYCLES":
        raise RuntimeError("Requires Cycles 4.3.2")
    backend = device(s, jobs[0]["gpu"])
    for j in jobs:
        if j["manifest"] != actual:
            raise ValueError("manifest mismatch")
        shot = shots[j["shot"]]
        preset = j["preset"]
        cfg = p.film["render_presets"][preset]
        w, h = j["size"]
        spp = j["spp"]
        if preset == "final":
            if (w, h, spp) not in [
                (1920, 1080, 64),
                (1920, 1080, 48),
                (1920, 1080, 32),
                (1280, 720, 32),
            ]:
                raise ValueError("unapproved quality")
        elif [w, h] != cfg["size"] or spp != cfg["spp"]:
            raise ValueError("wrong preset")
        s.render.resolution_percentage = 100
        s.render.resolution_x, s.render.resolution_y = w, h
        s.cycles.samples = spp
        s.cycles.use_adaptive_sampling = preset == "final"
        s.cycles.adaptive_threshold = 0.02
        s.cycles.max_bounces = 4
        s.cycles.diffuse_bounces = s.cycles.glossy_bounces = 2
        s.cycles.transmission_bounces = 4
        s.render.use_persistent_data = True
        s.render.use_motion_blur = True
        s.render.motion_blur_shutter = 0.5
        s.view_layers[0].cycles.denoising_store_passes = preset != "smoke"
        evidence_view.apply(s, j["mode"])
        directory = Path(j["directory"])
        args = Namespace(
            stage="T6",
            shot=j["shot"],
            mode=j["mode"],
            preset=preset,
            directory=directory,
            device=backend,
            force=False,
            farm=j["identity"],
        )
        for f in j["frames"]:
            if not 0 <= f < shot["duration_s"] * 24:
                raise ValueError("frame outside source")
            if j["identity"] not in ("benchmark", "T6-static-64", "T7A-static-64"):
                # A new sample stream per source instant; share the 18 dissolve handles.
                key = (
                    f"S07/{f - 942}"
                    if j["shot"] == "S06" and f >= 942
                    else f"{j['shot']}/{f}"
                )
                s.cycles.seed = object_seed("film/" + key, p.common["global_seed"]) % (
                    2**31
                )
            render(s, args, shot, f, j["commit"])
            print(
                "PEAK_KIB",
                j["shot"],
                f,
                resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,
                flush=True,
            )


if __name__ == "__main__":
    batch(Path(sys.argv[-1]))
