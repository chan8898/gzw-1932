"""Reversible fault injection against the checks called by the D release gate."""

import bpy
import t4_required
from test_d_layout import layout, lot

from gzw.model import load_project
from gzw_bl.scene import manifest


def negative(s):
    initial = manifest(s)
    plan = load_project().layout
    branch = s.objects["D.branch0"]
    shop = s.objects["SH.1.02"]

    def reject(label, check, reason=None):
        bpy.context.view_layer.update()
        try:
            check()
        except (AssertionError, ValueError) as exc:
            assert reason is None or reason in str(exc), (label, exc)
            print("REJECT D", label, str(exc), flush=True)
        else:
            raise AssertionError("accepted " + label)

    def network():
        layout(s, plan)

    def assembly():
        lot(s, shop.name)

    def identity():
        t4_required.identity(s)

    try:
        s["layout"] = "C"
        reject("layout C", identity, "unauthorized")
        s["layout"] = "D"
        s["trial"] = "D"
        reject("isolated trial", identity, "unauthorized")
    finally:
        s["layout"] = "D"
        if "trial" in s:
            del s["trial"]
    try:
        s.collection.objects.unlink(branch)
        reject("deleted branch", network, "missing or extra")
    finally:
        s.collection.objects.link(branch)
    try:
        branch.location.y += 0.05
        reject("disconnected endpoint", network, "connector transform")
    finally:
        branch.location.y = 0
    original = branch.data
    copy = original.copy()
    try:
        branch.data = copy
        copy.clear_geometry()
        reject("missing pavement", network, "missing pavement")
    finally:
        branch.data = original
        bpy.data.meshes.remove(copy)
    try:
        branch["location_grade"] = "A"
        reject("invented location grade", network, "grade")
    finally:
        branch["location_grade"] = "U"
    well = s.objects["P05.well"]
    origin = well.location.copy()
    try:
        # Introduce an actual obstruction in the traversed strip.
        well.location.x -= 0.39
        well.location.y -= 56
        from test_d_access import verify

        reject("blocked branch", lambda: verify(s), "D.branch0")
    finally:
        well.location = origin
    original = shop.location.copy()
    try:
        shop.location.x += 4
        reject("known projection cannot excuse bank crossing", assembly, "bank")
        shop.location = original
        shop.location.y = -119
        reject("known projection cannot excuse overrun", assembly, "outside")
    finally:
        shop.location = original
    bpy.context.view_layer.update()
    assert manifest(s) == initial
    print("PASS no mutation persisted")
