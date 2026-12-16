"""Build the supplementary mobile plates with immutable frame-level provenance."""

import csv
import json
import subprocess

from contact_sheet import save
from PIL import Image, ImageDraw, ImageFont
from t3_gallery import ROOT, sha
from t3_sampan_gallery import motion

STAGE = ROOT / "out/T4A"
OUT = ROOT / "previews/T4A"


def ruler(im, mode, p):
    assert p["ortho_width_m"] == 32 and p["camera"][0] == -39
    if mode == "Plan":
        assert abs(abs(p["rotation_xyz_rad"][2]) - 3.14159) < 0.0001
        im = im.transpose(Image.Transpose.ROTATE_180)
        p["plate_rotation_degrees"] = 180
    else:
        assert abs(p["rotation_xyz_rad"][2]) < 0.0001
        p["clip_m"] = [949.8, 952.8]
    with (STAGE / "lots.csv").open() as f:
        rows = {r["candidate"]: r for r in csv.DictReader(f)}
    board = Image.new("RGB", (960, 705), "#102534")
    board.paste(im)
    draw = ImageDraw.Draw(board)
    font, index = subprocess.check_output(
        ["fc-match", "-f", "%{file}\\n%{index}", "Noto Sans CJK SC"], text=True
    ).splitlines()

    def label(x, y, text, size, color):
        draw.text(
            (x, y),
            text,
            fill=color,
            font=ImageFont.truetype(font, size, index=int(index)),
            anchor="mm",
        )

    for side, key, color in [(-1, "西", "#82e1c9"), (1, "东", "#ffd493")]:
        row = rows[f"SH.{side}.28"]
        assert float(row["new_y"]) < 8.24 < float(row["new_y"]) + float(row["width"])
        start = round(480 + 30 * (float(row["new_x"]) + 39))
        depth = float(row["depth"])
        end = start + side * round(30 * depth)
        draw.line((start, 569, end, 569), fill=color, width=4)
        for x in (start, end):
            assert 0 <= x < 960
            draw.line((x, 557, x, 581), width=3, fill=color)
        label((start + end) // 2, 614, f"{key}侧墙身   {depth:.2f} m", 27, color)
    label(480, 666, "方案 A　28 号样段　Y = 8.24 m　｜　30 px/m　｜　位置未核实", 24, "#e0edf2")
    return board


def main():
    OUT.mkdir(exist_ok=True, parents=True)
    sources = {"C": "", "A": "T4A/11.0", "CH": "T4A/CH", "AH": "T4A/AH"}
    scenes = {}
    for k, v in sources.items():
        src = ROOT / "build" / v / "chikan_manifest.json"
        r = json.loads(src.read_text())
        scenes[k] = {
            "manifest": r["hash"],
            "objects": len(r["objects"]),
            "triangles": r["triangles"],
            "file_sha256": sha(src),
        }
    frames = {}
    gallery = {}

    def read(k, name, f=0, mode="gray", tag="QA"):
        smoke = name == "Motion"
        preset = "smoke" if smoke else "preview"
        src = STAGE / (k + name) / "chikan" / f"{tag}_{mode}_{preset}_{f:04d}.png"
        rec = json.loads(src.with_suffix(".json").read_text())
        assert sha(src) == rec["sha256"] and rec["seconds"] > 0
        p = rec["params"]
        assert (
            p["manifest"] == scenes[k]["manifest"]
            and p["blender"] == "4.3.2"
            and p["engine"] == "Cycles CPU"
        )
        assert (
            p["region"] == "chikan" and p["frame"] == f and p["mode"] == mode and p["shot"] == tag
        )
        assert p["spp"] == (4 if smoke else 16) and p["seed"] == 1932
        key = str(src.relative_to(STAGE))
        im = Image.open(src).convert("RGB")
        assert im.size == ((320, 180) if smoke else (960, 540))
        frames[key] = rec
        return im, key

    def record(file, keys):
        p = OUT / file
        assert p.stat().st_size <= 400000
        gallery[file] = {"sha256": sha(p), "bytes": p.stat().st_size, "frames": keys}

    def plate(name, *images):
        board = Image.new("RGB", (960, sum(i.height for i, k in images)))
        y = 0
        for im, k in images:
            board.paste(im, (0, y))
            y += im.height
        if len(images) > 1:
            params = [frames[k]["params"] for im, k in images]
            for field in (
                "camera",
                "rotation_xyz_rad",
                "lens_mm",
                "shift_y",
                "ortho_width_m",
                "mode",
                "frame",
            ):
                assert all(p[field] == params[0][field] for p in params)
        save(board, "Trial_" + name, OUT)
        record("Trial_" + name + ".jpg", [k for im, k in images])

    for name, mode in [("City", "gray"), ("Pair", "trial")]:
        plate(name, read("C", name, mode=mode), read("A", name, mode=mode))
    for name in ("Panorama", "Street", "Pier4", "Pier5", "Lane"):
        plate(name, read("A", name, mode="trial"))
    for name in ("Plan", "Section"):
        im, key = read("A", name, mode="gray" if name == "Section" else "evidence")
        plate(name, (ruler(im, name, frames[key]["params"]), key))
    for a, b, code in [("C", "A", "Align"), ("CH", "AH", "Tree")]:
        plate(code, read(a, "Align", 575, "gray", "S05"), read(b, "Align", 575, "gray", "S05"))
    for label, name, f, mode, tag in [
        ("Entry", "Align", 575, "evidence", "S05"),
        ("Down", "Down", 336, "gray", "S06"),
        ("Hold", "Hold", 623, "gray", "S07"),
        ("Grade", "Hold", 623, "evidence", "S07"),
    ]:
        plate(label, read("A", name, f, mode, tag))
    imgs, keys = zip(*(read("A", "Motion", n, "gray", "S07") for n in range(432, 504, 3)))
    assert len({i.tobytes() for i in imgs}) == 24
    motion(imgs, OUT / "Trial_Motion.gif")
    record("Trial_Motion.gif", keys)
    assert len(frames) == 43 and len(gallery) == 16
    assert set(gallery) == {p.name for p in OUT.iterdir()}
    peak = max(
        int(l.split()[-1])
        for file in STAGE.glob("*.log")
        for l in file.read_text().splitlines()
        if l.startswith("RSS_KIB ")
    )
    data = {
        "scenes": scenes,
        "bounces": [4, 2, 2, 4],
        "peak_blender_kib": peak,
        "frames": frames,
        "gallery": gallery,
    }
    (ROOT / "docs/T4A_RENDER.json").write_text(json.dumps(data, indent=2) + "\n")


if __name__ == "__main__":
    main()
