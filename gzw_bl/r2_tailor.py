"""S05 mesh tailoring in rest metres. No exposed torso or original rigid sleeves."""

from math import sin, cos, tau, exp
import bpy
import numpy as np
from gzw.seeds import rng_for
from gzw.r2_intake import CAST
from gzw.r2_human import DERIVATIVE


def pigment(name, rgb, rough):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t = m.node_tree
    b = t.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    n = t.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 87
    p = t.nodes.new("ShaderNodeBump")
    p.inputs["Distance"].default_value = 0.00055
    t.links.new(n.outputs[0], p.inputs["Height"])
    t.links.new(p.outputs[0], b.inputs["Normal"])
    return m


def clamp(x):
    return min(1, max(0, x))


def pattern(source, index, span):
    # Sample spans in the fitted mesh, excluding hands and forearms from chest estimates.
    rng = rng_for("S05/tailor/" + str(index), 1932)
    v = np.array(source["vertices"])
    xyz = []
    faces = []
    slots = []
    tex = []
    weights = []
    src = [{} for _ in v]
    for name, vals in source["weights"].items():
        for i, w in vals:
            src[i][name] = w
    arm = np.array(
        [
            any(k.startswith(("arm", "elbow")) and w > 0.49 for k, w in row.items())
            for row in src
        ]
    )
    morph = rng.uniform(0.95, 1.035)
    phase = rng.uniform(0, tau)
    # Exposed skin islands retain exact face adjacency, weights and source UV.
    remap = {}
    uvs = np.array(source["uv"]).reshape(-1, 4, 2)
    fs = np.asarray(source["faces"])
    centers = v[fs].mean(1)
    z = centers[:, 2]
    keep = (
        ((z > 1.402) & ((z > 1.445) | (abs(centers[:, 0]) < 0.065)))
        | ((z < 1.105) & arm[fs].all(1))
        | (z < 0.185)
    )
    for j in np.flatnonzero(keep):
        face = fs[j]
        x, y, h = centers[j]
        scalp = h > 1.537 + 0.59 * y + 0.012 * sin(29 * x + phase) and (
            abs(x) < 0.071 or h > 1.59
        )
        slots.append(3 if scalp else 2)
        for i in face:
            if i not in remap:
                remap[i] = len(xyz)
                pos = v[i].copy()
                if h > 1.37:
                    pos[0] *= morph
                    if pos[2] > 1.536 + 0.59 * pos[1]:
                        pos[0] *= 1.045
                        pos[1] -= 0.004
                        pos[2] += 0.003
                elif arm[i]:
                    pos[0] += np.sign(pos[0]) * 0.020 * clamp((1.13 - pos[2]) / 0.24)
                elif h < 0.185:
                    pos[2] += 0.009 * clamp((0.14 - pos[2]) / 0.04)
                xyz.append(pos)
                weights.append(src[i])
        faces.append([remap[i] for i in face])
        tex.extend(uvs[j])
    num = len(xyz)

    def band(rows, spokes, slot, profile, weight, part):
        # One UV seam down the inside or front of each panel; no seams across elbows.
        start = len(xyz)
        for i in range(rows):
            t = i / (rows - 1)
            for j in range(spokes):
                a = tau * j / spokes + 1.5708
                x, y, z, r, d, wr = profile(t, a)
                xyz.append([x + (r + wr) * cos(a), y + (d + wr) * sin(a), z])
                weights.append(weight(z, a))
            if not i:
                continue
            for j in range(spokes):
                k = start + i * spokes + j
                l = start + i * spokes + (j + 1) % spokes
                assert k - spokes >= start
                faces.append([k - spokes, l - spokes, l, k])
                slots.append(slot)
                for n, q in [(k - spokes, j), (l - spokes, j + 1), (l, j + 1), (k, j)]:
                    tex.append([q / spokes * part / span[0], xyz[n][2] / span[1]])

    def pair(a, b, t):
        t = clamp(t)
        return {a: 1 - t, b: t}

    chest = v[(~arm) & (abs(v[:, 2] - 1.245) < 0.035)]
    breadth = min(0.196, np.ptp(chest[:, 0]) * 0.5 + 0.027) * morph
    length = rng.uniform(0.793, 0.827)

    def jacket(t, a):
        h = length + t * (1.415 - length)
        ripple = sin(8 * a + phase + 2 * t) + 0.48 * cos(15 * a - 6 * t)
        drape = 0.009 * ripple * (1 - 0.48 * t) + 0.0047 * sin(
            (53 + 12 * cos(phase)) * t + 2 * a + phase + 4.1 * sin(a * 3 + t * 7)
        ) * exp(-(((t - 0.46) / 0.33) ** 2))
        side = abs(cos(a))
        h += (
            0.012 * (1 - t) * sin(a * 3 + phase)
            + 0.006 * sin(6 * a + phase) * exp(-t * 10)
            - 0.029 * side * t**8
        )
        r = np.interp(
            t,
            [0, 0.38, 0.82, 0.905, 0.947, 1],
            [0.195, 0.175, breadth, 0.187, 0.158, 0.062],
        )
        d = np.interp(t, [0, 0.38, 0.72, 0.91, 1], [0.179, 0.139, 0.132, 0.095, 0.079])
        return (
            0,
            0.005 + 0.028 * sin(t * 3.4) + 0.015 * t**7,
            h,
            r,
            d,
            drape
            + 0.003 * (t < 0.022)
            + 0.005 * (sin(a) > 0.997)
            + 0.003 * (sin(a) < -0.998)
            + 0.0025 * exp(-(((t - 0.83) / 0.013) ** 2)),
        )

    def core(z, a):
        return pair("pelvis", "trunk", (z - 0.83) / 0.21)

    band(57, 64, 0, jacket, core, 1.07)
    band(
        5,
        44,
        0,
        lambda t, a: (
            0,
            0.018,
            1.364 + t * 0.067,
            0.068 + 0.016 * (1 - t),
            0.08,
            0.001 * sin(7 * a) + 0.002 * (t > 0.8),
        ),
        core,
        0.49,
    )
    for side in [-1, 1]:
        key = str(side)
        sh = v[(abs(v[:, 2] - 1.245) < 0.04) & arm & (v[:, 0] * side > 0.12)]
        cx = np.mean(sh[:, 0])
        radius = max(0.054, np.ptp(sh[:, 0]) * 0.5 + 0.022)

        def sleeve(t, a):
            h = 1.037 + t * 0.331 + 0.035 * sin(phase) * (1 - t)
            r = np.interp(
                t,
                [0, 0.45, 0.77, 0.9, 0.97, 1],
                [0.069, 0.063, radius + 0.004, radius, 0.041, 0.008],
            )
            h += (
                0.009 * sin(3 * a + phase) * (1 - t)
                + 0.01 * t
                - 0.011 * side * cos(a) * t**3
            )
            wr = (
                0.004 * sin(6 * a + phase + 2 * t)
                + 0.003 * cos(30 * t + 3 * sin(a * 2 + t * 4))
                + 0.004 * (t < 0.09)
            )
            return cx - side * 0.077 * t**3, 0.004, h, r, r * 1.15, wr * (1 - t**6)

        def arm_w(h, a):
            if h > 1.29:
                return pair("arm" + key, "trunk", (h - 1.29) / 0.089)
            return pair("elbow" + key, "arm" + key, (h - 0.98) / 0.14)

        band(29, 32, 0, sleeve, arm_w, 0.44)
        leg = v[(v[:, 0] * side > 0) & (abs(v[:, 2] - 0.45) < 0.025)]
        kx = np.mean(leg[:, 0])
        ankle = rng.uniform(0.101, 0.146)

        def trouser(t, a):
            h = ankle + (0.887 - ankle) * t
            r = np.interp(
                t,
                [0, 0.15, 0.45, 0.64, 0.785, 1],
                [0.063, 0.071, 0.07, 0.079, 0.056, 0.053],
            )
            d = np.interp(
                t, [0, 0.25, 0.48, 0.88, 1], [0.078, 0.086, 0.081, 0.088, 0.085]
            )
            wave = sin(6 * a + phase + side + 3 * t) * 0.003 + 0.0032 * sin(
                (48 + 9 * sin(phase)) * t + phase + side + 3.5 * cos(a * 3 - 7 * t)
            ) * (
                0.22
                + exp(-(((t - 0.42) / 0.11) ** 2))
                + exp(-(((t - 0.12) / 0.12) ** 2))
            )
            return (
                kx + (0.004 - 0.026 * clamp((t - 0.64) / 0.16)) * side,
                -0.015 * sin(t * 4.4),
                h + 0.004 * cos(a * 3 + side),
                r,
                d,
                wave + 0.004 * (t < 0.035),
            )

        def leg_w(h, a):
            if h > 0.69:
                return pair("hip" + key, "pelvis", (h - 0.69) / 0.135)
            return pair("knee" + key, "hip" + key, (h - 0.37) / 0.16)

        band(59, 36, 1, trouser, leg_w, 0.52)
    # Eye beds sit behind the original eyelids. No portrait or named identity.
    for sign in (-1, 1):

        def eye(t, a):
            angle = (t - 0.5) * 3.12
            return (
                sign * 0.031 * morph,
                0.116,
                1.54 + 0.011 * sin(angle),
                0.012 * cos(angle),
                0.012 * cos(angle),
                0,
            )

        band(9, 16, 3, eye, lambda h, a: {"head": 1.0}, 0.075)
    # Packed arrays stay anonymous and retain the per-vertex lineage.
    groups = {k: [] for k in source["weights"]}
    for i, ws in enumerate(weights):
        for k, w in ws.items():
            if w > 0:
                groups[k].append((i, float(w)))
    return dict(vertices=xyz, faces=faces, uv=tex, weights=groups), slots, num


def dress(s, lib, source):
    hair = pigment("R2.hair", (0.018, 0.012, 0.009), 0.53)
    mapping = {}
    for idx, name in enumerate(sorted(CAST)):
        rig = s.objects[name]
        # Modest variations of head direction around the local vertical, retained pitch keys.
        rig.pose.bones["head"].rotation_euler.y = [
            -0.18,
            0.05,
            0.21,
            -0.07,
            0.09,
            -0.12,
            0.12,
            -0.2,
        ][idx]
        assert rig["shot"] == "S05" and rig["mode"] == "walk"
        old = [o for o in s.objects if o.get("actor") == name and o.type == "MESH"]
        shirt = "linen" if not idx % 2 else "indigo"
        assert any(o.name == name + ".trunk." + shirt for o in old)
        model, slots, num = pattern(source, idx, lib.span["cloth"])
        obj = bind(s, rig, model)
        obj.name = name + ".tailor"
        obj["shot"] = "S05"
        obj["actor"] = name
        obj["form"] = "U"
        obj["source"] = DERIVATIVE
        mesh = obj.data
        mesh.uv_layers[0].name = "Cut"
        for mat in [
            lib.material(shirt, [3, 2, 1, 4, 0, 1, 2, 3][idx]),
            lib.material("indigo", [1, 0, 2, 0][idx % 4]),
            pigment(
                "R2.skin" + str(idx),
                np.array([0.34, 0.155, 0.078]) * (0.78 + 0.07 * (idx % 5)),
                0.54,
            ),
            hair,
        ]:
            mesh.materials.append(mat)
        mesh.polygons.foreach_set("material_index", np.array(slots, np.int32))
        mesh.polygons.foreach_set("use_smooth", np.ones(len(slots), bool))
        mesh.update()
        mapping[name] = dict(
            source=DERIVATIVE,
            base_vertices=num,
            tailored_vertices=len(mesh.vertices) - num,
            slots=sorted(set(slots)),
            replacement=obj.name,
            retained=[],
            replaced=[],
        )
        for o in old:
            if (
                ".foot" in o.name
                and o.name.endswith(".cane")
                or o.name.endswith((".head.cane", ".head.teak"))
            ):
                mapping[name]["retained"].append(o.name)
            else:
                mapping[name]["replaced"].append(o.name)
                bpy.data.objects.remove(o, do_unlink=True)
    return mapping


def bind(scene, rig, model):
    name = rig.name + ".tailored"
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(model["vertices"], [], model["faces"])
    mesh.update()
    assert not mesh.validate() and len(mesh.vertices) == len(model["vertices"])
    uv = mesh.uv_layers.new(name="Source")
    uv.data.foreach_set("uv", np.asarray(model["uv"], dtype=np.float32).ravel())
    obj = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(obj)
    obj.parent = rig
    assert set(model["weights"]) == set(rig.data.bones.keys())
    for k, assignments in model["weights"].items():
        group = obj.vertex_groups.new(name=k)
        for idx, w in assignments:
            group.add([idx], w, "REPLACE")
    assert all(abs(sum(g.weight for g in v.groups) - 1) < 1e-5 for v in mesh.vertices)
    mod = obj.modifiers.new("StreetRig", "ARMATURE")
    mod.object = rig
    mod.use_deform_preserve_volume = True
    return obj
