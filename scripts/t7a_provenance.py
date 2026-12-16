"""Extract citations. This program neither retrieves nor grants rights in any images."""

import ast
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from gzw.model import load_project


def export():
    p = load_project()
    report = ROOT / "docs/research/广州湾城市风貌复原研究.md"
    lines = report.read_text().splitlines()
    refs = {}
    for k, v in p.sources.items():
        item = v.copy()
        if k.startswith("S-"):
            c = [s.strip() for s in lines[item["line"] - 1].split("|")]
            assert c[1] == k and len(c) in (13, 17)
            visual = len(c) == 17
            item.update(
                name=c[4 if visual else 2],
                date=c[6 if visual else 5],
                citation=c[10 if visual else 8],
                applies_to=c[13 if visual else 10],
                rights_in_report=c[14] if visual else "文献索引，未确认再版许可",
                use="仅索引及研究文字参照，未导入、未再版",
            )
        refs[k] = item
    objects = {}
    for region, o in p.objects():
        objects[region + "/" + o["id"]] = {
            k: o[k]
            for k in (
                "name_hist",
                "evidence",
                "sources",
                "uncertain_params",
                "year_range",
            )
        }
    tree = ast.parse((ROOT / "gzw_bl/surfaces.py").read_text())
    finishes = next(
        ast.literal_eval(n.value)
        for n in tree.body
        if isinstance(n, ast.Assign) and n.targets[0].id == "FINISH"
    )
    return {
        "report": str(report.relative_to(ROOT)),
        "report_sha256": hashlib.sha256(report.read_bytes()).hexdigest(),
        "notice": "status 与 assessment 按来源索引照录，只反映原研究查阅状态。没有取得新图版、可用于配准的控制点或可再授权的外部资产。不得依据目录提升评级。",
        "image_access": "本云机 /opt/gzw_refs 缺失。按安装清单重复 HEAD 请求五份对照图，代理 CONNECT 403，原站状态未知。S-P08 受版权保护，不下载。",
        "external_media": [],
        "assets": "项目内程序化几何、着色器和叶片纹理。无异地或外部拼贴。D 的位置与巷道拓扑仍 U。",
        "shots": {
            "S01a": ["V15", "S-P01", "S-D10", "S-M04", "S-M05"],
            "S02": [
                "V04",
                "E08",
                "E09",
                "S-A01",
                "S-P02",
                "S-P07",
                "E21",
                "E25",
                "E28",
            ],
            "S05": ["V08", "V09", "R05", "E17", "S-P08", "E24", "E29"],
            "S07": ["V10", "E13", "E14", "E15", "S-P04", "E28", "E29"],
        },
        "sources": refs,
        "objects": objects,
        "vehicle_types": p.common["vehicles"],
        "finish_fields": [
            "linear_rgb",
            "roughness_center",
            "procedural_frequency",
            "nominal_bump_m",
        ],
        "finish_calibration": "U，色相、磨耗、接缝、光泽及所有微观尺度均属工程近似。木纹还经各向异性缩放，水面使用双层波法线。",
        "finishes": finishes,
    }


if __name__ == "__main__":
    data = export()
    assert all(k in data["sources"] for refs in data["shots"].values() for k in refs)
    (ROOT / "docs/T7A_ASSET_PROVENANCE.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    )
