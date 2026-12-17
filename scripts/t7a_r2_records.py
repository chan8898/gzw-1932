"""Assemble evidence after control and repeat job archives have been hash checked."""

from copy import deepcopy
import json
import re
from pathlib import Path
from statistics import mean, pstdev
import numpy as np
from PIL import Image
from t7a_r2_gallery import CODE, FULL, OUT, ROOT, PLATES, read, check, digest, LAYERS
from gzw.r2_intake import CAST, coverage
from t7a_r2_surfaces import PIN, catalog

DOC = ROOT / "docs"
F = OUT / "revised"


def put(name, data):
    (DOC / ("T7A_R2_" + name + ".json")).write_text(
        json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False)
        + "\n"
    )


def measure(folder, label):
    job, im = check(folder)
    text = folder.with_suffix(".log").read_text()

    def seconds(pattern):
        m = re.search(r"Time:(\d+):(\d+\.\d+) .*?" + pattern, text)
        if not m:
            raise ValueError(pattern)
        return int(m[1]) * 60 + float(m[2])

    start = seconds("Sample 0/64")
    finish = seconds("Sample 64/64")
    result = dict(
        job,
        host=label,
        rss_bytes=job["rss_kib"] * 1024,
        render_log_sha256=digest(folder.with_suffix(".log")),
        first_sample_start=start,
        last_sample_end=finish,
        path_tracing_s=round(finish - start, 3),
        bvh_log_interval_s=[seconds("Building BVH"), seconds("Copying BVH to device")],
        post_excluding_oidn_s=job["seconds"]
        - job["cycles_seconds"]
        - job["oidn_seconds"],
    )
    return result


def matching(j, ref, master=True):
    assert all(
        j[x] == ref[x]
        for x in [
            "sha",
            "lock",
            "frame",
            "shot",
            "manifest",
            "candidate",
            "blender",
            "device",
            "engine",
            "look",
            "exposure",
            "mist",
            "seed",
            "fps",
            "blur",
            "shutter",
            "threshold",
            "adaptive",
            "bounces",
            "triangles",
        ]
    )
    assert j["job"]["neutral"] is None
    if master:
        assert all(
            j[x] == ref[x]
            for x in [
                "size",
                "spp",
                "camera",
                "rotation_xyz_rad",
                "lens_mm",
                "focus",
                "fstop",
                "shift_y",
            ]
        )
        assert j["job"]["mode"] == "master" and j["job"]["view"] == "street"


def evidence(job, binding, ab, areas):
    assert (
        job["lock"] == PIN
        and job["sha"] == CODE
        and job["candidate"]
        == __import__("hashlib")
        .sha256(json.dumps(binding, sort_keys=True).encode())
        .hexdigest()
    )
    assert set(binding["cast"]) == CAST
    for name, item in binding["cast"].items():
        assert (
            item["replacement"] == name + ".tailor"
            and item["replacement"] in binding["visible_bindings"]
        )
        assert item["base_vertices"] > 0 and item["tailored_vertices"] > 0
        assert item["source"] == catalog()["assets"][-1]["derivative_sha256"]
    assert set(areas) == set(LAYERS) and sum(areas.values()) <= 1920 * 1080
    assert sorted(a["layer"] for a in ab) == sorted(LAYERS)
    for a in ab:
        matching(a["normal"], job, False)
        assert (
            a["control"]["job"]["neutral"] == a["layer"] and a["control"]["sha"] == CODE
        )
        assert a["roi_samples"] > 1 and a["masked_mean_absolute_byte_difference"] > 0.25
    for r in catalog()["assets"]:
        if r["category"] == "body":
            continue
        traced = {
            o
            for o, (slots, _, _) in binding["visible_bindings"].items()
            for m in slots
            if r["original_sha256"] in binding["materials"].get(m, {}).values()
        }
        assert traced and not traced.difference(r["scene_object_ids"]), r["asset_id"]
    for k, v in areas.items():
        assert np.isfinite(v) and v >= 0
        if v > 0:
            assert coverage(v, v * 0.925)


def run():
    primary = OUT / "owner288"
    j, im = check(primary)
    b = read(primary / "binding.json")
    ab = read(OUT / "controls.json")
    gallery = read(OUT / "gallery.json")
    areas = gallery["areas"]
    evidence(j, b, ab, areas)
    assert digest(primary / "trial.png") == digest(FULL / "S05_0288.png")
    for folder in [
        F / "repeat/repeat",
        F / "regression/reopened",
        F / "controls/reference",
    ]:
        assert read(folder / "binding.json") == b
    assert (
        "PASS RELOAD " + j["candidate"] in (F / "regression/reopened.log").read_text()
    )
    repro, img = check(F / "repeat/repeat")
    matching(repro, j)
    runs = [measure(primary, "Cloud"), measure(F / "repeat/repeat", "Actions")]
    timings = [r["seconds"] for r in runs]
    diff = np.abs(np.asarray(im, dtype=np.int16) - np.asarray(img, dtype=np.int16))
    print(
        "Same source, pose and dependencies. Independent CPU RGB MAE",
        diff.mean(),
        "max",
        diff.max(),
    )
    for kind in ("sha", "candidate", "job", "frame", "spp", "camera"):
        x = deepcopy(repro)
        x[kind] = dict(
            sha="old",
            candidate="old",
            job={"mode": "proof", "neutral": None, "view": "door"},
            frame=289,
            spp=32,
            camera=[0, 0, 0],
        )[kind]
        try:
            matching(x, j)
        except AssertionError:
            print("REJECT source mismatch", kind)
        else:
            raise AssertionError(kind)
    for case in (
        "no controls",
        "missing cloth",
        "false AOV",
        "zero contribution",
        "replaced input",
        "lost mapping",
    ):
        mutated = deepcopy(ab)
        weights = areas.copy()
        obj = deepcopy(b)
        if case == "no controls":
            mutated = []
        if case == "missing cloth":
            del weights["cloth"]
        if case == "false AOV":
            mutated[0]["control"]["job"]["neutral"] = "wrong"
        if case == "zero contribution":
            mutated[0]["masked_mean_absolute_byte_difference"] = 0
        if case == "replaced input":
            obj["materials"]["R2.stone.2"] = {}
        if case == "lost mapping":
            obj["cast"].pop("S05.actor1")
        try:
            evidence(j, obj, mutated, weights)
        except AssertionError:
            print("REJECT actual evidence mutation", case)
        else:
            raise AssertionError(case)
    latest = dict(candidate=j["candidate"], code=CODE, asset_lock=PIN, shot="S05")
    usage = read(DOC / "T7A_R2_REAL_ASSET_USAGE.json")
    usage["coverage_by_frame"]["288"] = {
        k: dict(
            projected_pixel_equivalents=v,
            verified_external_weight=v * 0.925,
            fraction=0.925 if v else None,
        )
        for k, v in areas.items()
    }
    usage.update(
        **latest,
        ab=ab,
        rigs=b["cast"],
        status="WAIT_STILL",
        note="288 only. Opaque primary-hit weight multiplied by 0.925 scan mix. No visible lime at 288. Other frames pending.",
        source_files="T7A_R2_SURFACE_LOCK.json",
        evaluated_bindings=b["visible_bindings"],
        derivatives=b["materials"],
        mask_sha256=digest(FULL / "visible.npz"),
    )
    put("REAL_ASSET_USAGE", usage)
    motion = read(DOC / "T7A_R2_MOTION.json")
    motion.update(**latest, stage="G3 still only", status="WAIT_STILL")
    put("MOTION", motion)
    perf = read(DOC / "T7A_R2_PERFORMANCE.json")
    perf.update(
        **latest,
        benchmark="4 CPU; host memory differs. No concurrent heavy local jobs. No speedup claim.",
        measurements=dict(
            mean_s=mean(timings),
            range_s=max(timings) - min(timings),
            population_sd_s=pstdev(timings),
            mean_absolute_rgb_delta=float(diff.mean()),
            max_rgb_delta=int(diff.max()),
        ),
        runs=runs,
        status="FAIL/PERFORMANCE" if max(timings) > 120 else "REVIEW",
    )
    put("PERFORMANCE", perf)
    render = read(DOC / "T7A_R2_RENDER.json")
    render.update(
        **latest,
        rendered=[j],
        repeat=repro,
        comparison_only_superseded=[
            read(OUT / "main288/job.json"),
            read(OUT / "repeat/repeat/job.json"),
        ],
        status="WAIT_STILL",
        gallery=gallery,
        artifacts=read(F / "pbr/arts.json")["artifacts"],
        auxiliary_proofs_before_code_freeze=[
            read(o / "job.json")
            for o in sorted(OUT.iterdir())
            if o.is_dir()
            and (o / "job.json").exists()
            and read(o / "job.json")["job"]["mode"] == "proof"
        ],
        plates={p.name: digest(p) for p in PLATES.iterdir()},
        downloads={
            p.name: [digest(p), p.stat().st_size]
            for p in FULL.iterdir()
            if p.name != "SHA256SUMS"
        },
    )
    put("RENDER", render)
    print("288 only. No sequence or visual approval.", latest)


if __name__ == "__main__":
    run()
