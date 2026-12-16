"""Unconditional release gate. Measure only reloaded meshes, never YAML depth fields."""

import csv
import re
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests_blender")]
from gzw.baseline import (
    PLAN_HASH,
    PROJECTIONS,
    approved,
    reviewed_cut,
    verify_projections,
)
from gzw.chikan import fit


def bounds(obj):
    coords = [obj.matrix_world @ v.co for v in obj.data.vertices]
    return tuple((min(values), max(values)) for values in zip(*coords))


def sections(road):
    vertices = [road.matrix_world @ v.co for v in road.data.vertices]
    assert len(vertices) == 802
    pairs = list(zip(vertices[::2], vertices[1::2]))
    for i, (a, b) in enumerate(pairs):
        assert (
            a.y == b.y == -120 + i * 0.5 and 3 <= b.x - a.x <= 5 and a.z == b.z == 5
        ), "R05"
    # Edges are linear between stations. No unmeasured extrema inside a span.
    widths = [b.x - a.x for a, b in pairs]
    print("R05 stations", len(widths), "width m", min(widths), max(widths))
    return pairs


def audit(scene):
    obs = scene.objects
    pairs = sections(obs["R05"])
    drain = obs["R05.drain"]
    outer = [(drain.matrix_world @ v.co).x for v in list(drain.data.vertices)[::6]]
    assert len(outer) == 401
    bank = bounds(obs["terrace.wall"])[0][1]
    openings = {
        o.name: bounds(o)[1]
        for o in obs
        if o.name in ("P04", "P05") or o.name.startswith("pier_U")
    }
    assert len(openings) == 10
    rows = []
    for side, expected in (
        (1, set(range(44)) - {16, 17, 26, 27}),
        (-1, set(range(44))),
    ):
        names = {o.name for o in obs if re.fullmatch(rf"SH\.{side}\.\d+", o.name)}
        assert names == {f"SH.{side}.{i:02d}" for i in expected}, "missing SH"
        for name in sorted(names):
            o = obs[name]
            assert not o.hide_render and not o.hide_get() and not o.hide_viewport, (
                "hidden SH"
            )
            (x0, x1), (a, b), _ = bounds(o)
            # The wall axes are +/-X (depth), Y (frontage). Reject an unreviewed rotation.
            assert (
                o.matrix_world.to_3x3() @ Vector((1, 0, 0)) - Vector((1, 0, 0))
            ).length < 1e-6
            samples = [a, b] + [l.y for l, _ in pairs if a < l.y < b]

            def edge(y, west=False):
                k = (y + 120) * 2
                i = min(399, int(k))
                u, v = outer[i : i + 2] if west else [r.x for _, r in pairs[i : i + 2]]
                return u + (v - u) * (k - i)

            gap = (
                x0 - max(edge(y) for y in samples)
                if side > 0
                else min(edge(y, True) for y in samples) - x1
            )
            conflicts = (
                [key for key, (l, r) in openings.items() if a < r and l < b]
                if side > 0
                else []
            )
            depth = x1 - x0
            clear = bank - x1 if side > 0 else gap
            ok = (
                fit(b - a, depth, min(clear, gap))
                and not conflicts
                and not o.get("pending")
            )
            rows.append(
                {
                    "id": name,
                    "front_m": round(b - a, 5),
                    "depth_m": round(depth, 5),
                    "short_m": round(12 - depth, 5),
                    "front_x": round(x0 if side > 0 else x1, 5),
                    "south_y": round(a, 5),
                    "north_y": round(b, 5),
                    "road_or_drain_gap_m": round(gap, 5),
                    "bank_gap_m": round(clear, 5) if side > 0 else "",
                    "upper_access_overlap": " ".join(conflicts),
                    "status": "PASS" if ok else "HOLD",
                }
            )
    return rows


def record(scene):
    rows = audit(scene)
    folder = ROOT / "out/T4"
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / "lots.csv").open("w", newline="") as out:
        table = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
        table.writeheader()
        table.writerows(rows)
    failed = [r for r in rows if r["status"] != "PASS"]
    print("T4_REQUIRED", len(rows), "walls,", len(failed), "HOLD", flush=True)
    return failed


def gate(failed):
    if failed:
        raise AssertionError(
            f"T4_REQUIRED: {len(failed)} unapproved shop envelopes. Owner decision required."
        )


def identity(s):
    if (
        s.get("layout") != "D"
        or s.get("trial") is not None
        or s.get("layout_hash") != PLAN_HASH
        or s.get("shift_m") != 13.25
        or s.get("region") != "chikan"
        or s.get("year") != 1932
    ):
        raise ValueError("T4D unauthorized layout")


def release(s):
    from test_d_access import verify
    from test_d_layout import measure

    from gzw.model import load_project
    from gzw_bl.scene import input_hash, manifest

    identity(s)
    project = load_project()
    reviewed_cut(project)
    assert s["data_hash"] == input_hash(project, "chikan"), "stale D inputs"
    assert manifest(s)["hash"] == s["manifest_hash"], "reloaded scene changed"
    rows = audit(s)
    verify_projections(rows)
    assert not any(o.get("pending") for o in s.objects if o.name.startswith("SH.")), (
        "pending lot"
    )
    print("PASS exact historical projection comparison", PROJECTIONS, flush=True)
    verify(s)
    measure(s, approved(project.layout), rows)
    print(
        "PASS T4_REQUIRED D geometry: 84 shops, six direct and four branch routes",
        flush=True,
    )


if __name__ == "__main__":
    s = bpy.context.scene
    assert bpy.data.filepath
    if "--legacy" in sys.argv:
        gate([r for r in audit(s) if r["status"] != "PASS"])
    else:
        release(s)
