"""Pinned owner decision. No layout selector or plan search in normal builds."""

import hashlib
import json

PLAN_HASH = "9427cc3d83863ee240d018d686175aee8d2aa8ea1d6be1ceea3c4235261f4040"
PROJECTIONS = {
    "SH.1.02": "pier_U0",
    "SH.1.09": "pier_U2",
    "SH.1.12": "pier_U3",
    "SH.1.37": "pier_U6",
}


def signature(data):
    return hashlib.sha256(
        json.dumps(
            data, sort_keys=True, separators=(",", ":"), allow_nan=False
        ).encode()
    ).hexdigest()


def approved(plan):
    if signature(plan) != PLAN_HASH:
        raise ValueError("T4D 未批准的布局、拓扑、坐标或证据等级")
    return plan


def verify_projections(rows):
    """A matching projection cannot excuse a second defect in the same lot."""
    ids = {
        f"SH.{side}.{i:02}"
        for side in (-1, 1)
        for i in range(44)
        if side < 0 or i not in (16, 17, 26, 27)
    }
    if len(rows) != 84 or {r["id"] for r in rows} != ids:
        raise ValueError("T4D incomplete inventory")
    for r in rows:
        expected = PROJECTIONS.get(r["id"], "")
        if r["upper_access_overlap"] != expected or r["status"] != (
            "HOLD" if expected else "PASS"
        ):
            raise ValueError(f"T4D unexpected projection or failure {r['id']}")
        if not (
            4 <= r["front_m"] <= 5
            and abs(r["depth_m"] - 12) < 0.0001
            and -120 <= r["south_y"] < r["north_y"] <= 80
            and r["road_or_drain_gap_m"] >= 0
            and (not r["id"].startswith("SH.1.") or r["bank_gap_m"] >= 0)
        ):
            raise ValueError(f"T4D defective lot {r['id']}")


def check_data(project, objects, errors):
    try:
        approved(project.layout)
        road = objects["R05"]
        shops = objects["SH"]
        if (
            road["transform"]["loc"] != [-42.25, -120, 0]
            or road["params"]["centerline"] != [[-42.25, y] for y in (-120, 0, 80)]
            or shops["transform"]["loc"] != [-42.25, 0, 0]
            or any(o["evidence"]["location"] != "U" for o in [shops, road])
            or shops["params"]["depth"] != 12
            or shops["params"]["width_range"] != [4, 5]
        ):
            errors.append("T4D 正式街线、铺屋或推测位置等级不符")
    except (KeyError, ValueError):
        errors.append("T4D 未经批准的布局或缺失参数")


def reviewed_cut(project):
    """Release must not silently revert a camera, overlap or cue."""
    if signature([project.film, project.subtitles]) != (
        "d261a240dc5a5a7ce50e9304418ba9d0754394accefe4948d27ed2629fb78ec4"
    ):
        raise ValueError("T4D 未审核的镜头或字幕变动")
