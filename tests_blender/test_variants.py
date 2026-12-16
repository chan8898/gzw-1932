"""Isolated procedural specimens. Never save these scenes or change the project records."""

from copy import deepcopy
from itertools import groupby

import bpy

from gzw_bl import materials
from gzw_bl.buildings import arcade_barrack, gov_house
from gzw_bl.scene import digest, object_record
from gzw_bl.units import Site


def specimen(project, key, changes):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    site = Site(deepcopy(project), "xiying")
    site.params(key).update(changes)
    materials.library(site.common)
    builder = gov_house if key == "B01" else arcade_barrack
    group = builder.build({"site": site, "key": key}, site.rng(key))
    bpy.context.view_layer.update()
    assert all(not obj.data.validate() for obj in group.objects)
    return site, group


def count_openings(hit, width):
    # Count free runs bounded by measured piers, using a 2 cm section.
    mask = [hit(i / 50 + 0.01) for i in range(width * 50)]
    assert mask[0] and mask[-1]
    return sum(not occupied for occupied, _ in groupby(mask))


def check_front(site, group, n, support):
    s = site.scene
    base = s.objects["B01"]["ground_z"]
    pier = "B01.arcade" if support == "券" else "B01.square"
    assert ("B01.square" if support == "券" else "B01.arcade") not in group.objects
    # Inspect both the front and the return, including the upper shape of each opening.
    for suffix, length, start, count in [("", 30, 0, n), (".E", 20, 15.91, 5)]:
        front = s.objects[pier + suffix]

        def hit(u, z, front=front, suffix=suffix, start=start):
            origin = (-46 + u, 10, base + z) if not suffix else (-10, start + u, base + z)
            direction = (0, 1, 0) if not suffix else (-1, 0, 0)
            return front.ray_cast(origin, direction)[0]

        for z in (3.2, 7.4):
            assert count_openings(lambda u, z=z: hit(u, z + 0.55), length) == count
        # Crown ray intersects the masonry of an arch, not a straight shaft.
        assert hit(length / 2, 7.4 + 3.57) == (support == "券")
        if support == "方柱":
            assert "B01.lintel" + suffix in group.objects
    # Each ground-floor recess has its own closed box.
    assert len(s.objects["B01.recess"].data.polygons) == 3 * n * 6
    for sign in (-1, 1):
        stair = s.objects["B01.sideSteps" + str(sign)]
        x = sum(v[0] for v in stair.bound_box) / 8
        assert abs(x - (-31 + sign * min(2, n // 2) * 30 / n)) < 0.0001
    if n > 3:
        half = 45 / n
        assert (
            abs(max(v[0] for v in s.objects["B01.returns"].bound_box) + 31 - half - 0.23) < 0.0001
        )


def check_post(site, floors):
    s = site.scene
    z = s.objects["B03"]["ground_z"]
    for label, h in [("B03.cornice", 5.5), ("B03.roof", 7)]:
        assert (
            abs(max(v[2] for v in s.objects[label].bound_box) - z - h - 4.6 * (floors - 1)) < 0.0001
        )
    for j in range(floors):
        level = z + 1.7 + 4.6 * j

        def hit(u, level=level):
            return s.objects["B03.arches.E"].ray_cast((-10, 39 + u, level), (-1, 0, 0))[0]

        assert count_openings(hit, 42) == 12
    assert len(s.objects["B03.recess.E"].data.polygons) == floors * 12 * 6
    assert len(s.objects["B03.belts"].data.polygons) == floors * 6


def check(project, preview=None):
    original = deepcopy(project.scenes)
    hashes = set()
    cases = [
        ("B01", {"bays_front": n, "veranda_support": support})
        for n in (3, 5, 7, 9, 11)
        for support in ("券", "方柱")
    ]
    cases.extend(("B03", {"floors": n}) for n in (1, 2))
    for key, changes in cases:
        site, group = specimen(project, key, changes)
        if key == "B01":
            check_front(site, group, changes["bays_front"], changes["veranda_support"])
        else:
            check_post(site, changes["floors"])
        # Only mesh data and object placement contribute. Parameter strings cannot make this pass.
        records = [object_record(o) for o in group.objects]
        fingerprint = digest(sorted((o["geometry"], o["matrix"], o.get("repeat")) for o in records))
        assert fingerprint not in hashes
        hashes.add(fingerprint)
        print(
            "VARIANT",
            key,
            changes,
            len(records),
            sum(o["triangles"] for o in records),
            fingerprint,
            flush=True,
        )
        if preview and (key == "B03" or changes["bays_front"] in (7, 9)):
            preview(site, key, changes)
    for key, changes in [
        ("B01", {"veranda_support": "玻璃"}),
        ("B01", {"bays_front": 2}),
        ("B03", {"floors": 0}),
        ("B03", {"floors": 3}),
    ]:
        try:
            specimen(project, key, changes)
        except ValueError:
            continue
        raise AssertionError(changes)
    assert project.scenes == original
    print(
        "PASS 12 distinct geometry variants, 4 invalid specimens rejected; original project unchanged"
    )
