import bpy

from .materials import plain

COLORS = {
    "A": (0.06, 0.58, 0.24),
    "B": (0.97, 0.68, 0.038),
    "C": (0.95, 0.27, 0.024),
    "U": (0.85, 0.049, 0.045),
}


def library():
    for grade, color in COLORS.items():
        mat = plain("form." + grade, color)
        if grade == "U":
            tree = mat.node_tree
            lines = tree.nodes.new("ShaderNodeWireframe")
            lines.use_pixel_size = True
            lines.inputs["Size"].default_value = 1.2
            mix = tree.nodes.new("ShaderNodeMixRGB")
            mix.inputs[1].default_value = (*color, 1)
            mix.inputs[2].default_value = (0.15, 0.008, 0.005, 1)
            tree.links.new(lines.outputs[0], mix.inputs[0])
            tree.links.new(mix.outputs[0], tree.nodes["Principled BSDF"].inputs["Base Color"])


def apply(scene, mode):
    if mode not in ("gray", "trial", "white", "evidence"):
        raise ValueError(mode)
    for obj in scene.objects:
        if obj.type == "MESH":
            key = "form." + obj["form"] if mode == "evidence" else mode + "." + obj["surface"]
            if mode == "evidence" and "tree" in obj and obj["surface"] != "bark":
                key += "." + obj["surface"]
            if obj.data.materials[0].name != key:
                obj.data.materials[0] = bpy.data.materials[key]
