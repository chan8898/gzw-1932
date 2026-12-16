"""The data model contains no Blender types or process-global mutable state."""

from dataclasses import dataclass

from .baseline import approved
from .schema import DATA, check_document, load_schema, read_yaml

REGIONS = ("xiying", "xichi_road", "chikan")
FILES = {
    "common": "common",
    "forbidden": "forbidden",
    "sources_index": "sources",
    "shots_1932": "shots",
    "subtitles_zh": "subtitles",
    "grade": "postprocess",
    **{r + "_1932": "region" for r in REGIONS},
}


@dataclass
class Project:
    common: dict
    rules: dict
    sources: dict
    scenes: dict
    film: dict
    subtitles: dict
    layout: dict
    grade: dict

    def objects(self):
        for region, scene in self.scenes.items():
            for obj in scene["objects"]:
                yield region, obj


def load_project(root=DATA):
    validator = load_schema(root)
    docs = {}
    for name, kind in FILES.items():
        path = root / (name + ".yaml")
        doc = read_yaml(path)
        check_document(validator, doc, kind, name)
        if kind == "region" and name != doc["region"] + "_1932":
            raise ValueError(f"{name}: 区域不符")
        docs[name] = doc
    return Project(
        docs["common"],
        docs["forbidden"]["rules"],
        docs["sources_index"]["entries"],
        {r: docs[r + "_1932"] for r in REGIONS},
        docs["shots_1932"],
        docs["subtitles_zh"],
        approved(read_yaml(root / "chikan_d.json")),
        docs["grade"],
    )
