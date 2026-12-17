"""Non-destructive, isolated S05 dress rehearsal. No production entry point."""

import bpy
import numpy as np
from gzw.seeds import rng_for
from .units import Parts
from .craft import Shape
from mathutils import Vector

# class, linear mean pigment, photographic reflectance normalization, relief strength
STYLE = {
    "stone": ("stone", (0.202, 0.213, 0.22), 0.16, 0.24),
    "granite": ("stone", (0.245, 0.225, 0.2), 0.16, 0.44),
    "blue_brick": ("blue_brick", (0.18, 0.187, 0.189), 0.094, 0.60),
    "red_brick": ("red_brick", (0.33, 0.148, 0.085), 0.184, 0.56),
    "lime": ("lime", (0.60, 0.56, 0.49), 0.25, 0.5),
    "wood": ("wood", (0.184, 0.096, 0.049), 0.045, 0.41),
    "teak": ("wood", (0.098, 0.054, 0.022), 0.045, 0.34),
    "linen": ("cloth", (0.54, 0.472, 0.362), 0.405, 0.32),
    "indigo": ("cloth", (0.045, 0.068, 0.094), 0.405, 0.32),
    "tile": ("tile", (0.117, 0.126, 0.127), 0.13, 0.35),
    "soil": ("soil", (0.215, 0.132, 0.082), 0.132, 0.53),
}
CLASSES = sorted({v[0] for v in STYLE.values()})


class Library:
    def __init__(self, s, cache, rows, neutral):
        self.images = {}
        self.span = {}
        self.neutral = neutral
        self.mats = {}
        for k in CLASSES:
            a = s.view_layers[0].aovs.add()
            a.type = "VALUE"
            a.name = "area_" + k
        for r in rows:
            k = r["category"]
            if k == "body":
                continue
            ch = r["asset_id"].split("/")[1]
            im = bpy.data.images.load(str(cache / r["original_sha256"]))
            if list(im.size) != r["dimensions"]:
                raise ValueError(im.name)
            im.colorspace_settings.name = "sRGB" if ch == "Diffuse" else "Non-Color"
            self.images[k, ch] = im
            self.span[k] = np.array(r["mm"][:2]) * 0.001

    def material(self, key, variant=2):
        if (key, variant) in self.mats:
            return self.mats[key, variant]
        k, base, mean, power = STYLE[key]
        color = np.array(base) * [0.68, 0.82, 1, 1.17, 1.39][variant]
        if k in ("blue_brick", "wood"):
            tone = (variant - 2) * 0.038
            color *= np.array([1 + tone, 1, 1 - tone])
        mat = bpy.data.materials.new(f"R2.{key}.{variant}")
        self.mats[key, variant] = mat
        mat.use_nodes = True
        t = mat.node_tree
        new = t.nodes.new
        link = t.links.new
        bs = t.nodes["Principled BSDF"]
        bs.inputs["Base Color"].default_value = (*color, 1)
        bs.inputs["Roughness"].default_value = 0.69
        if k == "cloth":
            bs.inputs["Sheen Weight"].default_value = 0.17
        a = new("ShaderNodeOutputAOV")
        a.aov_name = "area_" + k
        a.inputs["Value"].default_value = 1
        if self.neutral == k:
            return mat
        uv = new("ShaderNodeUVMap")
        uv.uv_map = "Cut"

        def sample(ch):
            n = new("ShaderNodeTexImage")
            n.image = self.images[k, ch]
            link(uv.outputs[0], n.inputs[0])
            return n.outputs[0]

        # Normalized diffuse retains grain and course mortar. Pigment varies by lot.
        h = new("ShaderNodeHueSaturation")
        h.inputs["Saturation"].default_value = (
            0.09 if k in ["wood", "red_brick"] else 0.022
        )
        link(sample("Diffuse"), h.inputs["Color"])
        mul = new("ShaderNodeMixRGB")
        mul.blend_type = "MULTIPLY"
        mul.inputs[0].default_value = 1
        mul.inputs[2].default_value = (*(color / mean), 1)
        gamma = new("ShaderNodeGamma")
        exponent = {
            "blue_brick": 0.36,
            "wood": 0.64,
            "stone": 0.77,
            "red_brick": 0.79,
        }.get(k, 1.0)
        gamma.inputs[1].default_value = exponent
        link(h.outputs[0], gamma.inputs[0])
        mul.inputs[2].default_value = (*(color / mean**exponent), 1)
        link(gamma.outputs[0], mul.inputs[1])
        fade = new("ShaderNodeMixRGB")
        fade.inputs[0].default_value = 0.925
        fade.inputs[1].default_value = (*color, 1)
        link(mul.outputs[0], fade.inputs[2])
        # Subtle masonry darkening and damp line follow local height, independent of UV.
        out = fade.outputs[0]
        if k in ["red_brick", "blue_brick", "wood", "stone", "soil"]:
            co = new("ShaderNodeTexCoord")
            n = new("ShaderNodeTexNoise")
            n.inputs["Scale"].default_value = 2.2
            n.inputs["Detail"].default_value = 5
            link(co.outputs["Object"], n.inputs["Vector"])
            m = new("ShaderNodeMath")
            m.operation = "MULTIPLY_ADD"
            m.inputs[1].default_value = 1.23
            m.inputs[2].default_value = 0.38
            link(n.outputs[0], m.inputs[0])
            variation = m.outputs[0]
            if k.endswith("brick"):
                sep = new("ShaderNodeSeparateXYZ")
                link(new("ShaderNodeNewGeometry").outputs["Position"], sep.inputs[0])
                lift = new("ShaderNodeMath")
                lift.operation = "MULTIPLY_ADD"
                lift.inputs[1].default_value = 0.99
                lift.inputs[2].default_value = -5.40
                link(sep.outputs["Z"], lift.inputs[0])
                damp = new("ShaderNodeMath")
                damp.operation = "ADD"
                damp.use_clamp = True
                link(lift.outputs[0], damp.inputs[0])
                link(variation, damp.inputs[1])
                adjusted = new("ShaderNodeMath")
                adjusted.operation = "MULTIPLY"
                link(variation, adjusted.inputs[0])
                link(damp.outputs[0], adjusted.inputs[1])
                variation = adjusted.outputs[0]
            mosaic = new("ShaderNodeMixRGB")
            mosaic.blend_type = "MULTIPLY"
            mosaic.inputs[0].default_value = 1
            link(out, mosaic.inputs[1])
            link(variation, mosaic.inputs[2])
            out = mosaic.outputs[0]
        link(out, bs.inputs["Base Color"])
        rough = new("ShaderNodeMath")
        rough.operation = "MULTIPLY_ADD"
        rough.inputs[1].default_value = 0.68
        rough.inputs[2].default_value = 0.235
        link(sample("Rough"), rough.inputs[0])
        link(rough.outputs[0], bs.inputs["Roughness"])
        norm = new("ShaderNodeNormalMap")
        norm.uv_map = "Cut"
        norm.inputs[0].default_value = power
        link(sample("nor_gl"), norm.inputs["Color"])
        link(norm.outputs[0], bs.inputs["Normal"])
        return mat


def project(obj, span, kind, rng):
    # Real lengths in metres. Each timber member and each flag has its own cutting origin.
    mesh = obj.data
    verts = np.empty((len(mesh.vertices), 3), np.float32)
    mesh.vertices.foreach_get("co", verts.ravel())
    verts = verts @ np.asarray(obj.matrix_world)[:3, :3].T
    axes = np.empty((len(mesh.polygons), 3), np.float32)
    mesh.polygons.foreach_get("normal", axes.ravel())
    axes = np.abs(axes @ np.asarray(obj.matrix_world)[:3, :3].T).argmax(1)
    loops = np.empty(len(mesh.loops), np.int32)
    mesh.loops.foreach_get("vertex_index", loops)
    lengths = np.empty(len(axes), np.int32)
    mesh.polygons.foreach_get("loop_total", lengths)
    axis = np.repeat(axes, lengths)
    p = verts[loops]
    u = np.where(axis == 0, p[:, 1], p[:, 0])
    v = np.where(axis == 2, p[:, 1], p[:, 2])
    if kind.endswith("brick") and obj.name.startswith("SH."):
        # Continue each bed horizontally through a return instead of restarting its phase.
        side = int(obj.name.split(".")[1])
        u = np.where(axis == 1, p[:, 1] + np.sign(p[:, 1]) * side * p[:, 0], u)
    if kind in ("wood", "stone") and (
        obj.name.startswith("SH.") or obj.name.startswith("R05")
    ):
        group = loops // 8
        offsets = np.array(
            [(rng.random(), rng.random()) for _ in range(group.max() + 1)]
        )[group]
        if kind == "wood" and len(verts) % 8 == 0:
            along = np.ptp(verts.reshape(-1, 8, 3), axis=1).argmax(1)[group]
            swap = (along != 2) & (axis != 2)
            u, v = np.where(swap, v, u), np.where(swap, u, v)
    else:
        offsets = np.array([rng.random(), rng.random()])
    coords = np.stack([u, v], axis=1) / span + offsets
    layer = mesh.uv_layers.new(name="Cut", do_init=False)
    layer.data.foreach_set("uv", np.ascontiguousarray(coords, dtype=np.float32).ravel())
    mesh.uv_layers.active = layer
    layer.active_render = True


def joinery(s, house):
    # Front depth is positive into the reveal. All front edges remain behind the jamb.
    name = house.name
    bounds = np.array([list(house.matrix_world @ Vector(v)) for v in house.bound_box])
    side = int(name.split(".")[1])
    x = (min if side > 0 else max)(bounds[:, 0])
    y = bounds[:, 1].mean()
    half = np.ptp(bounds[:, 1]) / 2
    p = Parts()
    rng = rng_for("finish/" + name, 1932)

    def beam(d, t, l, r, z, h):
        a, b = sorted([x + side * d, x + side * (d + t)])
        p.box(a, b, y + l, y + r, z, z + h)

    # Rebated jamb strips, bottom rail, pegged crossheads and stepped drip edges.
    for sign in (-1, 1):
        for at, w, d in [
            (1.047, 0.021, 0.065),
            (0.984, 0.018, 0.092),
            (0.946, 0.021, 0.128),
        ]:
            c = sign * at
            beam(d, 0.067, c - w, c + w, 5.305, 2.18)
        for z in (5.31, 7.38):
            c = sign * 1.01
            beam(0.039, 0.082, c - 0.063, c + 0.063, z, 0.098)
        for j in range(3):
            at = sign * (1.02 - j * 0.048)
            beam(0.048 + j * 0.03, 0.06, at - 0.018, at + 0.018, 9.185, 1.32)
        c = sign * (half - 0.09)
        beam(-0.031, 0.032, c - 0.048, c + 0.048, 8.63, 2.28)
    for z, h in [
        (5.293, 0.033),
        (7.463, 0.035),
        (7.559, 0.042),
        (9.097, 0.053),
        (10.51, 0.045),
    ]:
        beam(0.025, 0.145, -1.078, 1.078, z, h)
    for j in range(3):
        c = -0.569 + j * 0.57
        for z in (7.78, 8.09):
            beam(0.006, 0.16, c - 0.059, c + 0.059, z, 0.03)
    # Lattice transoms in the existing upper window, panel and batten variations.
    for j in range(12):
        c = -1.12 + j * 2.24 / 12
        for z in (9.244, 10.367):
            beam(0.253, 0.034, c + 0.016, c + 2.24 / 12 - 0.016, z, 0.023)
    w = rng.choice([0.042, 0.058, 0.071])
    for z in [8.326, 8.451, 8.513]:
        beam(-0.027, 0.028, -half + 0.018, half - 0.018, z, w * 0.61)
    # Follow the approved R1 board opening; the old solid brick backing stays
    # in place. A second set of wood leaves sits against it within the recess.
    cut = rng_for("chikan/" + name + "/boards", 1932)
    count = cut.choice((10, 12, 14))
    gap = cut.choice((0, 0, 1, 2, 3))
    opening = gap * 2.16 / count
    if gap:
        for j in range(2 * gap):
            v = -opening + j * 2.16 / count
            beam(0.464, 0.062, v + 0.002, v + 2.16 / count - 0.002, 5.232, 7.60)
        for z in (5.44, 7.28):
            beam(0.428, 0.037, -opening, opening, z, 0.069)
    # Small iron pull on the existing paired vertical handles. No plates, text or signage.
    h = Shape()
    for sign in (-1, 1):
        yy = y + sign * (0.13 + opening)
        for z in [6.179, 6.538]:
            h.tube((x + side * 0.254, yy, z), (x + side * 0.211, yy, z), 0.014, n=12)
        h.tube(
            (x + side * 0.211, yy, 6.179), (x + side * 0.211, yy, 6.538), 0.011, n=12
        )
        h.hoop(x + side * 0.211, yy, 6.427, 0.055, 0.007, 20, True)
        for zz in (5.366, 7.426):
            h.tube(
                (x + side * 0.052, y + sign * 1.01, zz),
                (x + side * 0.032, y + sign * 1.01, zz),
                0.018,
                0.013,
                12,
            )
    metal = bpy.data.meshes.new(name + ".pins")
    metal.from_pydata(h.verts, [], h.faces)
    metal.materials.append(bpy.data.materials["trial.iron"])
    metal.update()
    pins = bpy.data.objects.new(metal.name, metal)
    s.collection.objects.link(pins)
    pins["shot"] = "S05"
    pins["form"] = "U"
    pins["lot"] = name
    pins["surface"] = "iron"
    mesh = bpy.data.meshes.new(name + ".joints")
    mesh.from_pydata(p.verts, [], p.faces)
    mesh.update()
    ob = bpy.data.objects.new(mesh.name, mesh)
    s.collection.objects.link(ob)
    ob["surface"] = "wood"
    ob["lot"] = name
    ob["form"] = "U"
    ob["shot"] = "S05"
    return ob


def furnish(s, lib):
    houses = [
        o for o in s.objects if o.name.startswith("SH.") and len(o.name.split(".")) == 3
    ]
    assert len(houses) == 84
    for o in houses:
        joinery(s, o)
    for o in list(s.objects):
        key = o.get("surface")
        if o.type != "MESH" or key not in STYLE or o.get("shot", "S05") != "S05":
            continue
        if o.data.users > 1:
            o.data = o.data.copy()
        k = STYLE[key][0]
        rng = rng_for("S05/cut/" + o.name, 1932)
        o.data.materials.clear()
        o.data.materials.append(
            lib.material(
                key,
                rng.choice([0, 1, 2, 3, 4])
                if k in ("wood", "blue_brick")
                else rng.choice([1, 2, 3]),
            )
        )
        project(o, lib.span[k], k, rng)
        if o.name.startswith("SH.") or o.name in (
            "R05.flags",
            "R05.drain",
            "R05.covers",
        ):
            b = o.modifiers.new("Hand dressed", "BEVEL")
            b.width = 0.003 if k == "wood" else 0.005
            b.segments = 2
            b.harden_normals = True
            b.use_clamp_overlap = True
