"""T0 validation of declarations. Never infers measured geometry from placeholder coordinates."""

import argparse
import re
import sys
import unicodedata
from collections import Counter
from datetime import date
from functools import lru_cache
from pathlib import Path

import yaml

from .model import Project, load_project
from .schema import DATA, load_schema
from .sun import solar_position
from .timing import timeline, write_timeline

ORDER = [
    "S00",
    "S01a",
    "S01b",
    "S02",
    "S03a",
    "S03b",
    "S03c",
    "S04a",
    "S04b",
    "S05",
    "S06",
    "S07",
    "S99",
]
ROUTE = ["2D"] + ["xiying"] * 6 + ["xichi_road"] * 2 + ["chikan"] * 3 + ["2D"]
LANDMARKS = {"B01": (11, 12, 15, 16.5), "B02": (8.5, 10, 0, 16.5), "B08": (9, 10, 13, 14.5)}
BUILDINGS = {
    "arcade_barrack",
    "bank",
    "chamber_clocktower",
    "church_gothic",
    "gov_house",
    "kiln",
    "lod1_block",
    "pier_steps",
    "qilou",
    "residence_veranda",
    "shophouse_old",
    "temple",
    "prison",
}
OTHER = {"courtyard", "crowd", "fence", "road", "shore", "terrain", "wall", "water"}
NAMES = [
    "年代",
    "晚建对象",
    "未建港工",
    "外海锚泊",
    "古码头离水",
    "西营限高",
    "赤坎限高",
    "历史铺装",
    "无字无门牌",
    "年代标识",
    "现代物件",
    "植被",
    "改建状态",
    "跨区交通",
    "眼高",
    "白昼",
    "海边街",
    "地方装饰",
    "隔街对望",
    "汽车",
]
PENDING = {
    "H04": "岸线多边形最近距离",
    "H05": "水体、船只与石阶包围盒",
    "H06": "相对地形顶高、尖塔及檐高",
    "H07": "相对地形顶高、钟亭及檐高",
    "H15": "相机全路径对地高度",
    "H19": "实际院墙和退界",
    "H20": "逐帧可见性",
}


def items(value):
    if isinstance(value, dict):
        for k, v in value.items():
            yield k, v
            yield from items(v)
    elif isinstance(value, list):
        for v in value:
            yield from items(v)


def tokens(value):
    if isinstance(value, dict):
        for k, v in value.items():
            if v is not False:
                yield k
            yield from tokens(v)
    elif isinstance(value, list):
        for v in value:
            yield from tokens(v)
    elif isinstance(value, str):
        yield value


@lru_cache(maxsize=64)
def rule_pattern(patterns):
    # Match ASCII codes as components (e.g. building.NANHUA_1), not inside words.
    choices = [
        r"(?<![a-z0-9])" + re.escape(p) + r"(?![a-z0-9])" if p.isascii() else re.escape(p)
        for p in patterns
    ]
    return re.compile("|".join(choices), re.IGNORECASE)


def banned(rules, value, scope, errors):
    words = list(tokens(value))
    for code, patterns in rules.items():
        match = rule_pattern(tuple(patterns)).search
        for word in words:
            if match(word):
                errors.append(f"{code} {scope} 禁用项 {word}")


@lru_cache(maxsize=1)
def gov_house_schema():
    # Reuse the structural constraints for callers editing an already loaded Project.
    schema = load_schema()
    return schema.evolve(schema=schema.schema["$defs"]["govHouse"])


def check_gov_house(p, fail):
    for error in gov_house_schema().iter_errors(p):
        fail("FORM", f"{error.json_path} {error.message}")
    tower = p.get("tower")
    if isinstance(tower, list) and len(tower) == 2 and tower[0] != tower[1]:
        fail("DIM", "钟楼平面须为正方形")


def check_pier(p, fail):
    if (p.get("width"), p.get("length")) != (2.35, 20.5):
        fail("DIM", "石阶宽须为 2.35 m、长须为 20.5 m")
    if not 4.95 <= p.get("drop", 0) <= 5.05 or p.get("steps") != 36:
        fail("DIM", "石阶高差或级数错误")
    # The nominal rise is printed to millimetres in §6.3. Preserve §14's drop tolerance.
    if round(p.get("riser", 0), 3) != round(5 / 36, 3):
        fail("DIM", "石阶标称踢高须约为 0.139 m")
    if p.get("x_range") != [-24.5, -4]:
        fail("DIM", "石阶范围须由街侧 −4 m 延伸至坎顶 −24.5 m")
    if p.get("landings") not in ([1, 1], [1, 2], [2, 2]):
        fail("DIM", "休息平台须为 1–2 个")


def check_quantity(name, value, scope, errors):
    if isinstance(value, list) and len(value) == 2 and value[0] > value[1]:
        errors.append(f"RANGE {scope} {name} 数量区间倒置")


def check_object(region, o, project, shore_x, shots, cars, errors):
    key = o["id"]
    kind = o["kind"]
    p = o["params"]

    def fail(code, msg):
        errors.append(f"{code} {region}/{key} {msg}")

    lo, hi = o["year_range"]
    if not lo <= 1932 <= hi:
        fail("H01", "不含 1932")
    for name in o["uncertain_params"]:
        if name not in p:
            fail("U", f"未声明参数 {name}")
    if any(k in ("text", "house_number") for k, v in items(o)):
        fail("H09", "对象含文字或门牌字段")
    # name_today is a catalogue field, never a street sign.
    banned(project.rules, [key, kind, o["tags"], o["name_hist"], p], key, errors)
    if "东堤" in o["name_today"]:
        fail("H17", "本片不建东堤路")
    if "海边街" in o["name_hist"] and (
        region != "chikan" or (kind == "road" and o["name_today"] != "民主路")
    ):
        fail("H17", "海边街仅限赤坎民主路")
    if key == "R06" and (region != "chikan" or o["name_today"] != "民主路"):
        fail("H17", "R06 身份错置")
    category, _, sub = kind.partition(".")
    common = project.common
    for name in ("count", "landings", "wires", "batten_sails"):
        check_quantity(name, p.get(name), key, errors)
    # Other buildings use a list of storey heights, not a quantity interval.
    if key == "L_xy":
        check_quantity("floors", p.get("floors"), key, errors)
    if category == "vehicle":
        if sub in ("car", "bus", "auto", "automobile"):
            fail("H20", "汽车只允许已登记的 S04a 公共汽车")
        if sub not in common["vehicles"]:
            fail("H11", "未登记载具")
        if sub in ("steamer_anchored", "junk_flatbottom", "sampan") and region != "xiying":
            fail("H05", "主片只在西营安排船只")
        if sub == "steamer_anchored":
            if p.get("flag") or p.get("docked"):
                fail("H04", "轮船无旗且不得靠岸")
            distance = o["transform"]["loc"][0] - shore_x
            if (
                distance < 500
                or p.get("anchored") is not True
                or p.get("distance_to_shore", distance) < 500
            ):
                fail("H04", f"需在外海锚泊，示意离岸 {distance:g} m")
        if sub == "oxcart_highwheel" and key == "ox" and p.get("shots") != ["S04b"]:
            fail("H14", "牛车须连接 S04b")
        if sub == "bus_1930s":
            if region != "xichi_road" or p.get("shots") != ["S04a"]:
                fail("H20", "汽车仅在西赤路 S04a")
            count = p.get("count", 1)
            for shot in p.get("shots", []):
                cars[shot] += max(count) if isinstance(count, list) else count
    elif category == "tree":
        if sub not in common["vegetation"] or (
            sub == "palm" and (region != "xiying" or p.get("courtyard") not in ("B01", "B02"))
        ):
            fail("H12", "树种或位置未获准")
        if not ("height_range" in p or "height" in p):
            fail("DIM", "树木须声明高度或区间")
        if max(p.get("height_range", [0]) + [p.get("height", 0)]) > 16:
            fail("H07" if region == "chikan" else "H06", "树高超过 16 m")
    elif category == "building":
        if sub not in BUILDINGS:
            fail("KIND", "未登记建筑")
        height = max(
            p.get("height", 0), p.get("eaves", 0), p.get("ridge", 0), p.get("spire_top", 0)
        )
        if sub != "pier_steps" and not height:
            fail("DIM", "缺少建筑声明高度")
        if region == "xiying" and key != "B05" and height > 16.5:
            fail("H06", "超过 16.5 m")
        if region == "chikan" and key != "B08" and height > 13:
            fail("H07", "超过 13 m")
        if key in LANDMARKS:
            a, b, c, d = LANDMARKS[key]
            if not (a <= p.get("eaves", -1) <= b and c <= p.get("height", -1) <= d):
                fail("H07" if key == "B08" else "H06", "声明的檐高或顶高越界")
        if sub == "gov_house":
            check_gov_house(p, fail)
        if sub == "kiln" and height > 8:
            fail("DIM", "砖窑含烟囱不超过 8 m")
        if sub == "prison" and (p.get("length"), p.get("arches"), p.get("roof")) != (
            70,
            18,
            "类歇山顶",
        ):
            fail("H13", "监狱须用原貌")
        if sub == "bank" and p.get("arches") != 5:
            fail("DIM", "银行底层须有五券")
        if sub == "bank" and p.get("bullet_holes") is not False:
            fail("H13", "银行不得有弹孔")
        if sub == "pier_steps":
            if p.get("dry") is not True or p.get("water") or p.get("docked"):
                fail("H05", "古码头必须离水")
            if key in ("P04", "P05"):
                check_pier(p, fail)
    elif category == "prop":
        if sub not in common["props"]:
            fail("H11", "未登记道具")
    elif kind not in OTHER:
        fail("KIND", "未登记类别")
    if region == "chikan" and kind == "water":
        fail("H05", "本片赤坎区域不设水体")
    if key == "R05" and (
        not 3 <= p.get("width", 0) <= 5 or any(not 3 <= w <= 5 for w in p.get("width_range", []))
    ):
        fail("DIM", "大通街宽须为 3–5 m")
    if kind == "crowd":
        if set(p.get("roles", [])) - common["people"]["wardrobe"].keys():
            fail("H11", "未知人物类别")
        if ("patrol" in p.get("roles", []) or p.get("patrol")) and region != "xiying":
            fail("H11", "巡警仅限西营")
    for k in ("width_range", "height_range", "x_range", "y_range", "bay_range"):
        if k in p and p[k][0] > p[k][1]:
            fail("RANGE", f"{k} 倒置")
    if "bounds" in p:
        x0, x1, y0, y1 = p["bounds"]
        if x0 >= x1 or y0 >= y1:
            fail("RANGE", "地块范围无效")
    if kind == "road" and len({tuple(pt) for pt in p.get("centerline", [])}) < 2:
        fail("RANGE", "道路中线退化")
    if kind == "road" and not {"centerline", "surface", "width"} <= p.keys():
        fail("H08", "道路参数不完整")
    for shot in [*p.get("shots", []), *p.get("density", {}), *p.get("patrol", {})]:
        if shots.get(shot) != region:
            fail("REF", f"镜头不在所属区域 {shot}")
    for low, high in p.get("density", {}).values():
        if low > high:
            fail("RANGE", "人群范围倒置")


# Only the specified present-day glosses may contain these road names. Never
# discard an entire parenthesis just because some part of it contains 今.
ROAD_GLOSSES = {
    ("S02", 2, 10): "(今海滨大道南×延安路)",
    ("S02", 14, 23): "右:公使署旧址左:延安路1号/",
    ("S07", 2, 12): "(克兰满索路,今民主路)",
}
ADDRESS = re.compile(
    r"(?:门牌(?:号)?[:为]?|路|街|巷|大道)第?[0-9零〇一二三四五六七八九十百千两-]+号"
)


def check_caption(cue, rules, errors):
    shot = cue["shot"]
    caption = re.sub(r"[\s\u200b\ufeff]+", "", unicodedata.normalize("NFKC", cue["text"]))
    gloss = ROAD_GLOSSES.get((shot, cue["start_s"], cue["end_s"]))
    if gloss:
        caption = caption.replace(gloss, "", 1)
    if not caption:
        errors.append(f"DATA {shot} 字幕为空")
    banned(rules, caption, shot, errors)
    if "湛江" in re.sub(r"今(?:广东)?湛江(?!市)", "", caption):
        errors.append(f"H10 {shot} 字幕只可用今地名说明湛江")
    if ADDRESS.search(caption):
        errors.append(f"H09 {shot} 字幕含门牌号")
    for year in re.findall(r"(?<!\d)((?:19|20)\d{2})(?!\d)", caption):
        if int(year) > 1932 or (shot == "S00" and year != "1932"):
            errors.append(f"H01 {shot} 字幕年份与主片冲突 {year}")


def check_shots(project, errors):
    metadata = {k: v for k, v in project.film.items() if k != "shots"}
    if any(name in ("text", "house_number") for name, _ in items(metadata)):
        errors.append("H09 镜头公共参数含文字或门牌")
    shots = project.film["shots"]
    if [s["id"] for s in shots] != ORDER or [s["region"] for s in shots] != ROUTE:
        errors.append("H14 须由西营经西赤路至赤坎，镜头不得缺失、重复或乱序")
    by_id = {s["id"]: s for s in shots}
    for s in shots:
        k = s["id"]
        if not s["daylight"]:
            errors.append(f"H16 {k} 禁止夜景")
        if k not in ("S00", "S99") and any(name == "text" for name, v in items(s)):
            errors.append(f"H09 {k} 禁止画内文字")
        if any(name == "house_number" for name, v in items(s)):
            errors.append(f"H09 {k} 禁止门牌")
        if k not in ("S00", "S99"):
            keys = s.get("camera", {}).get("keys", [])
            if not keys or any(not 0 <= pt["loc"][2] <= 3 for pt in keys):
                errors.append(f"H15 {k} 眼高必须在 0–3 m")
            times = [pt["t"] for pt in keys]
            if (
                not times
                or times[0] != 0
                or times[-1] != s["duration_s"]
                or times != sorted(set(times))
            ):
                errors.append(f"TIME {k} 关键帧未严格有序覆盖全镜头")
        elif "camera" in s:
            errors.append(f"H15 {k} 仅限二维")
        if s["overlap_frames"] and s["transition"] != f"溶接 {s['overlap_frames']} 帧":
            errors.append(f"TIME {k} 转场矛盾")
        if not s["overlap_frames"] and "溶接" in s["transition"]:
            errors.append(f"TIME {k} 溶接无重叠")
        banned(project.rules, [s["content"], s.get("text", ""), s["action"]], k, errors)
        if k != "S04a" and s.get("transport") == "bus":
            errors.append(f"H20 {k} 非汽车镜头")
    for shot, vehicle in [("S04a", "bus"), ("S04b", "ox")]:
        if by_id.get(shot, {}).get("transport") != vehicle:
            errors.append(f"H14 {shot} 缺少跨区交通")
    for cue in project.subtitles["cues"]:
        k = cue["shot"]
        if k not in by_id or not 0 <= cue["start_s"] < cue["end_s"] <= by_id[k]["duration_s"]:
            errors.append(f"TIME {k} 字幕镜头或时段错误")
        check_caption(cue, project.rules, errors)
    last_end = {}
    for cue in project.subtitles["cues"]:
        k = cue["shot"]
        if cue["start_s"] < last_end.get(k, 0):
            errors.append(f"TIME {k} 字幕重叠或顺序错误")
        last_end[k] = cue["end_s"]
    if set(by_id) != {c["shot"] for c in project.subtitles["cues"]}:
        errors.append("REF 镜头与字幕未对应")
    try:
        timeline(shots, project.film["fps"])
    except ValueError as exc:
        errors.append(f"TIME {exc}")


def validate(project: Project, year=1932):
    errors = []
    docs = [project.common, project.film, *project.scenes.values()]
    if year != 1932 or any(d["year"] != 1932 for d in docs):
        errors.append("H01 仅允许主片 1932")
    banned(project.rules, project.common, "common", errors)
    if any(k in ("text", "house_number") for k, v in items(project.common)):
        errors.append("H09 公共模板出现文字或门牌字段")
    check_quantity("patrol_count", project.common["people"]["patrol_count"], "people", errors)
    check_quantity(
        "batten_sails",
        project.common["vehicles"]["junk_flatbottom"]["batten_sails"],
        "junk_flatbottom",
        errors,
    )
    check_shots(project, errors)
    shots = {s["id"]: s["region"] for s in project.film["shots"]}
    rows = [*project.sources.items()]
    rows.extend((o["id"], o) for _, o in project.objects())
    rows.extend((s["id"], s) for s in project.film["shots"])
    for label, row in rows:
        for ref in row.get("sources", []):
            if ref not in project.sources:
                errors.append(f"REF {label} 未登记来源 {ref}")
    objs = {}
    locations = {}
    for region, o in project.objects():
        key = o["id"]
        if key in objs:
            errors.append(f"ID 对象重复 {key}")
        objs[key] = o
        locations[key] = region
    from .baseline import check_data
    check_data(project,objs,errors)
    shore_x = objs.get("shore", {}).get("transform", {}).get("loc", [16])[0]
    required = {
        "B01": "building.gov_house",
        "B02": "building.residence_veranda",
        "B03": "building.arcade_barrack",
        "B05": "building.church_gothic",
        "B06": "building.bank",
        "B08": "building.chamber_clocktower",
        "P04": "building.pier_steps",
        "P05": "building.pier_steps",
        "R02": "road",
        "R06": "road",
        "steamer_1": "vehicle.steamer_anchored",
        "shore": "shore",
    }
    for id, kind in required.items():
        if objs.get(id, {}).get("kind") != kind:
            errors.append(f"KIND {id} 缺失或类别不符")
    for region, ids in {
        "xiying": "shore steamer_1 B01 B01w B02 B02w B03 B05 B06 R01 R02",
        "xichi_road": "R09 bus ox",
        "chikan": "R05 R06 R08 P04 P05 P_others B08",
    }.items():
        for key in ids.split():
            if locations.get(key) != region:
                errors.append(f"REGION {key} 应在 {region}")
    if "P_others" in objs and objs["P_others"]["kind"] != "building.pier_steps":
        errors.append("H05 其余八个码头必须是石阶巷口")
    if "shore" not in objs:
        errors.append("H04 缺少岸线")
    cars = Counter()
    for region, o in project.objects():
        check_object(region, o, project, shore_x, shots, cars, errors)
        for name in ("along", "around", "courtyard", "opposite"):
            v = o["params"].get(name)
            if v and v != "未知" and locations.get(v) != region:
                errors.append(f"REF {o['id']} 未知对象 {v}")
        for name in ("anchors", "exclude", "roads"):
            for ref in o["params"].get(name, []):
                if locations.get(ref) != region:
                    errors.append(f"REF {o['id']} 未知对象 {ref}")
    if objs.get("R09", {}).get("params", {}).get("route_length") != 12000:
        errors.append("H14 西赤路全程须为 12 km")
    if any(n > 1 for n in cars.values()):
        errors.append("H20 单镜头超过一辆汽车")
    if any(
        objs.get(k, {}).get("kind") != v
        for k, v in [
            ("bus", "vehicle.bus_1930s"),
            ("ox", "vehicle.oxcart_highwheel"),
            ("R09", "road"),
        ]
    ):
        errors.append("H14 缺少西赤路或交通工具")
    if (
        "P04" not in objs
        or "P05" not in objs
        or objs.get("P_others", {}).get("params", {}).get("count") != 8
    ):
        errors.append("H05 十处古码头不完整")
    church = objs.get("B05", {}).get("params", {})
    if church.get("spire_top", 0) <= 16.5 or church.get("towers") != 2:
        errors.append("H06 缺少西营制高点")
    if "B08" not in objs:
        errors.append("H07 缺少商会钟亭")
    else:
        tower = objs["B08"]["params"].get("height", 0)
        if any(
            o["params"].get("height", 0) >= tower
            for r, o in project.objects()
            if r == "chikan" and o["kind"].startswith("building.") and o["id"] != "B08"
        ):
            errors.append("H07 商会钟亭应高于其余建筑")
    if not {"B01", "B02", "B01w", "B02w", "R02"} <= objs.keys() or not (
        8 <= objs["R02"]["params"].get("width", 0) <= 10
        and objs["B01"]["transform"]["loc"][1] > 0 > objs["B02"]["transform"]["loc"][1]
        and objs["B01"]["transform"]["heading_deg"] == 180
        and objs["B02"]["transform"]["heading_deg"] == 0
        and objs["B01w"]["transform"]["loc"][1] > 0 > objs["B02w"]["transform"]["loc"][1]
        and all(objs[k]["kind"] == "wall" for k in ["B01w", "B02w"])
    ):
        errors.append("H19 须保留隔街对望、两侧院墙与 8–10 m 横街")
    sun = project.common["sun"]
    for region in ["xiying", "chikan"]:
        h, m = map(int, sun[region].split(":"))
        if (
            solar_position(
                h, m, day=date.fromisoformat(sun["date"]), lat=sun["lat"], lon=sun["lon"]
            )[0]
            <= 0
        ):
            errors.append(f"H16 {region} 非日照时段")
    return errors


def report(project, errors):
    lines = ["# 1932 数据层校验", "", "未运行 Blender 几何、可见性、构图或渲染验收。", ""]
    if errors:
        lines += ["## 错误", *["- " + e for e in errors], ""]
    else:
        lines += ["数据层通过。", ""]
    if not project:
        return "\n".join(lines)
    lines += ["|规则|数据声明|后续实测|", "|---|---|---|"]
    for n, title in enumerate(NAMES, 1):
        code = f"H{n:02}"
        state = (
            "失败"
            if any(e.startswith(code) for e in errors)
            else "通过"
            if not errors
            else "未触发"
        )
        lines.append(f"|{code} {title}|{state}|{PENDING.get(code, '—')}|")
    for r, scene in project.scenes.items():
        lines += ["", f"## {r} · {len(scene['objects'])} 条对象或布置组", ""]
        for field in ["existence", "form", "dims", "location", "color"]:
            counts = Counter(o["evidence"][field] for o in scene["objects"])
            lines.append(f"- {field} " + " / ".join(f"{grade} {counts[grade]}" for grade in "ABCU"))
        lines += ["", "### U 项", ""]
        for o in scene["objects"]:
            u = [k for k, v in o["evidence"].items() if v == "U"] + o["uncertain_params"]
            if u:
                lines.append(f"- {o['id']} · " + "、".join(u))
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--year", type=int, required=True)
    parser.add_argument("--data", type=Path, default=DATA)
    parser.add_argument("--out", type=Path, default=Path("out"))
    args = parser.parse_args()
    project = None
    args.out.mkdir(parents=True, exist_ok=True)
    dest = args.out / "timeline.json"
    try:
        project = load_project(args.data)
        errors = validate(project, args.year)
    except (ValueError, OSError, yaml.YAMLError) as exc:
        errors = [f"DATA {exc}"]
        project = None
    (args.out / "validation_report.md").write_text(report(project, errors), encoding="utf-8")
    if errors:
        dest.unlink(missing_ok=True)
        print(*errors, sep="\n", file=sys.stderr)
        return 1
    data = timeline(project.film["shots"], project.film["fps"])
    write_timeline(data, dest)
    print(
        f"1932 数据校验通过 · H01–H20 · {len(project.sources)} 条来源 · {sum(1 for _ in project.objects())} 条对象/组 · {len(data['shots'])} 镜头 · {len(project.subtitles['cues'])} 字幕 · {data['total_frames']} 帧 / {data['duration_s']} s"
    )
    print("几何、构图与渲染未执行。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
