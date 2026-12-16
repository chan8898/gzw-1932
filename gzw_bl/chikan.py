"""Chikan-specific block layout and shot-local action."""

import bpy

from gzw.motion import Path

from . import chikan_d, craft, crowd, people, vegetation
from .buildings import chamber_clocktower, pier_steps, qilou, temple_wall
from .props import handcart, rickshaw
from .units import Parts
from .vegetation import banyan, lsystem


def blocks(site):
    for x in range(27, 220, 40):
        for y in range(-210, 240, 60):
            a, b = max(21, x - 14), x + 14
            l, r = y - 23, y + 23
            name = f"L_sm.{x}.{y}"
            upper, piers = Parts(), Parts()
            if abs(y) == 30 and x <= 147:
                edge = 7 if y > 0 else -7
                sign = 1 if y > 0 else -1
                timber, dark = Parts(), Parts()
                qilou.return_wall(
                    upper, timber, dark, edge, a, b, round((b - a) / 4), 4.2, 7.8, sign
                )
                site.put("L_sm", name + ".return", timber, "wood", approx=True)
                site.put("L_sm", name + ".dark", dark, "shadow", approx=True)
                upper.box(
                    a, b, l + (0.52 if sign > 0 else 0), r - (0.52 if sign < 0 else 0), 4.2, 7.8
                )
                upper.box(a, b, l, r, 7.8, 9)
                upper.box(a - 0.04, b + 0.04, l - 0.14, r + 0.14, 4, 4.2)
                upper.box(a - 0.04, b + 0.04, l - 0.15, r + 0.15, 8.76, 8.94)
            else:
                upper.box(a, b, l, r, 4.2, 9)
            upper.box(a + 2.8, b - 2.8, l + 2.8, r - 2.8, 0, 4.2)
            for u in (a, b - 0.39):
                for i in range(12):
                    v = l + i * 4.13
                    piers.box(u, u + 0.39, v, v + 0.4, 0, 4.2)
            for v in (l, r - 0.4):
                for i in range(1, round((b - a) / 4)):
                    u = a + i * 4
                    piers.box(u, u + 0.39, v, v + 0.4, 0, 4.2)
            site.put("L_sm", name, upper, "lime", approx=True)
            site.put("L_sm", name + ".posts", piers, "granite", approx=True)
            if x < 110 and abs(y) < 100:
                facade = Parts()
                for u in (a - 0.015, b - 0.25):
                    for j in range(11):
                        v = l + 1 + j * 4
                        facade.box(u, u + 0.265, v, v + 1.95, 5.12, 7.06)
                site.put("L_sm", name + ".frames", facade, "wood", approx=True)


def street(site):
    lsystem.bake()
    for i, (x, y, wall, h) in enumerate(
        [(-23.15, -2.56, 1.08, 11.3), (-15, -48.58, 1.08, 10.7), (-6.55, -2.85, 1.37, 12.1)]
    ):
        name = f"T_ck.{i}"
        m = craft.Model(site, "T_ck", name)
        banyan.build(m, site.rng(name), h, 10, wall=wall / 0.53)
        high = max(v[2] for shape in m.parts.values() for v in shape.verts)
        for obj in vegetation.instance(site, vegetation.stock(site, m), name):
            obj.scale = (0.52, 0.53, h / high)
            obj.location = (x, y, 0)
            obj["ground_z"] = 0
    last = None
    for y in range(-232, 250, site.params("pole_ck")["spacing"]):
        m = craft.Model(site, "pole_ck", f"pole_ck.{y}")
        x = -3.52
        m("teak").tube((x, y, 0), (x, y, 7.5), 0.12, 0.078)
        m("teak").tube((x - 0.31, y, 7.2), (x + 0.31, y, 7.2), 0.062)
        if last is not None:
            for dx in (-0.15, 0.15):
                for j in range(12):

                    def pt(t, dx=dx, x=x, last=last):
                        return x + dx, last + 40 * t, 7.2 - 2.7 * t * (1 - t)

                    m("iron").tube(pt(j / 12), pt((j + 1) / 12), 0.012, n=5)
        m.emit()
        last = y


def actors(site, project):
    for shot in project.film["shots"]:
        name = shot["id"]
        if name not in ("S05", "S07"):
            continue
        duration = shot["duration_s"]
        for i, (role, mode, path) in enumerate(crowd.plan(site, shot)):
            speed = abs(path.vy)
            if mode == "pull":
                car = rickshaw.build(site, "ck_rickshaw", "CK.Rick", speed, duration, name)
                crowd.travel(
                    site, car, Path(path.x, path.y - 1.94, 0, speed), duration, offset=0.015
                )
            actor = people.build(
                site, "people_ck", name + ".actor" + str(i), role, mode, name, speed, i
            )
            crowd.travel(site, actor, path, duration, offset=0.021 if name == "S05" else 0.015)
        if name == "S07":
            car = handcart.build(site, "ck_handcart", "CK.Cart", 0, duration, name)
            car.location = (3.03, 9.7, 0.015)


def build(site, project):
    craft.library()
    # Apply the per-bay luminance deviation only to this region's lime.
    for prefix in ("trial", "gray"):
        tree = bpy.data.materials[prefix + ".lime"].node_tree
        attr = tree.nodes.new("ShaderNodeAttribute")
        attr.attribute_type = "OBJECT"
        attr.attribute_name = "shade"
        gain = tree.nodes.new("ShaderNodeMath")
        gain.operation = "ADD"
        gain.inputs[0].default_value = 1
        tree.links.new(attr.outputs["Fac"], gain.inputs[1])
        scale = tree.nodes.new("ShaderNodeVectorMath")
        scale.operation = "SCALE"
        tree.links.new(gain.outputs[0], scale.inputs["Scale"])
        tree.links.new(tree.nodes["Patina"].outputs[0], scale.inputs[0])
        tree.links.new(scale.outputs[0], tree.nodes["Principled BSDF"].inputs["Base Color"])
    for key, module in [
        ("B08", chamber_clocktower),
        ("B_sqa", temple_wall),
        ("P04", pier_steps),
        ("P05", pier_steps),
        ("P_others", pier_steps),
        ("Q_w", qilou),
        ("Q_e", qilou),
    ]:
        module.build({"site": site, "key": key}, site.rng(key))
    blocks(site)
    street(site)
    actors(site, project)
    chikan_d.install(site, project.layout)
    site.scene.frame_start = 0
    site.scene.frame_end = max(q["duration_s"] for q in project.film["shots"] if q["region"]=="chikan") * project.film["fps"] - 1
    print(
        "U T4 anonymous mouths, roof and garden, scroll forms, acting and sightlines. D speculative placement, six entrances and four branches."
    )
