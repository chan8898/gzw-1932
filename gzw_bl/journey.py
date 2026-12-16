"""Shot-local U staging of maritime and rural transport. No street anchors change."""

from math import radians, sin, tau

import bpy

from gzw.motion import Path

from . import craft, crowd, vegetation
from .props import bus_1930s, junk, oxcart, sampan, steamer
from .vegetation import banyan, lsystem


def moor(site, objects, shot, x, y, bearing):
    for o in objects:
        o["shot"] = shot
        o.location = (x, y, site.scene.objects["sea"]["tide"])
        o.rotation_euler.z = -radians(bearing)


def harbour(site):
    key = "steamer_1"
    x, y = site.xy(key)
    moor(
        site,
        steamer.build(site, key, key),
        "S01a",
        x,
        y,
        site.records[key]["transform"]["heading_deg"],
    )
    # Moving vessels: the original U catalogue marks are behind the westbound camera.
    for i, (a, b, heading) in enumerate([(112, -105, 18), (103, -124, -29)], 1):
        name = f"junk_{i}"
        group = junk.build(site, name, name, 3 - i)
        moor(site, group, "S01b", a, b, heading)
        for o in group:
            o["sails"] = 3 - i
    for label, shot, points in [
        (
            "vendors",
            "S01a",
            [(x + 9, y - 28), (x + 14, y - 14), (x + 19, y - 1), (x - 1, y - 39)],
        ),
        ("skiffs", "S01b", [(121, -116), (124, -105), (97, -97), (95, -132)]),
    ]:
        for i, (a, b) in enumerate(points):
            boat = sampan.build(site, label, f"{label}.{i}", shot)
            boat["length_m"] = 6
            boat.rotation_euler.z = radians(64 + i * 11)
            for f in [0, 240]:
                boat.location = (
                    a - f / 120,
                    b + (0.6 - i * 0.2) * f / 240,
                    site.scene.objects["sea"]["tide"],
                )
                boat.keyframe_insert("location", frame=f)
            # All parts including boatman, pivot and blade share this heave.
            for f in range(0, 241, 4):
                boat.delta_location.z = 0.026 * sin(tau * f / 54 + i)
                boat.delta_rotation_euler.y = 0.019 * sin(tau * f / 69 + 1.3 * i)
                boat.keyframe_insert("delta_location", index=2, frame=f)
                boat.keyframe_insert("delta_rotation_euler", index=1, frame=f)
            craft.linear(boat)


def plant(site, key, points):
    h = site.params(key)["height"]
    model = craft.Model(site, key, key)
    rng = site.rng(key)
    if key == "rural_banyan":
        banyan.build(model, rng, h, 10)
    else:
        tips = []
        for i in range(12):
            end = lsystem.radial(i * tau / 12, 0.34, rng.uniform(0.42, 0.91))
            model("bark").tube((0, 0, 0), end, 0.025, 0.009)
            tips.append((end, i * tau / 12))
        lsystem.shoots(model, rng, tips, 2, 0.21, 0.16)
    k = h / max(v[2] for part in model.parts.values() for v in part.verts)
    stock = vegetation.stock(site, model)
    for i, (x, y) in enumerate(points):
        rotation = rng.random() * tau
        for o in vegetation.instance(site, stock, f"{key}.{i}"):
            o.scale = (k, k, k)
            o.rotation_euler.z = rotation
            o.location = (x, y, 0)


def dust(site, bus):
    # Soft transparent particle cards in the bus wake, with seeded lift and expansion.
    rng = site.rng("bus/wake")
    for mode in ("trial", "gray", "white"):
        mat = bpy.data.materials[mode + ".soil"].copy()
        mat.name = mode + ".wake"
        tree = mat.node_tree
        tex = tree.nodes.new("ShaderNodeTexCoord")
        dist = tree.nodes.new("ShaderNodeVectorMath")
        dist.operation = "DISTANCE"
        dist.inputs[1].default_value = (0.5, 0.5, 0)
        tree.links.new(tex.outputs["UV"], dist.inputs[0])
        fade = tree.nodes.new("ShaderNodeMapRange")
        fade.inputs["From Max"].default_value = 0.49
        fade.inputs["To Min"].default_value = 0.075
        fade.inputs["To Max"].default_value = 0
        tree.links.new(dist.outputs["Value"], fade.inputs[0])
        tree.links.new(fade.outputs[0], tree.nodes["Principled BSDF"].inputs["Alpha"])
        mat.use_fake_user = True
    for j in range(28):
        part = craft.Shape()
        part.quad((0, -1, -1), (0, 1, -1), (0, 1, 1), (0, -1, 1))
        card = site.put("bus", f"Wake.{j}", part, "wake", approx=True)
        card.data.uv_layers.new().data.foreach_set("uv", [0, 0, 1, 0, 1, 1, 0, 1])
        card.parent = bus
        card["shot"] = "S04a"
        tail = rng.uniform(0, 6)
        side = rng.choice([-1, 1])
        card.location = (
            side * rng.uniform(0.5, 1.1),
            -2.93 - tail,
            0.19 + tail * 0.081,
        )
        card.scale = (1, 0.5 + tail * 0.18, 0.22 + tail * 0.10)


def rural(site):
    craft.library()
    lsystem.bake()
    plant(
        site,
        "rural_banyan",
        [
            site.xy("rural_banyan"),
            (11, 31),
            (-12, 54),
            (-34, 14),
            (36, 81),
            (22, -58),
            (-15, -41),
            (-29, 94),
        ],
    )
    rng = site.rng("shrub/banks")
    plant(
        site,
        "rural_shrub",
        [
            (side * rng.uniform(5, 11), y + rng.random())
            for side in (-1, 1)
            for y in range(-46, 74, 4)
            if abs(y) > 4
        ],
    )
    bus = bus_1930s.build(site, "bus", "Bus", 5, 8, "S04a")
    crowd.travel(site, bus, Path(-1.35, -20, 0, 5), 8)
    dust(site, bus)
    cart = oxcart.build(site, "ox", "Ox", 0.9, 8, "S04b")
    crowd.travel(site, cart, Path(0, 0, 0, 0.9), 8)
    site.scene.frame_start = 0
    site.scene.frame_end = 191
