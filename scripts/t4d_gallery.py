"""Compose measured D plates from checked PNGs. Text stays outside the shot."""

import csv
import json
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

from contact_sheet import save
from PIL import Image, ImageDraw, ImageFont
from t3_gallery import sha
from t3_sampan_gallery import motion

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from gzw.chikan import MOUTHS
from gzw.chikan_d import stations

OUT = ROOT / "previews/T4D"
STAGE = ROOT / "out/T4D"
BG = "#112332"
TEAL = "#52ebce"
GOLD = "#ffbd57"
WHITE = "#ecf2f7"


@lru_cache
def font(size):
    file, index = subprocess.check_output(
        ["fc-match", "-f", "%{file}\\n%{index}", "Noto Sans CJK SC"], text=True
    ).splitlines()
    return ImageFont.truetype(file, size, index=int(index))


def label(board, x, y, caption, size=25, color=WHITE, anchor="mm"):
    ImageDraw.Draw(board).text(
        (x, y), caption, font=font(size), fill=color, anchor=anchor
    )


def scale(im, rows, plan):
    if plan:
        im = im.transpose(Image.Transpose.ROTATE_180)
    board = Image.new("RGB", (960, 694), BG)
    board.paste(im)
    draw = ImageDraw.Draw(board)
    for key, side, color in [("SH.-1.28", -1, TEAL), ("SH.1.29", 1, GOLD)]:
        r = rows[key]
        assert float(r["D_y"]) < 8.24 < float(r["D_y"]) + float(r["width"])
        x = round(480 + 30 * (float(r["D_x"]) + 42.25))
        end = x + side * round(30 * float(r["depth"]))
        assert 0 < x < 960 and 0 < end < 960 and abs(x - end) == 360
        draw.line((x, 569, end, 569), color, 4)
        for u in [x, end]:
            draw.line((u, 558, u, 580), color, 3)
        label(
            board,
            (x + end) // 2,
            608,
            ("西 28" if side < 0 else "东 29") + "   ·   12.00 m",
            27,
            color,
        )
    label(
        board,
        480,
        658,
        "D   /   Y = 8.24 m     墙身进深，不含挑檐     30 px/m     落位 U",
        23,
    )
    return board


def network(im, plan):
    # Local camera +X points north. Rotate so north is up. Overlay XY positions
    # on the registered render plane (0.001 rad tilt, <0.1 px relief error).
    im = im.transpose(Image.Transpose.ROTATE_90)
    board = Image.new("RGB", (824, 1164), BG)
    board.paste(im, (105, 104))
    label(board, 36, 35, "D    六条直巷与四处支接", 30, WHITE, "lm")
    label(board, 36, 78, "大通街", 21, TEAL, "lm")
    label(board, 330, 78, "北 ↑", 22)
    label(board, 604, 78, "海边街", 21, WHITE, "rm")
    label(board, 733, 78, "Y / m", 20)
    draw = ImageDraw.Draw(board)

    def xy(x, y):
        return (round(375 + (x + 27) * 960 / 218), round(584 - (y + 20) * 960 / 218))

    def line(pts, c):
        draw.line(pts, "#0b1b24", 6, joint="curve")
        draw.line(pts, c, 3, joint="curve")

    line(
        [
            xy((a + b) / 2 - plan["shift"], i / 2 - 120)
            for i, (a, b) in enumerate(stations())
        ],
        TEAL,
    )
    line([xy(-2, -120), xy(-2, 80)], WHITE)
    for i, j in plan["links"]:
        line([xy(-25.85, MOUTHS[j]), xy(-25.85, MOUTHS[i]), xy(-4, MOUTHS[i])], GOLD)
    for i, y in enumerate(MOUTHS):
        direct = i in plan["direct"]
        c = TEAL if direct else GOLD
        _, v = xy(-4, y)
        if direct:
            a, b = stations()[int((y + 120) * 2)]
            line([xy((a + b) / 2 - plan["shift"], y), xy(-4, y)], c)
        for x in (-24.5, -4):
            u, _ = xy(x, y)
            draw.ellipse((u - 5, v - 5, u + 5, v + 5), fill=c, outline=BG, width=2)
        label(board, 734, v, f"{y:+g}", 22, c)
        label(
            board,
            53,
            v,
            {-46: "P05", 0: "P04"}.get(y, "直达" if direct else "支接"),
            20,
            c,
        )
    label(board, 202, 1098, "●   直达巷道", 24, TEAL)
    label(board, 593, 1098, "●   沿坎共用支巷", 24, GOLD)
    label(board, 412, 1138, "工程叠线仅示通达关系   /   位置与连接均为 U", 21)
    return board


def main(quick=False):
    OUT.mkdir(exist_ok=True, parents=True)
    info = json.loads((ROOT / "build/T4D/chikan_manifest.json").read_text())
    plan = json.loads((STAGE / "solution.json").read_text())["top"]
    old = json.loads((ROOT / "docs/T4A_RENDER.json").read_text())
    frames = {}
    gallery = {}

    def load(stage, case, tag, mode, n=0, preset="preview"):
        file = (
            ROOT / "out" / stage / case / "chikan" / f"{tag}_{mode}_{preset}_{n:04}.png"
        )
        r = json.loads(file.with_suffix(".json").read_text())
        p = r["params"]
        assert r["seconds"] > 0 and sha(file) == r["sha256"] and p["frame"] == n
        assert (
            p["engine"] == "Cycles CPU"
            and p["blender"] == "4.3.2"
            and p["seed"] == 1932
        )
        assert p["spp"] == (4 if preset == "smoke" else 16)
        assert p["mode"] == mode and p["shot"] == tag and p["preset"] == preset
        if stage == "T4D":
            assert p["manifest"] == info["hash"]
        else:
            assert r == old["frames"][str(file.relative_to(ROOT / "out/T4A"))]
        im = Image.open(file).convert("RGB")
        assert im.size == tuple(p["size"])
        key = str(file.relative_to(ROOT / "out"))
        frames[key] = r
        return im, key

    def record(name, keys, notes=""):
        path = OUT / name
        assert path.stat().st_size <= 400000
        gallery[name] = {
            "frames": keys,
            "bytes": path.stat().st_size,
            "sha256": sha(path),
            "post": notes,
        }

    def plate(name, im, keys, notes=""):
        save(im, "D_" + name, OUT)
        record("D_" + name + ".jpg", keys, notes)

    board = Image.new("RGB", (960, 1812), BG)
    stack = []
    for i, (stage, case, title) in enumerate(
        [
            ("T4A", "CPair", "C    正式冻结   /   东侧为待核体块"),
            ("T4A", "APair", "A    上轮试验   /   越段 6 栋"),
            ("T4D", "Pair", "D    隔离候选   /   84 栋均在段内"),
        ]
    ):
        im, key = load(stage, case, "QA", "trial")
        stack.append(key)
        label(board, 30, 604 * i + 32, title, 26, [WHITE, GOLD, TEAL][i], "lm")
        board.paste(im, (0, 604 * i + 64))
    for field in (
        "camera",
        "rotation_xyz_rad",
        "ortho_width_m",
        "shift_y",
        "mode",
        "frame",
    ):
        assert all(
            frames[k]["params"][field] == frames[stack[0]]["params"][field]
            for k in stack
        )
    plate("Compare", board, stack, "C / A / D same view, exterior captions")
    with (STAGE / "lots.csv").open() as f:
        rows = {r["id"]: r for r in csv.DictReader(f)}
    for case, mode in [
        ("Plan", "trial"),
        ("Cut", "gray"),
        ("Network", "gray"),
        ("District", "trial"),
    ]:
        im, key = load("T4D", case, "QA", mode)
        post = ""
        if case in ("Plan", "Cut"):
            assert frames[key]["params"]["ortho_width_m"] == 32
            im = scale(im, rows, case == "Plan")
            post = (
                "30 px/m, rotate plan 180"
                if case == "Plan"
                else "30 px/m, clip 949.85 to 953.55"
            )
        if case == "Network":
            im = network(im, plan)
            post = "rotate 90 CCW, route centerlines and landing endpoints"
        plate(case, im, [key], post)
    if quick:
        return
    for case, tag, mode, n in [
        ("Street", "S05", "trial", 192),
        ("StreetGrade", "S05", "evidence", 192),
        ("Entry", "S05", "gray", 575),
        ("Down", "S06", "gray", 624),
        ("DownGrade", "S06", "evidence", 624),
        ("Hold", "S07", "gray", 623),
        ("Grade", "S07", "evidence", 623),
    ]:
        im, key = load("T4D", case, tag, mode, n)
        plate(case, im, [key])
    for tag, start in [("S05", 480), ("S06", 672), ("S07", 240)]:
        imgs, keys = zip(
            *(
                load("T4D", "Motion", tag, "gray", f, "smoke")
                for f in range(start, start + 72, 3)
            ),
            strict=True,
        )
        assert len({im.tobytes() for im in imgs}) == 24
        dest = OUT / f"D_{tag}.gif"
        motion([im.resize((256, 144), Image.Resampling.LANCZOS) for im in imgs], dest)
        record(dest.name, keys, "256x144 Lanczos, 8 fps, gray palette, 3000 ms")
    assert set(gallery) == {p.name for p in OUT.iterdir()}
    peak = max(
        int(l.split()[-1])
        for name in ("render", "cut", "evidence")
        for l in (STAGE / (name + ".log")).read_text().splitlines()
        if l.startswith("RSS_KIB")
    )
    assert len(frames) == 86 and len(gallery) == 15
    obj = {
        "D_manifest": info["hash"],
        "objects": len(info["objects"]),
        "triangles": info["triangles"],
        "peak_blender_kib": peak,
        "bounces": [4, 2, 2, 4],
        "frames": frames,
        "gallery": gallery,
    }
    (ROOT / "docs/T4D_RENDER.json").write_text(json.dumps(obj, indent=2) + "\n")


if __name__ == "__main__":
    main("--survey" in sys.argv)
