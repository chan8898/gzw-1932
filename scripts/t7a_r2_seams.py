"""Same three gait cycles as T7A. Check each tailored leg against the whole outer shirt."""

import sys, json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t7a_r2_frame import assemble, bpy, np, ROOT, CAST, Vector
from t7a_probe import measure, ROADS
from mathutils.bvhtree import BVHTree


def tree(verts, faces):
    return BVHTree.FromPolygons(verts, faces)


def check():
    s = bpy.context.scene
    lib, cast = assemble(s, None)
    roads = []
    for name in ROADS["S05"]:
        o = s.objects[name].evaluated_get(bpy.context.evaluated_depsgraph_get())
        roads.append(
            tree(
                [o.matrix_world @ v.co for v in o.data.vertices],
                [p.vertices[:] for p in o.data.polygons],
            )
        )
    actors = [s.objects[k] for k in sorted(CAST)]
    previous = {}
    contact = {k: [] for k in ("slip", "miss", "gap", "footprint")}
    parts = {}
    for rig in actors:
        o = s.objects[cast[rig.name]["replacement"]]
        fs = [[] for _ in range(6)]
        for p in o.data.polygons:
            x, y, z = p.center
            if p.material_index == 1:
                i = 1 + (x > 0)
            elif p.material_index == 0:
                i = 3 if abs(x) > 0.145 and z > 1.02 and p.index >= next_idx else 0
            else:
                next_idx = p.index + 1 + 56 * 64 + 4 * 44
                if z > 1.35 or z < 0.3 or z > 1.01:
                    continue
                i = 4 + (x > 0)
            fs[i].append(p.vertices[:])
        parts[rig.name] = fs
    results = []
    failures = []
    for f in [288, *range(80)]:
        s.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        measure(actors, f, roads, previous, contact)
        for rig in actors:
            ob = s.objects[cast[rig.name]["replacement"]].evaluated_get(dg)
            v = np.empty((len(ob.data.vertices), 3), np.float32)
            ob.data.vertices.foreach_get("co", v.ravel())
            assert np.isfinite(v).all()
            xyz = v.tolist()
            torso, left, right, sleeve, arm1, arm2 = [
                tree(xyz, faces) for faces in parts[rig.name]
            ]
            hits = [len(torso.overlap(q)) for q in [left, right, arm1, arm2]] + [
                len(left.overlap(right)),
                len(arm1.overlap(left)),
                len(arm2.overlap(right)),
            ]
            results.append([f, rig.name, *hits])
            if any(hits):
                failures.append(results[-1])
        if f in (288, 0, 39, 79):
            print(
                "poses",
                len(results),
                "failures",
                len(failures),
                failures[:3],
                flush=True,
            )
    summary = {k: [len(v), min(v), max(v)] if v else [] for k, v in contact.items()}
    print("CONTACT", summary, flush=True)
    target = ROOT / "out/T7A_R2" / sys.argv[-1]
    with target.open("x") as fp:
        json.dump(dict(contact=summary, poses=results), fp)
    assert not failures and not contact["miss"]


if __name__ == "__main__":
    check()
