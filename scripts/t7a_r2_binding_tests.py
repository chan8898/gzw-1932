"""Read-only S05 negative fixtures on in-memory copies. Do not render these."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t7a_r2_frame import STYLE, bpy, assemble, audit, DERIVATIVE, ROOT, json, sha256


def run():
    s = bpy.context.scene
    lib, cast = assemble(s, None)
    expected = json.loads((ROOT / "out/T7A_R2/owner288/binding.json").read_text())

    def consistent():
        bpy.context.view_layer.update()
        report = audit(s, lib, cast)
        assert report == expected
        for rig, item in cast.items():
            ob = s.objects[item["replacement"]]
            assert ob["source"] == DERIVATIVE and ob.modifiers[0].show_render
            assert ob.parent.name == rig and ob.visible_camera and not ob.hide_render
        for (key, v), mat in lib.mats.items():
            a = next(n for n in mat.node_tree.nodes if n.type == "OUTPUT_AOV")
            assert a.aov_name == "area_" + STYLE[key][0]
            assert not a.mute and a.inputs["Value"].default_value == 1
        for row in report["materials"].values():
            for digest in row.values():
                assert len(digest) == 64

    def fault(name, obj, k, value):
        old = getattr(obj, k)
        try:
            setattr(obj, k, value)
            try:
                consistent()
            except AssertionError:
                print("REJECT", name, flush=True)
            else:
                raise AssertionError("accepted " + name)
        finally:
            setattr(obj, k, old)

    consistent()
    obj = s.objects["S05.actor7.tailor"]
    legacy = obj.data.materials[0]
    try:
        obj.data.materials[0] = bpy.data.materials["trial.indigo"]
        try:
            consistent()
        except AssertionError:
            print("REJECT B17 legacy shirt on actor7")
        else:
            raise AssertionError("accepted legacy shirt")
    finally:
        obj.data.materials[0] = legacy
    fault("B18 hidden body", obj, "hide_render", True)
    fault("B19 rig removed", obj.modifiers[0], "object", None)
    fault("B19 modifier inactive", obj.modifiers[0], "show_render", False)
    mat = s.objects["R05.flags"].data.materials[0]
    nodes = mat.node_tree.nodes
    mix = next(n for n in nodes if n.type == "MIX_RGB" and n.blend_type == "MIX")
    fault("B10 negligible scan weight", mix.inputs[0], "default_value", 0.001)
    fault(
        "B10 inactive normal",
        next(n for n in nodes if n.type == "NORMAL_MAP"),
        "mute",
        True,
    )
    fault(
        "B22 false class AOV",
        next(n for n in nodes if n.type == "OUTPUT_AOV"),
        "aov_name",
        "area_wood",
    )
    fault("hidden shop", s.objects["SH.1.29"], "hide_render", True)
    # Real link deletion at the end, no serialization of the mutation.
    sock = nodes["Principled BSDF"].inputs["Base Color"]
    mat.node_tree.links.remove(sock.links[0])
    try:
        consistent()
    except AssertionError:
        print("REJECT B10 unconnected image")
    else:
        raise AssertionError("accepted detached scan")
    print("PASS", sha256(json.dumps(expected, sort_keys=True).encode()).hexdigest())


if __name__ == "__main__":
    run()
