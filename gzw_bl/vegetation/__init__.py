"""Seeded rows of linked meshes. Interruptions at gates, crossings and street corners."""

from math import tau

import bpy

from ..craft import Model, linked
from ..terrain import elevation
from . import banyan, lsystem, palm, terminalia


def stock(site, model):
    """Keep reusable unplaced tree prototypes in the blend, outside the render scene."""
    library = bpy.data.collections.get("Nursery")
    if library is None:
        library = bpy.data.collections.new("Nursery")
        library.use_fake_user = True
    model.name = "Stock." + model.name
    group = model.emit(tree=model.key)
    lsystem.uv(group)
    for obj in group:
        library.objects.link(obj)
        site.scene.collection.objects.unlink(obj)
    return group


def instance(site, group, name):
    copies = [linked(site, o, name + "." + o["surface"]) for o in group]
    for obj in copies:
        obj["tree"] = name
    return copies


def build(site):
    lsystem.bake()
    cache = {}

    def plant(key, x, y, index, species, variant, height):
        name = f"{key}.{index}"
        rng = site.rng(name)
        token = (key, variant)
        if token not in cache:
            m = Model(site, key, name)
            if species == banyan:
                species.build(m, rng, height, site.params(key)["crown"])
            else:
                species.build(m, rng, height)
            points = [v for shape in m.parts.values() for v in shape.verts]
            factor = height / max(v[2] for v in points)
            spread = 1.0
            if species == banyan:
                spread = site.params(key)["crown"] / (
                    2 * max((v[0] ** 2 + v[1] ** 2) ** 0.5 for v in points)
                )
            for shape in m.parts.values():
                shape.verts = [(x * spread, y * spread, z * factor) for x, y, z in shape.verts]
            cache[token] = stock(site, m), height
        prototype, reference = cache[token]
        group = instance(site, prototype, name)
        angle = rng.random() * tau
        scale = height / reference
        for obj in group:
            obj["tree"] = name
            obj["design_h"] = height
            obj.location = (x, y, elevation(site, x))
            obj["ground_z"] = obj.location.z
            obj.rotation_euler.z = angle
            obj.scale = (1, 1, scale)

    p = site.params("T_xy")
    idx = 0
    for road in p["roads"]:
        vertical = road == "R01"
        for side in (-1, 1):
            rng = site.rng(f"T_xy/{road}/{side}")
            a, b = site.params(road)["centerline"]
            start = a[int(vertical)]
            end = b[int(vertical)] if vertical else -6
            pos = start
            while pos < end:
                pos += p["spacing"] + rng.uniform(-p["jitter"], p["jitter"])
                if pos > end or rng.random() < p["gap"]:
                    continue
                if vertical:
                    if abs(pos) < 6 or (side < 0 and -15 < pos < 15):
                        continue
                    x, y = side * 9.8, pos
                else:
                    if any(abs(pos - u) < 6 for u in (-250, -545)) or pos < -550:
                        continue
                    if side > 0 and (-36 < pos or -272 < pos < -248):
                        continue
                    if side < 0 and pos > -33:
                        continue
                    x, y = pos, side * (6.42 if pos < -55 else 6.22)
                plant("T_xy", x, y, idx, terminalia, idx % 5, rng.uniform(*p["height_range"]))
                idx += 1
    plant("T_B01", *site.xy("T_B01"), 0, banyan, 0, site.params("T_B01")["height"])
    for key, dx in [("palm_B01", -10), ("palm_B02", 6)]:
        x, y = site.xy(key)
        plant(key, x + dx, y, 0, palm, 0, site.rng(key).uniform(*site.params(key)["height_range"]))
    print(
        "U T3 terminalia", idx, "palm offsets -10/+6 m; geometric species and branching estimates"
    )
