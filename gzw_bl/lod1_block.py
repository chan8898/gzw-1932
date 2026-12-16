"""District massing and distant proxies for the detailed Xiying collections."""

from .roads import old_street
from .terrain import elevation
from .units import Parts


def block(
    site,
    key,
    name,
    rect,
    top,
    eaves=None,
    *,
    hip=0,
    across=False,
    approx=False,
    split=None,
):
    x0, x1, y0, y1 = rect
    ground = elevation(site, (x0 + x1) / 2)
    body = Parts()
    z = ground + (eaves or top)
    if split:
        mid = ground + split
        inset = 0.08 if key == "SH" else 0.36
        body.box(x0 + inset, x1 - inset, y0 + inset / 2, y1 - inset / 2, ground - 0.04, mid)
        if key == "B01":
            # Reserve the projected centre of the mass without adding facade detail.
            half = (x1 - x0) * site.params(key)["center_bays"] / site.params(key)["bays_front"] / 2
            centre = (x0 + x1) / 2
            body.box(x0, x1, y0 + 0.58, y1, mid, z)
            body.box(centre - half, centre + half, y0, y0 + 0.58, mid, z)
        else:
            body.box(x0, x1, y0, y1, mid, z)
        body.box(x0 - 0.05, x1 + 0.05, y0 - 0.05, y1 + 0.05, mid - 0.11, mid)
        body.box(x0 - 0.03, x1 + 0.03, y0 - 0.03, y1 + 0.03, ground - 0.06, ground + 0.24)
    else:
        body.box(x0, x1, y0, y1, ground - 0.045, z)
    obj = site.put(key, name, body, "lime", approx=approx)
    if eaves:
        roof = Parts()
        roof.box(x0 - 0.14, x1 + 0.14, y0 - 0.1, y1 + 0.1, z - 0.14, z)
        roof.roof(x0 - 0.14, x1 + 0.14, y0 - 0.1, y1 + 0.1, z, ground + top, hip, across)
        site.put(
            key,
            name + ".roof",
            roof,
            "tile",
            approx=approx or key in ("B01", "B02", "B08"),
        )
    return obj


def landmarks(site, keys):
    for key in keys:
        p = site.params(key)
        x, y = site.xy(key)
        if "bounds" in p:
            rect = p["bounds"]
            if key == "B_sqa":
                rect = (*rect[:3], -1.55)  # leave space for the red retaining wall
        else:
            w, d = p["size"]
            if key == "B03":
                d, w = w, d
            rect = (x - w / 2, x + w / 2, y - d / 2, y + d / 2)
        roof_top = {"B01": 13.5, "B05": 16, "B08": 10.4}.get(key, p.get("height"))
        eaves = p.get("eaves", roof_top - 1.5)
        split = {"B01": 3.2, "B02": 4.6, "B08": 4.8}.get(key)
        block(
            site,
            key,
            key,
            rect,
            roof_top,
            eaves,
            hip=0 if key == "B05" else 0.23,
            across=key == "B03",
            split=split,
        )
        if key in ("B01", "B08"):
            w, d = p["tower"]
            z = elevation(site, x)
            tower = Parts()
            tower.box(
                x - w / 2,
                x + w / 2,
                y - d / 2,
                y + d / 2,
                z + eaves,
                z + p["height"] - 0.8,
            )
            tower.roof(
                x - w / 2,
                x + w / 2,
                y - d / 2,
                y + d / 2,
                z + p["height"] - 0.8,
                z + p["height"],
                0.49,
            )
            site.put(key, key + ".tower", tower, "lime")
        if key == "B05":
            for side in [-1, 1]:
                part = Parts()
                z = elevation(site, x + 16.5)
                a, b = x + 14, x + 19
                c, d = y + side * 5.5 - 2.5, y + side * 5.5 + 2.5
                part.box(a, b, c, d, z - 0.05, z + 18)
                part.roof(a, b, c, d, z + 18, z + p["spire_top"], 0.499)
                site.put(key, f"B05.spire.{side}", part, "lime")


def xiying(site):
    from .buildings import (
        arcade_barrack,
        bank,
        church_gothic,
        courtyard_wall,
        gov_house,
        residence_veranda,
    )

    detail = {
        "B01": gov_house,
        "B02": residence_veranda,
        "B03": arcade_barrack,
        "B05": church_gothic,
        "B06": bank,
    }
    landmarks(site, [*detail, "B06n"])
    for obj in list(site.scene.objects):
        key = obj.get("source_id")
        if key in detail:
            obj.name = "far." + obj.name
            obj["detail"] = 1
            obj["lod_center"] = site.xy(key)
            obj["form"] = "U"
    for key, module in detail.items():
        collection = module.build({"site": site, "key": key}, site.rng(key))
        for obj in collection.objects:
            obj["lod_center"] = site.xy(key)
    for key in ["B01w", "B02w", "B05f"]:
        courtyard_wall.build({"site": site, "key": key}, site.rng(key))
    yard = Parts()
    yard.box(-46, -16, 7.3, 15, 2.95, 3.08)
    site.put("B01c", "B01c", yard, "stone")
    lots = [
        (side, i, -71 - i * 23)
        for side in (-1, 1)
        for i in range(20)
        if not -315 < -71 - i * 23 < -231
    ]
    porches = set(
        site.rng("L_xy").sample(lots, round(len(lots) * site.params("L_xy")["veranda_fraction"]))
    )
    for side, i, x in lots:
        name = f"L_xy.{side}.{i}"
        rng = site.rng(name)
        setback = rng.uniform(8, 13)
        a, b = sorted((side * setback, side * 26))
        z = elevation(site, x)
        height = rng.choice([4.25, 7.65])
        veranda = (side, i, x) in porches
        block(
            site,
            "L_xy",
            name,
            (
                x - 9,
                x + 9,
                a + (2 if veranda and side > 0 else 0),
                b - (2 if veranda and side < 0 else 0),
            ),
            height + 1.65,
            height,
            hip=0.24,
        )
        wall = Parts()
        wall.box(
            x - 10,
            x + 10,
            side * 6 - 0.11,
            side * 6 + 0.11,
            z - 0.05,
            z + site.params("L_xy")["wall_height"],
        )
        site.put("L_xy", name + ".wall", wall, "lime")
        if veranda:
            veranda_mesh = Parts()
            y = side * setback
            lo, hi = sorted([y, y + side * 2.1])
            veranda_mesh.box(x - 9, x + 9, lo, hi, z + height - 0.24, z + height)
            for n in range(6):
                u = x - 8.8 + 3.52 * n
                veranda_mesh.box(u - 0.17, u + 0.17, y - 0.17, y + 0.17, z, z + height)
            site.put("L_xy", name + ".veranda", veranda_mesh, "lime")


def stairs(site, key):
    p = site.params(key)
    x, y = site.xy(key)
    steps = Parts()
    w = p["width"] / 2
    n = p["steps"]
    # One extended middle tread as a provisional rest platform.
    unit = p["length"] / (n + 1)
    end = x
    for i in range(1, n + 1):
        start = end - unit * (2 if i == n // 2 else 1)
        steps.box(start, end, y - w, y + w, 0, p["drop"] * i / n)
        end = start
    site.put(key, key, steps, "stone")


def chikan(site):
    landmarks(site, ["B08", "B_sqa"])
    for key in ("P04", "P05"):
        stairs(site, key)
    wall = Parts()
    wall.box(-24, -4, -1.46, -1.2, 0, site.params("W_sqa")["top_z"])
    site.put("W_sqa", "W_sqa", wall, "red_brick")
    # No guessed locations for the eight unidentified stairways.
    for side in [-1, 1]:
        for i in range(44):
            a = -120 + i * 4.5
            b = a + 4.48
            if side > 0 and any(a < y + 4 and b > y - 2 for y in [0, -46]):
                continue
            name = f"SH.{side}.{i:02d}"
            rng = site.rng(name)
            setback = rng.uniform(0.06, 0.31)
            edges = [old_street(t) for t in (a, (a + b) / 2, b)]
            if side < 0:
                hi = min(x - w / 2 for x, w in edges) - 0.43 - setback
                lo = hi - site.params("SH")["depth"]
            else:
                lo = max(x + w / 2 for x, w in edges) + setback
                hi = -24.6
            e = rng.uniform(*site.params("SH")["eaves_range"])
            block(
                site,
                "SH",
                name,
                (lo, hi, a, b),
                min(8, e + rng.uniform(0.82, 1.5)),
                e,
                across=True,
                approx=side > 0,
                split=3.32,
            )
    for side, key in [(-1, "Q_w"), (1, "Q_e")]:
        for i in range(-30, 30):
            a, b = i * 8, i * 8 + 7.98
            if side < 0 and (a < 20 and b > -15 or a < -44 and b > -48):
                continue
            if side > 0 and any(a < y + 4 and b > y - 4 for y in range(-240, 241, 60)):
                continue
            lo, hi = sorted((side * 7, side * 20))
            body = Parts()
            body.box(lo, hi, a, b, 0, 4.2)
            body.box(min(lo, side * 4), max(hi, side * 4), a, b, 4.2, 9)
            site.put(key, f"{key}.{i}", body, "lime")
    for x in range(27, 220, 40):
        for y in range(-210, 240, 60):
            block(
                site,
                "L_sm",
                f"L_sm.{x}.{y}",
                (max(21, x - 13), x + 13, y - 22, y + 22),
                9,
                7.5,
                across=True,
                approx=True,
            )


def rural(site):
    x, y = site.xy("village")
    for i in range(4):
        a = x + (i % 2) * 13
        b = y + (i // 2) * 12
        block(site, "village", f"village.{i}", (a - 5, a + 5, b - 4, b + 4), 5, 3.6)
    x, y = site.xy("kiln")
    block(site, "kiln", "kiln", (x - 5, x + 5, y - 4, y + 4), 4)
    part = Parts()
    part.box(x - 1, x + 1, y - 1, y + 1, 4, 8)
    site.put("kiln", "kiln.stack", part, "red_brick")


def build(site):
    {"xiying": xiying, "xichi_road": rural, "chikan": chikan}[site.region](site)
