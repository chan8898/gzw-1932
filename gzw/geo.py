"""Right-handed metres. Local +Y faces north, +X east, +Z up."""

import json
import math
from pathlib import Path


def heading_to_yaw(heading_deg):
    if not math.isfinite(heading_deg):
        raise ValueError("invalid heading")
    return -math.radians(heading_deg % 360)


def offset(x, y, heading_deg, distance):
    yaw = heading_to_yaw(heading_deg)
    return x - distance * math.sin(yaw), y + distance * math.cos(yaw)


def bearing(dx, dy):
    if not (dx or dy) or not all(map(math.isfinite, (dx, dy))):
        raise ValueError("undefined bearing")
    return math.degrees(math.atan2(dx, dy)) % 360


def load_geojson_override(path):
    """Return id -> local metre geometry. Caller must first project and align in GIS."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if (
        not isinstance(data, dict)
        or data.get("type") != "FeatureCollection"
        or not isinstance(data.get("features"), list)
    ):
        raise ValueError("expected FeatureCollection")

    def point(p):
        if (
            not isinstance(p, list)
            or len(p) not in (2, 3)
            or not all(type(v) in (int, float) and math.isfinite(v) for v in p)
        ):
            raise ValueError(f"invalid point {p}")

    result = {}
    for feature in data["features"]:
        if not isinstance(feature, dict) or feature.get("type") != "Feature":
            raise ValueError("expected Feature")
        props = feature.get("properties", {})
        if props is not None and not isinstance(props, dict):
            raise ValueError("invalid properties")
        key = feature.get("id", (props or {}).get("id"))
        if not isinstance(key, str) or not key.strip() or key in result:
            raise ValueError(f"missing or duplicate id {key}")
        g = feature.get("geometry")
        if (
            not isinstance(g, dict)
            or not g.get("type")
            or not isinstance(g.get("coordinates"), list)
        ):
            raise ValueError(f"{key}: missing geometry")
        c = g["coordinates"]
        if g.get("type") == "Point":
            point(c)
        elif g.get("type") == "LineString" and len(c) >= 2:
            for p in c:
                point(p)
        elif g.get("type") == "Polygon" and c:
            for ring in c:
                if not isinstance(ring, list) or len(ring) < 4 or ring[0] != ring[-1]:
                    raise ValueError(f"{key}: invalid polygon ring")
                for p in ring:
                    point(p)
        else:
            raise ValueError(f"{key}: unsupported or empty geometry")
        result[key] = g
    return result
