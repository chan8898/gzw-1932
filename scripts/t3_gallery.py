"""Validate actual raster provenance before combining the T3 mobile plates."""

import hashlib
import json
from pathlib import Path

from contact_sheet import save
from PIL import Image, ImageStat
from ref_compare import panel

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "previews/T3"
BASE = "05de7b7281aa3415ab95e2e59bb50411d9ef7277"
PLATES = [
    "Pull",
    "Walk",
    "Carry",
    "Uniform",
    "Handcart",
    "Ox",
    "S04a",
    "Sampan",
    "Junk",
    "Steamer",
    "Terminalia",
    "Banyan",
    "Garden",
]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def motion(images, dest):
    # Every frame is an actual sampled pose. GIF timing has 10 ms granularity.
    for size in [(320, 180), (288, 162), (256, 144), (224, 126)]:
        frames = [
            im.convert("L")
            .resize(size, Image.Resampling.LANCZOS)
            .quantize(32, dither=Image.Dither.NONE)
            for im in images
        ]
        frames[0].save(
            dest,
            save_all=True,
            append_images=frames[1:],
            duration=[120, 130] * 12,
            loop=0,
            disposal=2,
        )
        if dest.stat().st_size <= 400000:
            break
    with Image.open(dest) as test:
        assert test.n_frames == 24 and dest.stat().st_size <= 400000
        ms = 0
        for i in range(test.n_frames):
            test.seek(i)
            ms += test.info["duration"]
        assert ms == 3000


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    record = {"baseline": BASE, "scenes": {}, "frames": {}, "gallery": {}}
    old = json.loads((ROOT / "docs/T2_RENDER_RECORD.json").read_text())
    for key, meta in old["gallery"].items():
        assert sha(ROOT / "previews/T2" / key) == meta["sha256"]
    for name in ["xiying", "xichi_road", "chikan"]:
        path = ROOT / "build" / (name + "_manifest.json")
        assert path.read_bytes() == (path.parent / "t3-repeat" / path.name).read_bytes()
        data = json.loads(path.read_text())
        record["scenes"][name] = {
            "manifest": data["hash"],
            "triangles": data["triangles"],
            "objects": len(data["objects"]),
            "file_sha256": sha(path),
        }

    def read(name, frame, mode="gray", stage="T3", region="xiying", preset="preview"):
        tag = f"{name}_{mode}_{preset}_{frame:04d}"
        key = stage + "/" + tag
        path = ROOT / "out" / stage / region / (tag + ".png")
        info = json.loads(path.with_suffix(".json").read_text())
        p = info["params"]
        assert (
            p["shot"] == name
            and p["mode"] == mode
            and p["frame"] == frame
            and p["region"] == region
        )
        assert p["engine"] == "Cycles CPU" and p["blender"] == "4.3.2" and p["seed"] == 1932
        assert p["preset"] == preset and p["spp"] == (16 if preset == "preview" else 4)
        assert p["size"] == ([960, 540] if preset == "preview" else [320, 180])
        if stage != "T3_QA":
            expect = old["manifest"] if name == "T2_S02" else record["scenes"][region]["manifest"]
            assert p["manifest"] == expect
        assert sha(path) == info["sha256"] and info["seconds"] > 0
        im = Image.open(path).convert("RGB")
        assert list(im.size) == p["size"] and ImageStat.Stat(im.convert("L")).stddev[0] > 2
        record["frames"][key] = info
        return key, im

    def publish(name, parts, layout="one"):
        keys, images = zip(*parts)
        path = OUT / (name + (".gif" if layout == "gif" else ".jpg"))
        if layout == "gif":
            motion(images, path)
        else:
            w, h = (600, 338) if layout == "sheet" else (960, 540)
            stack = layout == "stack"
            combined = Image.new("RGB", (w, h * len(images)) if stack else (w * len(images), h))
            for i, im in enumerate(images):
                combined.paste(
                    im.resize((w, h), Image.Resampling.LANCZOS), (0, h * i) if stack else (i * w, 0)
                )
            save(combined, name, OUT)
        record["gallery"][path.name] = {
            "frames": keys,
            "sha256": sha(path),
            "bytes": path.stat().st_size,
        }
        assert path.stat().st_size <= 400000

    def compare(a, b):
        for k in [
            "camera",
            "rotation_xyz_rad",
            "lens_mm",
            "shift_y",
            "size",
            "exposure",
            "seed",
            "look",
            "mist",
        ]:
            assert record["frames"][a[0]]["params"][k] == record["frames"][b[0]]["params"][k], k

    for name in ["S02", "S03a", "S03b", "S03c"]:
        n = 576 if name == "S02" else 288
        frames = [read(name, i) for i in (0, n // 2, n - 1)]
        evidence = read(name, n - 1, "evidence")
        compare(frames[-1], evidence)
        publish(name, [frames[-1]])
        publish(name + "_evidence", [evidence])
        publish(name + "_sheet", frames, "sheet")
        if name == "S02":
            before = read("T2_S02", 575)
            compare(before, frames[-1])
            publish("S02_compare", [before, frames[-1]], "stack")
            ref = "S-P02_government_house.jpg"
            publish("ref_S02_vs_SP02", [frames[-1], (ref, panel(ref, Path("/opt/gzw_refs")))])
    for name in PLATES:
        region = {
            "Handcart": "chikan",
            "Carry": "chikan",
            "S04a": "xichi_road",
            "Ox": "xichi_road",
        }.get(name, "xiying")
        mode = "trial" if name in ("Terminalia", "Garden", "Banyan") else "gray"
        moving = name in ("Pull", "Walk", "Carry")
        frames = [read(name, i, mode, "T3_QA", region) for i in ([0, 6, 12] if moving else [0])]
        publish(name, [frames[0]])
        if moving:
            assert len({record["frames"][f[0]]["sha256"] for f in frames}) == 3
            publish(name + "_motion", frames, "sheet")
    for name, region in [("S04a", "xichi_road"), ("S05", "chikan")]:
        paths = list((ROOT / "out/T3_probe" / region).glob(name + "_gray_preview_*.json"))
        assert len(paths) == 1
        read(name, int(paths[0].stem[-4:]), stage="T3_probe", region=region)
    clip = [read("Tracking", i, stage="T3_QA", preset="smoke") for i in range(0, 72, 3)]
    assert len({record["frames"][k]["sha256"] for k, _ in clip}) == 24
    publish("Tracking", clip, "gif")
    assert len(record["frames"]) == 62 and len(record["gallery"]) == 31
    (ROOT / "docs/T3_RENDER_RECORD.json").write_text(json.dumps(record, indent=2) + "\n")


if __name__ == "__main__":
    main()
