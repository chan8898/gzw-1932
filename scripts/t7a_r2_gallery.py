"""S05 inspection plates from Cycles output only. Keep trials and controls separate."""

import json
from pathlib import Path
from hashlib import sha256
from shutil import copyfile
import numpy as np
import OpenEXR
from PIL import Image
from t7a_gallery import grade, load_project, save

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out/T7A_R2"
PLATES = ROOT / "previews/T7A_R2/S05"
FULL = ROOT / "review/T7A_R2"
LAYERS = "blue_brick red_brick stone wood cloth tile soil lime".split()
COLORS = [
    (74, 136, 210),
    (195, 85, 52),
    (156, 174, 162),
    (190, 145, 85),
    (234, 199, 72),
    (139, 105, 177),
    (134, 94, 76),
    (235, 235, 228),
]
CODE = "d5b70197111dee6f7a0dd66fb7ed1d86cacd649b"


def read(p):
    return json.loads(p.read_text())


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def check(path):
    j = read(path / "job.json")
    assert j["frame"] == 288 and j["shot"] == "S05" and j["device"] == "CPU"
    assert j["sha256"] == digest(path / "trial.png")
    im = Image.open(path / "trial.png")
    assert list(im.size) == j["size"]
    im.load()
    return j, im.convert("RGB")


def masks(path, j):
    assert j["passes"] == digest(path / "passes.exr")
    channels = OpenEXR.File(str(path / "passes.exr")).channels()
    planes = {k: channels["ViewLayer.area_" + k + ".X"].pixels for k in LAYERS}
    sums = sum(planes.values())
    assert np.all((sums >= -1e-5) & (sums < 1.0001))
    return planes


def main():
    PLATES.mkdir(parents=True, exist_ok=True)
    FULL.mkdir(parents=True, exist_ok=True)
    src = OUT / "owner288"
    j, im = check(src)
    assert (
        j["sha"] == CODE
        and j["size"] == [1920, 1080]
        and j["spp"] == 64
        and j["job"]["neutral"] is None
    )
    assert digest(src / "binding.json") == j["binding_sha256"]
    d = read(ROOT / "docs/T7A_R2_RENDER.json")
    for tag, parent in [("T6", "old"), ("R1", "raw")]:
        record = d["comparison_only_" + tag]
        path = ROOT / "out/T7A" / parent / "S05_trial_final_0288.png"
        assert digest(path) == record["sha256"]
        for key in [
            "frame",
            "camera",
            "rotation_xyz_rad",
            "size",
            "spp",
            "lens_mm",
            "focus",
            "fstop",
            "shift_y",
            "seed",
            "exposure",
            "mist",
            "look",
            "shutter",
            "fps",
            "blur",
            "adaptive",
            "bounces",
        ]:
            if tag == "T6" and key in ("shutter", "fps", "blur", "adaptive", "bounces"):
                # The T6 static job predates these metadata fields. Recover from its
                # frozen farm implementation and project timing, not from R2.
                import subprocess

                code = subprocess.check_output(
                    [
                        "git",
                        "show",
                        record["params"]["commit"] + ":scripts/farm_frames.py",
                    ],
                    text=True,
                )
                lines = {
                    "shutter": "motion_blur_shutter = 0.5",
                    "blur": "use_motion_blur = True",
                    "adaptive": 'use_adaptive_sampling = preset == "final"',
                    "bounces": "max_bounces = 4",
                }
                if key in lines:
                    assert lines[key] in code
                assert (
                    j[key]
                    == dict(shutter=0.5, fps=24, blur=True, adaptive=True, bounces=4)[
                        key
                    ]
                )
            else:
                assert j[key] == record["params"][key], (key, tag)
        copyfile(path, FULL / (tag + ".png"))
    copyfile(src / "trial.png", FULL / "S05_0288.png")
    bw, chain = grade(src / "trial.png", load_project())
    copyfile(src / "trial_bw.png", FULL / "gray.png")
    save(im, "street", PLATES)
    save(bw, "gray", PLATES)
    crops = {
        "east": (0, 0, 725, 941),
        "west": (1150, 0, 1920, 981),
        "hem": (687, 455, 1132, 897),
        "flags": (854, 739, 1888, 1080),
        "distance": (702, 172, 1203, 719),
    }
    for name, coords in crops.items():
        crop = im.crop(coords)
        save(crop, name, PLATES)
        crop.save(FULL / (name + ".png"))
    for name in [
        "fixfront",
        "fixside",
        "fixback",
        "p6door",
        "p6lime",
        "cut3",
        "back2",
        "p6back",
        "alley1",
        "door1",
    ]:
        meta, img = check(OUT / name)
        assert meta["job"]["mode"] == "proof"
        save(img, name, PLATES)
    planes = masks(src, j)
    picture = np.stack(list(planes.values()), axis=-1) @ np.array(COLORS, np.float32)
    save(Image.fromarray(picture.round().clip(0, 255).astype("uint8")), "masks", PLATES)
    np.savez_compressed(FULL / "visible.npz", **planes)
    info = dict(
        areas={k: float(v.sum(dtype=np.float64)) for k, v in planes.items()},
        grade=chain,
        crops=crops,
    )
    (OUT / "gallery.json").write_text(json.dumps(info, indent=2))
    print(info)
    for p in FULL.iterdir():
        assert p.stat().st_size <= 5000000, p


def controls(folder):
    records = []
    for k in LAYERS:
        a = folder / ("reference" if k != "lime" else "plaster")
        b = folder / ("off_" + k)
        normal, im = check(a)
        neutral, off = check(b)
        assert normal["sha"] == neutral["sha"] == CODE
        assert normal["job"]["neutral"] is None and neutral["job"]["neutral"] == k
        for key in [
            "lock",
            "manifest",
            "frame",
            "camera",
            "rotation_xyz_rad",
            "lens_mm",
            "spp",
            "size",
            "focus",
            "fstop",
            "exposure",
            "mist",
            "look",
            "seed",
            "shutter",
            "triangles",
            "device",
        ]:
            assert normal[key] == neutral[key]
        assert (
            read(a / "binding.json")["visible_bindings"]
            == read(b / "binding.json")["visible_bindings"]
        )
        mask = masks(a, normal)[k]
        delta = np.abs(np.asarray(im, dtype=float) - np.asarray(off, dtype=float)).mean(
            2
        )
        changed = float(np.average(delta, weights=mask))
        assert changed > 0.25
        # Fixed representative locations in the pre-registered camera; no ranking by appearance.
        x, y = {
            "blue_brick": (710, 94),
            "red_brick": (626, 235),
            "stone": (426, 392),
            "wood": (105, 249),
            "cloth": (336, 278),
            "tile": (268, 37),
            "soil": (663, 367),
            "lime": (380, 256),
        }[k]
        box = (max(0, min(x - 116, 568)), max(0, min(y - 85, 280)))
        rect = (*box, box[0] + 232, box[1] + 170)
        portion = mask[rect[1] : rect[3], rect[0] : rect[2]]
        assert portion.sum() > 1
        panel = Image.new("RGB", (696, 170))
        for index, img in enumerate(
            [
                im.crop(rect),
                off.crop(rect),
                Image.fromarray((portion * 255).round().clip(0, 255).astype("uint8")),
            ]
        ):
            panel.paste(img, (index * 232, 0))
        save(panel, "AB_" + k, PLATES)
        records.append(
            dict(
                layer=k,
                control=neutral,
                normal=normal,
                roi=rect,
                samples=float(mask.sum()),
                roi_samples=float(portion.sum()),
                masked_mean_absolute_byte_difference=changed,
            )
        )
    (OUT / "controls.json").write_text(json.dumps(records, indent=2))


if __name__ == "__main__":
    main()
    if (OUT / "revised/controls/reference").is_dir():
        controls(OUT / "revised/controls")
