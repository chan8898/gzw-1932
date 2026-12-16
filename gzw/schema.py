"""Reject ambiguous YAML before enforcing the document-specific schema."""

import json
import math
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator

DATA = Path(__file__).resolve().parents[1] / "data"


class UniqueLoader(yaml.CSafeLoader if hasattr(yaml, "CSafeLoader") else yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        result = {}
        for kn, vn in node.value:
            k = self.construct_object(kn, deep=deep)
            if not isinstance(k, str) or k in result:
                raise ValueError(f"{kn.start_mark}: 非字符串键或重复键 {k!r}")
            result[k] = self.construct_object(vn, deep=deep)
        return result


def read_yaml(path):
    with path.open(encoding="utf-8") as stream:
        return yaml.load(stream, Loader=UniqueLoader)


def check_scalars(value, path, seen):
    if isinstance(value, (dict, list)):
        if id(value) in seen:
            raise ValueError(f"{path}: YAML 引用循环")
        seen.add(id(value))
        for k, v in value.items() if isinstance(value, dict) else enumerate(value):
            check_scalars(v, f"{path}.{k}", seen)
        seen.remove(id(value))
    elif type(value) not in (str, int, float, bool) or (
        isinstance(value, float) and not math.isfinite(value)
    ):
        raise ValueError(f"{path}: 非法值 {value!r}")


def load_schema(root=DATA):
    schema = json.loads((root / "schema.json").read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema)


def check_document(validator, doc, expected, label):
    check_scalars(doc, label, set())
    if not isinstance(doc, dict) or doc.get("type") != expected:
        raise ValueError(f"{label}: 需要 {expected}")
    for err in validator.descend(doc, validator.schema["$defs"][expected]):
        path = list(err.absolute_path)
        if len(path) >= 2 and path[0] == "objects" and isinstance(path[1], int):
            obj = doc["objects"][path[1]]
            if isinstance(obj, dict) and "id" in obj:
                label += f"/{obj['id']}"
        raise ValueError(f"{label}{err.json_path}: {err.message}")
