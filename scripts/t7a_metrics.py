"""Cross-check Actions receipts against locally reloaded shot geometry and all decoded frames."""

import json
import re
import statistics
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
from farm_chunk import check_media, checksum
from t7a_samples import OUT, TAKES, spans, spec, unique

from gzw.farm import read, write
from gzw.t7a_review import TARGETS


def summarise(values):
    return {
        "n": len(values),
        "min": min(values),
        "max": max(values),
        "mean": round(statistics.mean(values), 4),
        "median": statistics.median(values),
    }


def region_metrics(key):
    result = read(OUT / f"audit-{key}.json")
    s = (OUT / "log" / f"main-{key}").read_text()
    b = re.search(r"BUILT (\w+) (\d+) (\d+) (\w+) ([.\d]+)", s)
    assert b[1] == key and b[4] == result["manifest"]
    assert int(b[3]) == result["triangles_including_instances"] <= 20000000
    result.update(
        build_seconds=float(b[5]),
        build_peak_kib=int(re.search(r"BUILD_PEAK_KIB \w+ (\d+)", s)[1]),
        objects=int(b[2]),
        blend_bytes=(ROOT / f"build/{key}_1932.blend").stat().st_size,
    )
    return result


def decode(key, proof):
    path = ROOT / f"previews/T7A/{key}.mp4"
    start, n, _ = TAKES[key]
    preset, (w, h, spp) = spec(key)
    assert proof["preset"] == preset and proof["size"] == [w, h] and proof["spp"] == spp
    assert proof["fps"] == 24 and proof["source_range"] == [start, start + n]
    assert (
        proof["sha256"] == checksum(path)
        and proof["bytes"] == path.stat().st_size <= 5000000
    )
    check_media(path, (w, h), n, "yuv420p")
    output = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-xerror",
            "-i",
            str(path),
            "-f",
            "framehash",
            "-hash",
            "sha256",
            "-",
        ],
        text=True,
    )
    hashes = [
        row.split(",")[-1].strip()
        for row in output.splitlines()
        if not row.startswith("#")
    ]
    unique(hashes, n)
    assert hashes == proof["decoded_sha256"]
    frames = proof["frames"]
    assert [f["frame"] for f in frames] == list(range(start, start + n))
    for k in ("seed", "rgb_sha256", "sha256"):
        unique([f[k] for f in frames], n)
    return frames


def metrics():
    motion = read("docs/T7A_MOTION.json")
    static = read("docs/T7A_RENDER.json")
    assert static["motion_sha256"] == checksum(Path("docs/T7A_MOTION.json"))
    assert motion["takes"].keys() == TAKES.keys()
    regions = {key: region_metrics(key) for key in ("xiying", "chikan", "xichi_road")}
    blocks = read(OUT / "artifacts.json")
    replacement = read(OUT / "replacement-artifacts.json")
    sources = {
        row["name"]: row
        for row in blocks["artifacts"]
        if row["name"].startswith(("source-S01a", "source-S02"))
    } | {
        row["name"]: row
        for row in replacement["artifacts"]
        if row["name"].startswith(("source-S05", "source-S07"))
    }
    assert {f"source-{label}" for label in spans()} == sources.keys()
    summaries = {}
    for tag, record in static["shots"].items():
        region = regions[TARGETS[tag]]
        assert record["baseline"]["params"]["manifest"] == region["baseline"]
        frames = region["shots"][tag]["frames"]
        for row in [record["raw"], *record["plates"].values()]:
            p = row["params"]
            assert (
                p["manifest"] == region["manifest"]
                and p["cast"] == region["shots"][tag]["cast"]
            )
            assert p["visible"] == frames[str(p["frame"])][0]
        still = record["raw"]
        summaries[tag] = {
            "source": still["params"]["frame"],
            "seconds": still["seconds"],
            "cycles_seconds": still["cycles_seconds"],
            "oidn_seconds": still["oidn_seconds"],
            **still["profile"],
            "over_120": still["seconds"] > 120,
        }
    clips = {}
    for key, proof in motion["takes"].items():
        tag = key.split("-")[0]
        r = regions[TARGETS[tag]]
        hero = static["shots"][tag]["raw"]["params"]
        if proof["commit"] != hero["commit"]:
            # The garment fix commit was merged with the first-pass movie receipts.
            # Only evidence and workflow metadata may differ between render inputs.
            assert tag in {"S05", "S07"}
            subprocess.run(
                [
                    "git",
                    "diff",
                    "--exit-code",
                    hero["commit"],
                    proof["commit"],
                    "--",
                    "gzw",
                    "gzw_bl",
                    "data",
                    "scripts",
                    "tools",
                ],
                check=True,
            )
        assert proof["manifest"] == r["manifest"] and proof["actors"] == hero["cast"]
        frames = decode(key, proof)
        for f in frames:
            expected = r["shots"][tag]["frames"][str(f["frame"])]
            assert f["visible_meshes"] == expected[0], (
                key,
                f["frame"],
                f["visible_meshes"],
                expected,
            )
        clip = {
            k: summarise([f[k] for f in frames])
            for k in ("seconds", "cycles_seconds", "oidn_seconds", "visible_meshes")
        }
        for k in (
            "blender_kib",
            "child_kib",
            "prepare_to_sample_s",
            "bvh_start_to_sample_s",
        ):
            clip[k] = summarise([f["profile"][k] for f in frames])
        clip["over_120_hd"] = (
            sum(f["seconds"] > 120 for f in frames) if proof["spp"] == 64 else None
        )
        print(
            "DECODE + SCENE",
            key,
            proof["size"],
            len(frames),
            "24fps",
            proof["sha256"],
            clip["seconds"],
        )
        clips[key] = clip
    info = {
        "target_seconds": 120,
        "device": "Cycles CPU, 4 threads, Blender 4.3.2",
        "static": summaries,
        "motion": clips,
        "regions": regions,
        "run": motion["run"],
        "chikan_retake": motion["retake"],
        "palm_surface_clearance": read(OUT / "grips.json"),
        "sampling_note": "Separate wall-clock readings. Local checks may overlap rendering. Hosted CPU runners vary. Adaptive maximum 64 samples for HD, preview 16. CPU peak RSS is per process high-water, not a sum. GPU, full film and release not tested.",
        "inventory_note": "Triangles count linked copies. Texture byte estimate is unpacked image data, excluding procedural shaders. Shader node counts are structural, not exclusive CPU timings. BVH interval includes preparation between first BVH log and Sample 0. OIDN elapsed is measured around the external CPU command. See T7A_RENDER and T7A_MOTION for frame-level data.",
        "artifacts": {
            k: {m: r[m] for m in ("id", "digest", "size_in_bytes", "expires_at")}
            for k, r in sources.items()
        },
    }
    write("docs/T7A_PERFORMANCE.json", info)
    return info


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Verification requires assertions")
    print(json.dumps(metrics()["static"], indent=2))
