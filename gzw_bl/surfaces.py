"""T7A. Physical scales in metres. Albedo, wear, joint widths and gloss are U."""

import bpy

# Linear diffuse estimates under Nishita. Never assign a historical colour by inference.
FINISH = {
    "lime": ((0.63, 0.574, 0.463), 0.81, 42, 0.0018),
    "granite": ((0.38, 0.35, 0.31), 0.71, 116, 0.003),
    "blue_brick": ((0.168, 0.177, 0.173), 0.82, 48, 0.0026),
    "red_brick": ((0.285, 0.103, 0.051), 0.84, 56, 0.0028),
    "stone": ((0.227, 0.235, 0.222), 0.57, 52, 0.0034),
    "transition": ((0.284, 0.255, 0.209), 0.69, 45, 0.0038),
    "tile": ((0.154, 0.147, 0.137), 0.73, 44, 0.003),
    "road": ((0.405, 0.279, 0.157), 0.88, 64, 0.009),
    "soil": ((0.32, 0.168, 0.096), 0.91, 63, 0.007),
    "wood": ((0.176, 0.076, 0.037), 0.59, 1.6, 0.002),
    "teak": ((0.223, 0.115, 0.05), 0.63, 1.4, 0.003),
    "bark": ((0.133, 0.101, 0.069), 0.91, 1.1, 0.012),
    "iron": ((0.064, 0.066, 0.06), 0.61, 16, 0.0014),
    "cane": ((0.416, 0.281, 0.129), 0.76, 120, 0.0012),
    "sail": ((0.53, 0.416, 0.27), 0.80, 164, 0.0018),
    "linen": ((0.53, 0.461, 0.351), 0.84, 200, 0.001),
    "indigo": ((0.044, 0.068, 0.089), 0.87, 200, 0.001),
    "khaki": ((0.338, 0.268, 0.151), 0.79, 172, 0.001),
    "skin": ((0.324, 0.152, 0.083), 0.57, 89, 0.0005),
    "sea": ((0.034, 0.079, 0.067), 0.105, 3.8, 0.029),
}


def finish(mat, key):
    rgb, rough, freq, depth = FINISH[key]
    nt = mat.node_tree
    bs = nt.nodes["Principled BSDF"]

    def put(socket, value):
        if isinstance(value, bpy.types.NodeSocket):
            nt.links.new(value, socket)
        else:
            socket.default_value = value

    def node(kind, label):
        n = nt.nodes.new("ShaderNode" + kind)
        n.name = n.label = label
        n.location = (
            -4300 + 210 * (len(nt.nodes) // 6),
            -1400 - 260 * (len(nt.nodes) % 6),
        )
        return n

    def op(method, a, b, clamp=False):
        n = node("Math", method)
        n.operation = method
        n.use_clamp = clamp
        put(n.inputs[0], a)
        put(n.inputs[1], b)
        return n.outputs[0]

    def mul(a, b):
        return op("MULTIPLY", a, b)

    def add(a, b):
        return op("ADD", a, b)

    def vec(method, a, b):
        n = node("VectorMath", method)
        n.operation = method
        put(n.inputs[0], a)
        put(n.inputs[1], b)
        return n.outputs[0]

    def noise(p, s, name):
        n = node("TexNoise", name)
        put(n.inputs[0], p)
        n.inputs["Scale"].default_value = s
        n.inputs["Detail"].default_value = 2.6
        n.inputs["Roughness"].default_value = 0.61
        return n.outputs["Fac"]

    def blend(a, b, f):
        n = node("MixRGB", "Mineral and fibre")
        for socket, value in zip(n.inputs, (f, a, b)):
            put(socket, value)
        return n.outputs[0]

    def relief(h, d, strength, normal=None):
        n = node("Bump", "Physical relief")
        n.inputs["Strength"].default_value = strength
        n.inputs["Distance"].default_value = d
        put(n.inputs["Height"], h)
        if normal is not None:
            put(n.inputs["Normal"], normal)
        return n.outputs[0]

    mat["t7a_finish"] = key
    mat["relief_m"] = depth
    mat["grade_micro"] = "U"
    geo = nt.nodes.get("Surface") or node("NewGeometry", "Surface")
    p = geo.outputs["Position"]
    local = node("TexCoord", "Rest coordinates").outputs["Object"]
    if key in {
        "wood",
        "teak",
        "bark",
        "sail",
        "iron",
        "cane",
        "linen",
        "indigo",
        "khaki",
        "skin",
    }:
        p = local
    if key == "sea":
        # Two moving wind bands. The tide datum itself stays level for H04 and H15.
        drift = node("VectorMath", "Wind drift")
        drift.operation = "ADD"
        put(drift.inputs[0], p)
        for i, v in enumerate((0.19, -0.105)):
            driver = drift.inputs[1].driver_add("default_value", i).driver
            driver.expression = f"frame*{v}/24"
        ripple = noise(
            vec("MULTIPLY", drift.outputs[0], (0.72, 1.75, 1)), freq, "Capillary waves"
        )
        wave = noise(
            vec("MULTIPLY", drift.outputs[0], (1.4, 0.56, 1)), 0.95, "Cross swell"
        )
        normal = relief(ripple, 0.022, 0.46, relief(wave, 0.087, 0.68))
        # Shallow, suspended sediment. Only a small amount of transmission.
        bs.inputs["IOR"].default_value = 1.333
        bs.inputs["Transmission Weight"].default_value = 0.044
        put(
            bs.inputs["Base Color"],
            blend(
                (*rgb, 1), (0.118, 0.128, 0.069, 1), noise(p, 0.033, "Suspended silt")
            ),
        )
        put(bs.inputs["Roughness"], add(0.055, mul(0.115, wave)))
        put(bs.inputs["Normal"], normal)
        return

    broad = noise(p, 0.81, "Weather field")
    random = node("ObjectInfo", "Piece tone").outputs["Random"]
    if key in {"bark", "wood", "teak"}:
        p = vec("MULTIPLY", p, (25, 25, 2.6) if key == "bark" else (56, 51, 3.6))
        p = vec("ADD", p, vec("MULTIPLY", broad, (4, 4, 1)))
    grain = noise(p, freq, "Pore structure")
    tone = add(mul(grain, 1.26), mul(broad, 0.86))
    varied = key in {"wood", "indigo", "teak", "khaki", "linen", "bark"}
    tone = add(tone, mul(0.45 if varied else 0.19, random))
    tone = op("SUBTRACT", tone, 0.77 if varied else 0.63, True)
    amount = 0.57 if varied or key in ("road", "soil", "granite", "stone") else 0.32
    base = blend(
        (*(v * (1 - amount) for v in rgb), 1),
        (*(v * (1 + amount) for v in rgb), 1),
        tone,
    )
    normal = relief(grain, depth, 0.49)
    gloss = add(rough - 0.12, mul(grain, 0.24))
    if key in {"blue_brick", "red_brick", "transition", "tile"}:
        wall = key.endswith("brick")
        split = node("SeparateXYZ", "Projection")
        put(split.inputs[0], p)
        x, y, z = split.outputs
        axis = node("SeparateXYZ", "Face normal")
        put(axis.inputs[0], geo.outputs["True Normal"])
        side = op("GREATER_THAN", op("ABSOLUTE", axis.outputs[0], 0), 0.6)
        uv = node("CombineXYZ", "Masonry axes")
        put(
            uv.inputs[0],
            add(mul(side, y), mul(op("SUBTRACT", 1, side), x)) if wall else x,
        )
        put(uv.inputs[1], z if wall else y)
        put(uv.inputs[2], random)
        bond = node("TexBrick", "Laid courses")
        bond.offset = 0.5
        bond.offset_frequency = 2
        put(
            bond.inputs["Vector"],
            vec("ADD", uv.outputs[0], vec("MULTIPLY", grain, (0.004, 0.003, 0))),
        )
        for attr, value in {
            "Scale": 1.0,
            "Mortar Size": 0.0045,
            "Mortar Smooth": 0.66,
            "Brick Width": 0.245 if wall else (0.184 if key == "tile" else 1.08),
            "Row Height": 0.074 if wall else (0.31 if key == "tile" else 0.425),
            "Color1": (0.57, 0.53, 0.49, 1),
            "Color2": (1.23, 1.2, 1.13, 1),
        }.items():
            put(bond.inputs[attr], value)
        base = vec("MULTIPLY", base, bond.outputs["Color"])
        grout = (0.25, 0.219, 0.176, 1) if wall else (0.065, 0.061, 0.049, 1)
        base = blend(base, grout, bond.outputs["Fac"])
        normal = relief(op("SUBTRACT", 1, bond.outputs["Fac"]), 0.006, 0.58, normal)
    if key in {"road", "soil", "stone", "transition", "granite"}:
        coarse = noise(p, 7, "Stone chips")
        normal = relief(coarse, 0.014 if key == "road" else 0.004, 0.46, normal)
        base = vec("MULTIPLY", base, add(0.49, mul(coarse, 0.97)))
    if key in {"road", "soil"}:
        chips = node("TexVoronoi", "Broken aggregate")
        chips.voronoi_dimensions = "2D"
        put(chips.inputs[0], p)
        chips.inputs["Scale"].default_value = 18
        dots = op("SUBTRACT", 1, mul(chips.outputs["Distance"], 4.9), True)
        base = blend(base, (0.15, 0.109, 0.072, 1), dots)
        normal = relief(dots, 0.006, 0.52, normal)
    if key == "iron":
        bs.inputs["Metallic"].default_value = 0.52
    if key in {"linen", "indigo", "khaki", "sail"}:
        bs.inputs["Sheen Weight"].default_value = 0.22
    if nt.nodes.get("Corner AO"):
        # One short range corner ray; retain broad rain streaks and base dampening.
        nt.nodes["Corner AO"].samples = 1
        old = nt.nodes["Patina"].outputs[0]
        age = nt.nodes["Patina"].inputs[0].links[0].from_socket
        base = vec("MULTIPLY", base, op("SUBTRACT", 1.17, mul(age, 0.62)))
        base = blend(base, old, 0.08)
    incoming = bs.inputs["Base Color"].links
    if key == "lime" and incoming and incoming[0].from_node.type == "VECT_MATH":
        scale = incoming[0].from_node
        put(scale.inputs[0], base)
        base = scale.outputs[0]
    put(bs.inputs["Base Color"], base)
    put(bs.inputs["Roughness"], gloss)
    put(bs.inputs["Normal"], normal)


def apply():
    for key in FINISH:
        mat = bpy.data.materials.get("trial." + key)
        if mat:
            finish(mat, key)
    for tag in ("leaf", "sunleaf", "oldleaf", "frond"):
        mat = bpy.data.materials.get("trial." + tag)
        if not mat:
            continue
        nt = mat.node_tree
        shader = nt.nodes["Principled BSDF"]
        shader.inputs["Roughness"].default_value = 0.62
        shader.inputs["Subsurface Weight"].default_value = 0
        shader.inputs["Transmission Weight"].default_value = 0.055
        shader.inputs["IOR"].default_value = 1.42
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.22
        bump.inputs["Distance"].default_value = 0.00075
        tex = next(n for n in nt.nodes if n.type == "TEX_IMAGE")
        nt.links.new(tex.outputs["Color"], bump.inputs["Height"])
        nt.links.new(bump.outputs[0], shader.inputs["Normal"])
