"""E15, R06. Work in bay coordinates (across facade, inward, up)."""

from math import cos, pi, sin

import bpy

from gzw.chikan import bays

from ..craft import Model, Shape
from ..props import signboard_blank
from .architecture import prism


def scroll(mesh, index):
    """Mirror paired Archimedean volutes, with six different branching profiles."""
    if index not in range(6):
        raise ValueError("scroll pattern")
    for sign in (-1, 1):
        for branch in range(1 + index % 3):
            last = None
            for i in range(29):
                f = i / 28
                angle = f * pi * (2.3 + 0.55 * (index // 3)) + 0.5 * branch
                r = (1 - f * 0.89) * (0.48 - 0.045 * branch)
                x = sign * (0.51 + branch * 0.43 - r * cos(angle))
                h = 0.49 + (0.84 if index < 3 else -0.84) * r * sin(angle)
                p = (x, -0.041, h)
                if last is not None:
                    mesh.tube(last, p, 0.052 - 0.029 * f, n=6)
                last = p
    prism(mesh, [(0, 0.12), (0.17, 0.46), (0, 0.8), (-0.17, 0.46)], -0.087, 0.012)


def spans(side):
    if side > 0:
        gaps = [(y - 4, y + 4) for y in range(-240, 241, 60)]
        gaps = [(-3.5, 3.5) if a == -4 else (a, b) for a, b in gaps]
    else:
        from gzw.chikan import MOUTHS

        gaps = [(y - 1.75, y + 1.75) for y in MOUTHS if y not in (-46, 0)]
        gaps += [(-49.75, -44), (-14, 19.2)]
    start = -248 if side > 0 else -250
    for a, b in sorted(gaps):
        yield start, a
        start = b
    yield start, 248 if side > 0 else 250


def repeated(site, key, name, shape, material, origin, angle, cache, token):
    if (key, token) not in cache:
        obj = site.put(key, name, shape, material)
        cache[key, token] = obj.data
    else:
        obj = bpy.data.objects.new(name, cache[key, token])
        site.scene.collection.objects.link(obj)
        obj["source_id"] = key
        obj["surface"] = material
        obj["form"] = site.records[key]["evidence"]["form"]
        obj["location_grade"] = site.records[key]["evidence"]["location"]
    obj.location = origin
    obj.rotation_euler.z = angle
    obj["ground_z"] = 0
    return obj


def return_wall(lime, wood, shadow, edge, start, end, bays, z, top, sign):
    """End-facing wall at an exposed block corner, with actual 0.30 m reveals.
    X follows the street. The sign points into the lot along Y.
    """

    def box(mesh, l, r, v, w, b, t):
        a, c = sorted((edge + v * sign, edge + w * sign))
        mesh.box(l, r, a, c, b, t)

    span = (end - start) / bays
    for i in range(bays):
        a = start + i * span
        c = a + span / 2
        l, r = c - 0.83, c + 0.83
        for low, high in ((a, l), (r, a + span)):
            box(lime, low, high, 0, 0.52, z, top)
        bottom = z + 0.78
        lintel = top - 0.65
        box(lime, l, r, 0, 0.52, z, bottom)
        box(lime, l, r, 0, 0.52, lintel, top)
        box(lime, l - 0.14, r + 0.14, -0.105, 0.02, bottom - 0.12, bottom)
        box(lime, l - 0.14, r + 0.14, -0.065, 0.02, lintel, lintel + 0.10)
        box(shadow, l, r, 0.47, 0.52, bottom, lintel)
        for u in (l, c - 0.04, r - 0.08):
            box(wood, u, u + 0.08, 0.30, 0.46, bottom, lintel)
        for v in (bottom, lintel - 0.1, lintel - 0.48):
            box(wood, l, r, 0.29, 0.47, v, v + 0.1)
        for k in range(1, 8):
            u = l + k * (r - l) / 8
            box(wood, u - 0.016, u + 0.016, 0.37, 0.46, bottom + 0.1, lintel - 0.48)
        box(lime, a, a + 0.16, -0.035, 0, z, top)
    for h in (z + 0.05, top - 0.15):
        box(lime, start, end, -0.09, 0.01, h, h + 0.10)


def unit(site, key, name, side, a, b, rng, cache):
    p = site.params(key)
    g, u = p["floors"]
    d = p["depth"]
    h = g + u
    r = (b - a) / 2
    y = (a + b) / 2
    angle = -side * pi / 2
    m = Model(site, key, name)
    arch = rng.random() < p["arch_fraction"]
    motif = rng.randrange(6)
    gate = rng.choice((0, 0.5, 1))
    shade = rng.uniform(-0.08, 0.08)
    # Distant mass in the same bay, including its covered walk.
    base = Shape()
    base.box(-r, r, d, 16, 0, g)
    base.box(-r, r, 0, 16, g, h + p["parapet"])
    proxy = site.put(key, name + ".far", base, "lime")
    proxy.location = (side * 4, y, 0)
    proxy.rotation_euler.z = angle
    proxy["detail"] = 1
    proxy["lod_center"] = [side * 4, y]
    if abs(y) > 182:
        del proxy["lod_center"]
        return
    lime = m("lime")
    # On Dazhong Road, a side facade closes both exposed ends. Local +X
    # points south on the east row. Build in world coordinates at these returns.
    sign = 1 if abs(a - 3.5) < 1e-6 else -1 if abs(b + 3.5) < 1e-6 else 0
    if sign and side > 0:
        ret = Model(site, key, name + ".return")
        for start, z, top in ((7.66, 0, g - 0.26), (4.62, g, h)):
            return_wall(
                ret("lime"),
                ret("wood"),
                ret("shadow"),
                sign * 3.5,
                start,
                20,
                4,
                z,
                top,
                sign,
            )
        ret("lime").box(
            4.27, 20, *sorted((sign * 3.5, sign * 3.76)), h, h + p["parapet"]
        )
        for obj in ret.emit():
            obj["form"] = "U"
            obj["lod_center"] = [side * 4, y]
            obj["detail"] = 2
    else:
        sign = 0
    lo = -r + (0.52 if sign < 0 else 0)
    hi = r - (0.52 if sign > 0 else 0)
    lime.box(lo, hi, d + 0.66, 16, 0, g - 0.26)
    lime.box(lo, hi, 0.62, 16, g, h)
    lime.box(-r, r, 0, 16, g - 0.26, g)
    lime.box(-r, r, 0, 0.28, h, h + p["parapet"])
    for z, offset in (
        (g - 0.33, 0.14),
        (g - 0.12, 0.22),
        (h - 0.18, 0.17),
        (h + 0.99, 0.16),
    ):
        lime.box(-r, r, -offset, 0, z, z + 0.115)
    for sign in (-1, 1):
        x = sign * (r - 0.122)
        lime.box(x - 0.12, x + 0.12, 0, 0.43, 0.23, g - 0.26)
        m("granite").box(x - 0.122, x + 0.122, -0.04, 0.5, 0, 0.25)
        lime.box(x - 0.122, x + 0.122, -0.06, 0.54, 2.42, 2.6)
        x = sign * (r - 0.22)
        lime.box(x - 0.22, x + 0.22, d, d + 0.66, 0, g - 0.26)
        x = sign * (r - 1.04) / 2 + sign * 1.04
        lime.box(x - (r - 1.04) / 2, x + (r - 1.04) / 2, 0, 0.62, g, h)
    if arch:
        for j in range(48):

            def arc(i, r=r):
                t = pi * (i / 48 - 0.5)
                return (r - 0.242) * sin(t), 2.56 + 1.04 * cos(t)

            (x, z), (xx, zz) = arc(j), arc(j + 1)
            prism(lime, [(x, z), (xx, zz), (xx, g - 0.26), (x, g - 0.26)], 0, 0.43)
            prism(lime, [(x, z), (xx, zz), (xx, zz + 0.14), (x, z + 0.14)], -0.08, 0)
    else:
        lime.box(-r + 0.242, r - 0.242, 0, 0.43, g - 0.56, g - 0.26)
    lime.box(-1.04, 1.04, 0, 0.62, g, g + 0.75)
    lime.box(-1.04, 1.04, 0, 0.62, h - 0.63, h)
    for z in (g + 0.67, h - 0.63):
        lime.box(-1.22, 1.22, -0.13, 0.18, z, z + 0.10)
    wood = m("wood")
    shadow = m("shadow")
    shadow.box(-1.04, 1.04, 0.45, 0.62, g + 0.75, h - 0.63)
    for x in (-1.04, -0.045, 0.95):
        wood.box(x, x + 0.09, 0.29, 0.45, g + 0.75, h - 0.63)
    for z in (g + 0.75, h - 0.73):
        wood.box(-1.04, 1.04, 0.29, 0.45, z, z + 0.09)
    door = r - 0.44
    shadow.box(-door, door, d + 0.62, d + 0.66, 0, g - 0.26)
    for j in range(10):
        x = -door + 2 * door * j / 10
        wood.box(x, x + door * 0.2 - 0.006, d + 0.53, d + 0.62, 0, g - 0.26)
    for z in (0.17, 2.75, 3.35):
        wood.box(-door, door, d + 0.21, d + 0.51, z, z + 0.09)
    for j in range(13):
        z = 0.34 + 0.185 * j
        for s in (-1, 1):
            # The moving panel slides behind the fixed half when fully open.
            x = -door if s < 0 else -gate * door
            v = d + 0.33 + 0.05 * s
            wood.tube((x, v, z), (x + door, v, z), 0.038, n=8)
    for x in (-door, door - 0.075, -0.038, -gate * door):
        wood.box(x, x + 0.075, d + 0.275, d + 0.42, 0.2, 2.75)
    for j in range(13):
        x = -door + j * door / 6.5
        wood.box(x, x + 0.047, d + 0.29, d + 0.41, 2.8, 3.35)
    for o in m.emit(arch=arch, motif=motif, gate=gate, shade=shade):
        o.location = proxy.location
        o.rotation_euler.z = angle
        o["ground_z"] = 0
        o["lod_center"] = [side * 4, y]
        o["detail"] = 2
    relief = Shape()
    if (key, motif) not in cache:
        scroll(relief, motif)
    ornament = repeated(
        site,
        key,
        name + ".scroll",
        relief,
        "lime",
        (side * 4, y, h),
        angle,
        cache,
        motif,
    )
    blade = Shape()
    for x in (-0.95, 0.045):
        blade.box(x, x + 0.9, -0.045, 0.045, -0.025, 0.025)
    blade.verts = [(x, v, z + 0.6 * v) for x, v, z in blade.verts]
    slat = repeated(
        site,
        key,
        name + ".slats",
        blade,
        "wood",
        (side * 4.35, y, g + 0.91),
        angle,
        cache,
        "slats",
    )
    arr = slat.modifiers.new("Slats", "ARRAY")
    arr.count = int((u - 1.62) / 0.082)
    arr.use_relative_offset = False
    arr.use_constant_offset = True
    arr.constant_offset_displace = (0, 0, 0.082)
    for o in (ornament, slat):
        o["lod_center"] = [side * 4, y]
        o["detail"] = 3
    if rng.random() < 0.40:
        suspend = Shape()
        for u in (-0.73, 0.73):
            suspend.tube((u, 0.47, 3.54), (u, 0.47, g - 0.22), 0.016)
        rod = site.put("ck_signboard_blank", name + ".ties", suspend, "iron")
        rod.location = proxy.location
        rod.rotation_euler.z = angle
        rod["lod_center"] = [side * 4, y]
        rod["detail"] = 2
        for obj in signboard_blank.build(site, "ck_signboard_blank", name + ".blank"):
            obj.location = (side * 4.47, y, 3.28)
            obj["lod_center"] = [side * 4, y]
            obj["detail"] = 2


def build(params, rng):
    site, key = params["site"], params["key"]
    side = 1 if key == "Q_e" else -1
    p = site.params(key)
    cache = {}
    for i, (a, b) in enumerate(spans(side)):
        for j, (l, r) in enumerate(bays(a, b, p["bay"], p["bay_range"])):
            name = f"{key}.{i}.{j}"
            unit(site, key, name, side, l, r, site.rng(name), cache)
