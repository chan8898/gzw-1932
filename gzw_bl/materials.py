"""Metre-scale, self-contained shader graphs. The trial palette is illustrative only."""

import bpy

TRIAL = {
    "lime": (0.70, 0.63, 0.51),
    "granite": (0.52, 0.49, 0.46),
    "blue_brick": (0.27, 0.35, 0.39),
    "red_brick": (0.43, 0.14, 0.09),
    "stone": (0.29, 0.36, 0.39),
    "road": (0.58, 0.39, 0.2),
    "wood": (0.29, 0.105, 0.055),
    "tile": (0.26, 0.28, 0.31),
    "soil": (0.48, 0.21, 0.10),
}
EXTRA = {
    "furrow": (0.41, 0.20, 0.11),
    "sea": (0.21, 0.33, 0.29),
    "mud": (0.31, 0.23, 0.14),
    "rut": (0.33, 0.22, 0.12),
    "transition": (0.42, 0.39, 0.28),
}
WHITE = {
    "furrow": 0.36,
    "lime": 0.70,
    "tile": 0.58,
    "red_brick": 0.63,
    "stone": 0.49,
    "road": 0.54,
    "rut": 0.29,
    "soil": 0.245,
    "mud": 0.34,
    "sea": 0.15,
    "transition": 0.48,
    "granite": 0.34,
}


def plain(name, rgb):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.use_fake_user = True
    m.diffuse_color = (*rgb, 1)
    p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*rgb, 1)
    p.inputs["Roughness"].default_value = 0.85
    return m


def procedural(name, key, rgb, damp):
    mat = plain(name, rgb)
    tree = mat.node_tree
    bsdf = tree.nodes.get("Principled BSDF")

    def node(kind, label):
        n = tree.nodes.new("ShaderNode" + kind)
        n.name = n.label = label
        n.location = (
            -2200 + 260 * ((len(tree.nodes) - 3) // 6),
            920 - 335 * ((len(tree.nodes) - 3) % 6),
        )
        return n

    def plug(socket, v):
        if isinstance(v, bpy.types.NodeSocket):
            tree.links.new(v, socket)
        else:
            socket.default_value = v

    def math(op, a, b, label, clamp=False):
        n = node("Math", label)
        n.operation = op
        n.use_clamp = clamp
        plug(n.inputs[0], a)
        plug(n.inputs[1], b)
        return n.outputs[0]

    def mix(a, b, f, label):
        n = node("MixRGB", label)
        plug(n.inputs[0], f)
        plug(n.inputs[1], a)
        plug(n.inputs[2], b)
        return n.outputs[0]

    def noise(v, scale, label):
        n = node("TexNoise", label)
        plug(n.inputs["Vector"], v)
        n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = 3
        return n.outputs["Fac"]

    def z(v, label):
        n = node("SeparateXYZ", label)
        plug(n.inputs[0], v)
        return n.outputs[2]

    geo = node("NewGeometry", "Surface")
    xyz = geo.outputs["Position"]
    fine = noise(xyz, 14 if key != "sea" else 2.8, "Aggregate")
    patches = noise(xyz, 1.45, "Weathering")
    stretch = node("VectorMath", "Vertical runoff")
    stretch.operation = "MULTIPLY"
    plug(stretch.inputs[0], xyz)
    plug(stretch.inputs[1], (6, 6, 0.38))
    vertical = math(
        "SUBTRACT",
        1,
        math("ABSOLUTE", z(geo.outputs["Normal"], "Normal Z"), 0, "Slope"),
        "Vertical",
    )
    rain = math(
        "MULTIPLY",
        noise(stretch.outputs[0], 1.3, "Rain streaks"),
        vertical,
        "Streak mask",
    )
    origin = node("Attribute", "Local datum")
    origin.attribute_type = "OBJECT"
    origin.attribute_name = "ground_z"
    height = math("SUBTRACT", z(xyz, "World Z"), origin.outputs["Fac"], "Above base")
    wet = math("SUBTRACT", 1, math("DIVIDE", height, damp[1], "Damp height"), "Damp", True)
    ao = node("AmbientOcclusion", "Corner AO")
    ao.samples = 4
    ao.inputs["Distance"].default_value = 0.45
    dirt = math("MULTIPLY", ao.outputs["AO"], geo.outputs["Pointiness"], "Recesses")
    moss = math(
        "MULTIPLY",
        patches,
        1 if key == "tile" else wet,
        "Roof lichen" if key == "tile" else "Base moss",
    )
    strength = math("MULTIPLY", fine, 0.19, "Grain strength")
    for mask, factor in [
        (rain, 0.13),
        (moss, 0.24 if key == "tile" else 0.18),
        (wet, 0.08),
        (math("SUBTRACT", 1, dirt, "Cavity"), 0.14),
    ]:
        strength = math("ADD", strength, math("MULTIPLY", mask, factor, "Weight"), "Age", True)
    base = (*rgb, 1)
    if key == "sea":
        base = mix(
            base,
            (0.44, 0.39, 0.24, 1) if name.startswith("trial") else (0.42, 0.42, 0.42, 1),
            patches,
            "Shallows",
        )
    if key == "transition":
        base = mix(
            base,
            (0.58, 0.39, 0.20, 1) if name.startswith("trial") else (0.55, 0.55, 0.55, 1),
            patches,
            "Stone to gravel",
        )
    if key in ("red_brick", "blue_brick", "tile", "stone", "transition"):
        brick = node("TexBrick", "Bond")
        plug(brick.inputs["Vector"], xyz)
        brick.inputs["Scale"].default_value = 1.3 if key in ("stone", "transition") else 2.5
        brick.inputs["Mortar Size"].default_value = 0.006
        strength = math(
            "ADD",
            strength,
            math("MULTIPLY", brick.outputs["Fac"], 0.20, "Mortar"),
            "Joints",
            True,
        )
    tone = mix(base, (*(c * 0.48 for c in rgb), 1), strength, "Patina")
    plug(bsdf.inputs["Base Color"], tone)
    bump = node("Bump", "Micro relief")
    bump.inputs["Distance"].default_value = 0.018 if key != "sea" else 0.065
    bump.inputs["Strength"].default_value = 0.3
    plug(bump.inputs["Height"], fine)
    plug(bsdf.inputs["Normal"], bump.outputs["Normal"])
    if key == "sea":
        bsdf.inputs["Roughness"].default_value = 0.33
    if key == "stone":
        plug(
            bsdf.inputs["Roughness"],
            math("SUBTRACT", 0.9, math("MULTIPLY", wet, 0.44, "Wet polish"), "Roughness"),
        )
    return mat


def library(common):
    for key, rgb in {**TRIAL, **EXTRA}.items():
        gray = common["materials"].get(key, {}).get("gray", sum(rgb) / 3)
        for mode, color in [("gray", (gray,) * 3), ("trial", rgb)]:
            procedural(mode + "." + key, key, color, common["aging"]["damp_m"])
        plain("white." + key, (WHITE.get(key, 0.65),) * 3)
    for key, trial, gray in [
        ("shadow", (0.045, 0.033, 0.025), 0.042),
        ("glassBlue", (0.04, 0.17, 0.29), 0.145),
        ("glassAmber", (0.41, 0.18, 0.04), 0.145),
    ]:
        plain("gray." + key, (gray,) * 3)
        plain("trial." + key, trial)
        plain("white." + key, (0.36,) * 3)
