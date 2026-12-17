"""One isolated S05 instant; QA views and ablation runs never enter the master."""

import argparse, json, os, resource, subprocess, sys, time
from pathlib import Path
from hashlib import sha256
import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
from t7a_r2_surfaces import CACHE, PIN, verify
from t7a_r2_body_probe import R1
from gzw.model import load_project
from gzw.r2_human import DERIVATIVE, encode, fit, inputs
from gzw.r2_intake import sha, CAST
from gzw_bl.scene import manifest, input_hash
from gzw_bl import evidence_view
from gzw_bl.take import take
from gzw_bl.r2_street import Library, furnish, STYLE, CLASSES
from gzw_bl.r2_tailor import dress


def audit(s, lib, cast):
    dg = bpy.context.evaluated_depsgraph_get()
    rows = {}
    tri = 0
    active = set()
    for ob in s.objects:
        if ob.type != "MESH" or ob.hide_render:
            continue
        o = ob.evaluated_get(dg)
        mesh = o.data
        tri += len(mesh.loop_triangles)
        slots = [m.name for m in mesh.materials]
        if o.get("surface") in STYLE:
            assert slots[0].startswith("R2." + o["surface"] + "."), o.name
        if o.name.endswith(".tailor"):
            assert o.parent.name in CAST and o.modifiers[0].object == o.parent
            active.add(o.parent.name)
            assert set(p.material_index for p in mesh.polygons) == {0, 1, 2, 3}
        if any(k.startswith("R2.") for k in slots):
            assert mesh.uv_layers.get("Cut")
            xyz = np.empty((len(mesh.vertices), 3), np.float32)
            mesh.vertices.foreach_get("co", xyz.ravel())
            uv = np.empty((len(mesh.loops), 2), np.float32)
            mesh.uv_layers["Cut"].data.foreach_get("uv", uv.ravel())
            assert np.isfinite(uv).all() and np.isfinite(xyz).all()
            rows[ob.name] = [
                slots,
                len(mesh.polygons),
                sha256(xyz.tobytes() + uv.tobytes()).hexdigest(),
            ]
    assert active == CAST
    mats = {}
    for (key, variant), mat in lib.mats.items():
        k = STYLE[key][0]
        t = mat.node_tree
        b = (
            next(
                n for n in t.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output
            )
            .inputs["Surface"]
            .links[0]
            .from_node
        )
        assert b.type == "BSDF_PRINCIPLED" and b.inputs["Alpha"].default_value == 1

        def trace(socket):
            files = []
            for edge in socket.links:
                n = edge.from_node
                assert not n.mute
                if n.type == "TEX_IMAGE":
                    assert n.inputs[0].links[0].from_node.uv_map == "Cut"
                    files.append(n.image)
                for i in n.inputs:
                    files.extend(trace(i))
            return files

        mats[mat.name] = {}
        if k != lib.neutral:
            fade = next(
                n for n in t.nodes if n.type == "MIX_RGB" and n.blend_type == "MIX"
            )
            assert (
                0.92 <= fade.inputs[0].default_value <= 0.93
                and not fade.inputs[0].is_linked
            )
            assert any(
                n.type == "NORMAL_MAP" and n.inputs[0].default_value >= 0.2
                for n in t.nodes
            )
        for socket, ch in [
            ("Base Color", "Diffuse"),
            ("Roughness", "Rough"),
            ("Normal", "nor_gl"),
        ]:
            imgs = trace(b.inputs[socket])
            if k != lib.neutral:
                assert imgs == [lib.images[k, ch]], (mat.name, ch)
                mats[mat.name][socket] = Path(imgs[0].filepath).name
            else:
                assert not imgs
    return dict(triangles=tri, visible_bindings=rows, materials=mats, cast=cast)


def assemble(s, neutral):
    rows = verify(CACHE)
    raw = encode(fit(inputs(CACHE)))
    assert sha256(raw).hexdigest() == DERIVATIVE
    p = load_project()
    assert bpy.app.version == (4, 3, 2) and s.render.engine == "CYCLES"
    assert (
        s["layout"] == "D"
        and s["region"] == "chikan"
        and manifest(s)["hash"] == s["manifest_hash"] == R1
        and s["data_hash"] == input_hash(p, "chikan")
    )
    shot = next(q for q in p.film["shots"] if q["id"] == "S05")
    evidence_view.apply(s, "trial")
    lib = Library(s, CACHE, rows, neutral)
    cast = dress(s, lib, json.loads(raw))
    furnish(s, lib)
    take(s, shot, 288)
    s.view_settings.exposure = -0.25
    return lib, cast


def run(a):
    start = time.monotonic()
    s = bpy.context.scene
    out = ROOT / "out/T7A_R2" / a.id
    out.mkdir(exist_ok=False)
    lib, cast = assemble(s, a.neutral)
    w, h, n = {
        "master": (1920, 1080, 64),
        "proof": (800, 450, 12),
        "audit": (800, 450, 12),
    }[a.mode]
    if a.view != "street":
        assert a.mode == "proof"
        cam = s.camera
        pos, look = {
            "back": ((-41.39, 8.75, 6), (-41.47, 5.54, 5.9)),
            "side": ((-44.35, 5.45, 6), (-41.47, 5.54, 5.9)),
            "front": ((-41.51, 2.51, 6), (-41.47, 5.54, 5.9)),
            "door": ((-43.82, 6, 6.74), (-39.52, 7.96, 6.5)),
            "lime": ((0, 0, 0), (0, 0, 0)),
        }[a.view]
        if a.view == "lime":
            o = next(o for o in s.objects if o.name.startswith("B08.walllime."))
            look = o.matrix_world @ sum((Vector(q) for q in o.bound_box), Vector()) / 8
            pos = look + Vector((4, 0, 0))
        cam.location = pos
        cam.rotation_euler = (
            (Vector(look) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
        )
        cam.data.lens = 32
        cam.data.dof.focus_distance = (Vector(look) - Vector(pos)).length
    s.cycles.device = "CPU"
    s.cycles.samples = n
    s.cycles.use_adaptive_sampling = True
    s.cycles.adaptive_threshold = 0.02
    s.cycles.max_bounces = 4
    s.cycles.diffuse_bounces = s.cycles.glossy_bounces = 2
    s.cycles.transmission_bounces = 4
    s.render.resolution_x = w
    s.render.resolution_y = h
    s.render.resolution_percentage = 100
    s.render.use_motion_blur = True
    s.render.motion_blur_shutter = 0.5
    s.view_layers[0].cycles.denoising_store_passes = True
    bpy.context.view_layer.update()
    meta = audit(s, lib, cast)
    digest = sha256(json.dumps(meta, sort_keys=True).encode()).hexdigest()
    (out / "binding.json").write_text(json.dumps(meta, sort_keys=True, indent=1))
    cam = s.camera
    record = dict(
        sha=subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
        job=vars(a),
        lock=PIN,
        manifest=R1,
        candidate=digest,
        shot="S05",
        frame=s.frame_current,
        exposure=s.view_settings.exposure,
        look=s.view_settings.look,
        display=s.view_settings.view_transform,
        camera=list(cam.location),
        rotation_xyz_rad=list(cam.rotation_euler),
        lens_mm=cam.data.lens,
        focus=cam.data.dof.focus_distance,
        fstop=cam.data.dof.aperture_fstop,
        shift_y=cam.data.shift_y,
        seed=s.cycles.seed,
        fps=s.render.fps,
        size=[w, h],
        spp=n,
        device=s.cycles.device,
        engine=s.render.engine,
        blender=bpy.app.version_string,
        adaptive=s.cycles.use_adaptive_sampling,
        threshold=s.cycles.adaptive_threshold,
        shutter=s.render.motion_blur_shutter,
        blur=s.render.use_motion_blur,
        bounces=s.cycles.max_bounces,
        mist=0.22,
        triangles=meta["triangles"],
        images=len(lib.images),
        build_seconds=time.monotonic() - start,
    )

    def save():
        (out / "job.json").write_text(json.dumps(record, indent=2))
        print("R2", record, flush=True)

    record["mesh_objects"] = sum(o.type == "MESH" for o in s.objects)
    record["visible_mesh_objects"] = sum(
        o.type == "MESH" and not o.hide_render for o in s.objects
    )
    record["evaluated_instances"] = sum(
        o.is_instance for o in bpy.context.evaluated_depsgraph_get().object_instances
    )
    record["materials"] = len(lib.mats)
    record["decoded_rgb_bytes"] = sum(
        x.size[0] * x.size[1] * 3 for x in lib.images.values()
    )
    record["binding_sha256"] = sha(out / "binding.json")
    save()
    if a.mode == "audit":
        # Use an independent reopened file, reacquire every pointer and hash the actual dependencies.
        images = {key: m.name for key, m in lib.images.items()}
        mats = {key: m.name for key, m in lib.mats.items()}
        f = out / "check.blend"
        bpy.ops.wm.save_as_mainfile(filepath=str(f), relative_remap=False)
        bpy.ops.wm.open_mainfile(filepath=str(f), use_scripts=False)
        lib.images = {key: bpy.data.images[name] for key, name in images.items()}
        lib.mats = {
            key: bpy.data.materials[name]
            for key, name in mats.items()
            if name in bpy.data.materials
        }
        for m in lib.images.values():
            assert sha(Path(m.filepath)) == Path(m.filepath).name
        restored = audit(bpy.context.scene, lib, cast)
        assert restored == meta, "changed on reload"
        print("PASS RELOAD", digest, flush=True)
        return
    fmt = s.render.image_settings
    fmt.file_format = "OPEN_EXR_MULTILAYER"
    fmt.color_depth = "32"
    fmt.color_mode = "RGBA"
    s.render.filepath = str(out / "passes.exr")
    t = time.monotonic()
    if bpy.ops.render.render(write_still=True) != {"FINISHED"}:
        raise RuntimeError("Cycles")
    record.update(cycles_seconds=time.monotonic() - t, passes=sha(out / "passes.exr"))
    subprocess.run(
        [
            os.environ["DEV"],
            str(ROOT / "scripts/preview_passes.py"),
            str(out),
            str(w),
            str(h),
            "0.22",
            "preview",
            "trial",
        ],
        check=True,
    )
    fmt.file_format = "PNG"
    fmt.color_depth = "8"
    fmt.color_mode = "RGB"
    rendered = bpy.data.images.load(str(out / "display.exr"))
    rendered.save_render(str(out / "trial.png"), scene=s)
    record.update(
        oidn_seconds=float((out / "oidn_seconds.txt").read_text()),
        seconds=time.monotonic() - t,
        sha256=sha(out / "trial.png"),
        rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
    )
    save()


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("mode", choices=["proof", "audit", "master"])
    p.add_argument("id")
    p.add_argument("--neutral", choices=CLASSES)
    p.add_argument("--view", default="street")
    a = p.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    assert a.id.isidentifier() and not (a.neutral and a.mode != "proof")
    run(a)
