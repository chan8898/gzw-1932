"""Parametric rewriting of branch tips into forked shoots and terminal rosettes."""

from math import cos, sin, tau

import bpy
import numpy as np
from mathutils import Vector

LEAVES = ("leaf", "sunleaf", "oldleaf", "frond")


def bake():
    # Rasterise a blade, petiole and veins; bake alpha into a packed RGBA image.
    v, u = (np.indices((128, 64)) + 0.5) / np.array([128, 64])[:, None, None]
    x = 2 * u - 1
    for palm in (False, True):
        width = np.sin(np.pi * v) ** (0.69 if palm else 0.51) * (0.55 + 0.43 * v)
        mask = (abs(x) < width) | ((abs(x) < 0.027) & (v < 0.5))
        veins = (abs(x) < 0.028) | (abs((v * 11 - abs(x) * 1.6) % 1 - 0.5) < 0.047)
        luminance = 0.68 + 0.18 * v + 0.13 * veins - 0.12 * abs(x)
        im = bpy.data.images.new("Feather" if palm else "Blade", 64, 128, alpha=True)
        im.colorspace_settings.name = "Non-Color"
        im.pixels.foreach_set(
            np.stack([luminance] * 3 + [mask], axis=-1).astype("f").ravel()
        )
        im.pack()
        for leaf in LEAVES:
            if (leaf == "frond") != palm:
                continue
            for mode in [
                "gray",
                "white",
                "trial",
                "form.A",
                "form.B",
                "form.C",
                "form.U",
            ]:
                if mode.startswith("form"):
                    m = bpy.data.materials[mode].copy()
                    m.name = mode + "." + leaf
                    m.use_fake_user = True
                else:
                    m = bpy.data.materials[mode + "." + leaf]
                nt = m.node_tree
                bs = nt.nodes["Principled BSDF"]
                tex = nt.nodes.new("ShaderNodeTexImage")
                tex.image = im
                nt.links.new(tex.outputs["Alpha"], bs.inputs["Alpha"])
                if not mode.startswith("form"):
                    mul = nt.nodes.new("ShaderNodeMixRGB")
                    mul.blend_type = "MULTIPLY"
                    mul.inputs[0].default_value = 1
                    mul.inputs[1].default_value = bs.inputs["Base Color"].default_value
                    nt.links.new(tex.outputs["Color"], mul.inputs[2])
                    nt.links.new(mul.outputs[0], bs.inputs["Base Color"])


def card(shape, p, vec, width, roll):
    across = vec.cross(Vector((0, 0, 1))).normalized()
    d = (cos(roll) * across + sin(roll) * vec.normalized().cross(across)) * width * 0.5
    shape.quad(p - d, p + d, p + vec + d, p + vec - d)


def uv(objects):
    for o in objects:
        if o["surface"] in LEAVES:
            layer = o.data.uv_layers.new()
            layer.data.foreach_set(
                "uv",
                np.tile(np.array([0, 0, 1, 0, 1, 1, 0, 1], "f"), len(o.data.polygons)),
            )


def radial(a, r, z):
    return Vector((cos(a) * r, sin(a) * r, z))


def shoots(m, rng, tips, depth, length, size, red=0):
    # F -> F[+F][-F], final F -> leaf whorl
    for d in range(depth):
        children = []
        for p, a in tips:
            for turn in (-0.86, 0.0, 0.86):
                b = a + turn + rng.uniform(-0.38, 0.38)
                q = p + radial(
                    b,
                    length * rng.uniform(0.65, 1.1),
                    length * rng.uniform(-0.32, 0.75),
                )
                m("bark").tube(p, q, 0.043 / (d + 1), 0.018 / (d + 1), 5)
                children.append((q, b))
        tips = children
        length *= 0.55
    for p, a in tips:
        for i in range(11):
            angle = a + i * tau / 11
            tone = (
                "oldleaf"
                if rng.random() < red
                else rng.choice(("sunleaf", "leaf", "leaf"))
            )
            # Irregular petiole tilt without changing any historical planting position.
            angle += 0.24 * sin(3 * a + i * 2.17)
            card(
                m(tone),
                p,
                radial(
                    angle, rng.uniform(0.64, 1.12) * size, rng.uniform(-0.6, 0.8) * size
                ),
                size * 0.49,
                rng.uniform(-1, 1),
            )
