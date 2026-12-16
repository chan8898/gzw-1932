"""Build T4 review plates only from verified Cycles frames and measured lots."""

import csv
import json
import subprocess
from pathlib import Path

from contact_sheet import save
from PIL import Image, ImageDraw, ImageFont
from ref_compare import PAIRS, panel
from t3_gallery import ROOT, sha
from t3_sampan_gallery import motion

STAGE = ROOT / "out/T4"
OUT = ROOT / "previews/T4"
SURVEY = {
    "Grove": (0.1, 5000),
    "Well": (0.1, 5000),
    "Stone": (0.1, 5000),
    "District": (0.1, 5000),
    "Court": (939, 5000),
    "Bell": (940, 5000),
    "Plan": (0.1, 5000),
    "Section": (949.8, 952.3),
}


def diagram(name, photo, meta):
    """Retain all camera pixels. The technical scale sits below the actual frame."""
    with (STAGE / "lots.csv").open() as f:
        walls = {r["id"]: r for r in csv.DictReader(f)}
    a, b = walls["SH.-1.28"], walls["SH.1.28"]
    assert a["status"] == "PASS" and b["status"] == "HOLD"
    for row in (a, b):
        assert float(row["south_y"]) < 8.24 < float(row["north_y"])
    xw, xe = float(a["front_x"]), float(b["front_x"])
    w, e = float(a["depth_m"]), float(b["depth_m"])
    assert meta["projection"] == "ORTHO"
    roll = abs(meta["rotation_xyz_rad"][2])
    if abs(roll - 3.14159265) < 0.0001:
        assert name == "Plan"
        photo = photo.transpose(Image.Transpose.ROTATE_180)
        meta["plate_rotation_degrees"] = 180
    else:
        assert roll < 0.0001
    assert meta["ortho_width_m"] == 32 and abs(meta["camera"][0] + 29) < 0.001

    def px(x):
        return round(480 + (x + 29) * 30)

    plate = Image.new("RGB", (960, 782), "#101e29")
    plate.paste(photo)
    draw = ImageDraw.Draw(plate)
    font, index = subprocess.check_output(
        ["fc-match", "-f", "%{file}\\n%{index}", "Noto Sans CJK SC"], text=True
    ).splitlines()

    def label(x, y, txt, size, color="#ecf5ff", anchor="lm"):
        draw.text(
            (x, y),
            txt,
            font=ImageFont.truetype(font, size, index=int(index)),
            fill=color,
            anchor=anchor,
        )

    def ruler(x0, x1, y, color):
        draw.line((px(x0), y, px(x1), y), width=4, fill=color)
        for x in (x0, x1):
            draw.line((px(x), y - 9, px(x), y + 9), width=3, fill=color)

    aqua = "#79e3c4"
    coral = "#ff9e89"
    sand = "#ffdb8a"
    ruler(xw - w, xw, 570, aqua)
    ruler(xe, xe + e, 570, coral)
    ruler(xe, xe + 12, 650, sand)
    label(40, 605, f"西侧墙身   {w:.2f} m", 25, aqua)
    label(520, 605, f"东侧占位   {e:.3f} m", 25, coral)
    label(493, 684, f"东侧要求   12.00 m    缺 {12 - e:.3f} m", 23, sand)
    label(40, 660, "28 号样段    Y = 8.24 m", 24)
    label(40, 701, "西  ←   大通街   →  东", 21)
    label(
        40,
        750,
        ("正射俯视" if name == "Plan" else "向北剖视")
        + "    |    坎边 X = −24.50 m    |    黄线仅为校核尺度，未跨坎建屋",
        22,
    )
    return plate


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    frames, gallery, scenes = {}, {}, {}
    for region in ("xiying", "xichi_road", "chikan"):
        path = ROOT / "build" / (region + "_manifest.json")
        info = json.loads(path.read_text())
        scenes[region] = {
            "objects": len(info["objects"]),
            "triangles": info["triangles"],
            "manifest": info["hash"],
            "file_sha256": sha(path),
        }

    def load(name, f=0, mode="gray"):
        smoke = name == "Crossing"
        preset = "smoke" if smoke else "preview"
        shot = "QA" if name in SURVEY else name
        tag = f"{shot}_{mode}_{preset}_{f:04d}"
        key = f"{name}/{tag}"
        path = STAGE / name / "chikan" / (tag + ".png")
        rec = json.loads(path.with_suffix(".json").read_text())
        p = rec["params"]
        assert p["blender"] == "4.3.2" and p["engine"] == "Cycles CPU" and p["seed"] == 1932
        assert rec["sha256"] == sha(path) and p["manifest"] == scenes["chikan"]["manifest"]
        assert (p["shot"], p["mode"], p["frame"], p["preset"]) == (shot, mode, f, preset)
        assert p["size"] == ([320, 180] if smoke else [960, 540]) and p["spp"] == (
            4 if smoke else 16
        )
        if name in SURVEY:
            p["clip_m"] = SURVEY[name]
        frames[key] = rec
        with Image.open(path) as im:
            assert list(im.size) == p["size"] and im.format == "PNG"
            return key, im.convert("RGB")

    def record(file, keys):
        path = OUT / file
        assert path.stat().st_size <= 400000
        gallery[file] = {"bytes": path.stat().st_size, "sha256": sha(path), "frames": keys}

    def emit(name, im, keys):
        save(im, name, OUT)
        record(name + ".jpg", keys)

    for name in [*SURVEY, "Pier4", "Pier5", "Red", "Arcade", "Bays"]:
        mode = (
            "evidence"
            if name in {"Plan", "Section"}
            else "trial"
            if name in {"Red", "Bays", "Grove", "Well", "Stone"}
            else "gray"
        )
        key, im = load(name, mode=mode)
        if name in {"Plan", "Section"}:
            im = diagram(name, im, frames[key]["params"])
        emit(name, im, [key])
    for name, n, hero in (("S05", 576, 288), ("S06", 672, 336), ("S07", 624, 623)):
        sheet = Image.new("RGB", (1800, 338))
        keys = []
        for j, t in enumerate((0, n // 2, n - 1)):
            key, im = load(name, t)
            keys.append(key)
            sheet.paste(im.resize((600, 338), Image.Resampling.LANCZOS), (j * 600, 0))
            if t == hero:
                emit(name, im, [key])
                ek, ev = load(name, t, "evidence")
                for param in ("camera", "rotation_xyz_rad", "shift_y", "lens_mm"):
                    assert frames[ek]["params"][param] == frames[key]["params"][param]
                emit(name + "_evidence", ev, [ek])
                if name == "S05":
                    old = ROOT / "previews/T1/S05_white.jpg"
                    compare = Image.new("RGB", (960, 1080))
                    compare.paste(Image.open(old))
                    compare.paste(im, (0, 540))
                    emit("Compare", compare, [key])
                    gallery["Compare.jpg"]["t1_sha256"] = sha(old)
                if name == "S07":
                    ref = PAIRS[name][2]
                    pic = Image.new("RGB", (1920, 540))
                    pic.paste(im)
                    pic.paste(panel(ref, Path("/opt/gzw_refs")), (960, 0))
                    emit("ref_S07_vs_SP04", pic, [key])
        emit(name + "_sheet", sheet, keys)
    keys, images = zip(*(load("Crossing", f) for f in range(504, 576, 3)))
    assert len({im.tobytes() for im in images}) == 24
    motion(images, OUT / "Crossing.gif")
    record("Crossing.gif", keys)
    assert len(frames) == 49 and len({r["params"]["commit"] for r in frames.values()}) == 1
    assert set(gallery) == {p.name for p in OUT.iterdir()}
    rss = {}
    for batch in ("survey", "street", "details", "motion", "landings"):
        log = (STAGE / (batch + ".log")).read_text()
        rss[batch] = max(int(l.split()[-1]) for l in log.splitlines() if l.startswith("RSS_KIB "))
    payload = {
        "baseline": "623ca36cef8622afd87dcdef8647bf9374acc1b4",
        "bounces": {"max": 4, "diffuse": 2, "glossy": 2, "transmission": 4},
        "batch_blender_peak_kib": rss,
        "scenes": scenes,
        "frames": frames,
        "gallery": gallery,
    }
    (ROOT / "docs/T4_RENDER_RECORD.json").write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
    )


if __name__ == "__main__":
    main()
