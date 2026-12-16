"""Engineering evidence only. A successful check never authorizes or grades a shot."""

from collections import Counter

FOCUS = {
    "xiying": {
        "B01",
        "B02",
        "B03",
        "B05",
        "B06",
        "T_xy",
        "T_B01",
        "steamer_1",
        "vendors",
        "skiffs",
        "junk_1",
        "junk_2",
        "people_xy",
        "rick_xy",
    },
    "chikan": {
        "SH",
        "Q_e",
        "Q_w",
        "B08",
        "T_ck",
        "people_ck",
        "ck_rickshaw",
        "ck_handcart",
        "B_sqa",
    },
    "xichi_road": {"bus", "ox", "rural_banyan", "rural_shrub"},
}
LOCKED = (
    "source_id",
    "form",
    "location_grade",
    "sources",
    "shot",
    "role",
    "route",
    "mode",
    "detail",
    "person_h",
)
TARGETS = {"S01a": "xiying", "S02": "xiying", "S05": "chikan", "S07": "chikan"}
SCORES = (25, 20, 15, 15, 15, 10)


def scope(shot, device, task):
    if shot not in TARGETS or device != "CPU" or task not in ("plates", "motion"):
        raise ValueError("T7A scope")


def inventory(old, new):
    for field in ("region", "blender", "year", "data_hash", "seed"):
        if old[field] != new[field]:
            raise ValueError("changed " + field)
    if new["year"] != 1932 or new["blender"] != "4.3.2":
        raise ValueError("wrong year or Blender")

    def items(data):
        by_id = {o["id"]: o for o in data["objects"]}
        if len(by_id) != len(data["objects"]):
            raise ValueError("duplicate object")
        return by_id

    a, b = items(old), items(new)
    region = new["region"]
    extra = {"Ox.iron"} if region == "xichi_road" else set()
    if a.keys() - b.keys() or b.keys() - a.keys() != extra:
        raise ValueError("inventory changed")
    if extra:
        anchor = b["Ox.iron"]["properties"]
        if any(anchor.get(k) != a["Ox.bark"]["properties"].get(k) for k in LOCKED):
            raise ValueError("unapproved ox hardware")
    changed = Counter()
    for name, left in a.items():
        right = b[name]
        if left["type"] != right["type"]:
            raise ValueError(name)
        for k in LOCKED:
            if left["properties"].get(k) != right["properties"].get(k):
                raise ValueError(name + " " + k)
        if left["type"] == "MESH":
            if right["triangles"] <= 0:
                raise ValueError("empty geometry " + name)
            if left["geometry"] != right["geometry"]:
                changed[left["properties"]["source_id"]] += 1
    missing = FOCUS[region] - changed.keys()
    if missing:
        raise ValueError("unchanged geometry " + str(sorted(missing)))
    return {
        "retained": len(a),
        "additional": sorted(extra),
        "changed_meshes_by_source": dict(changed),
    }


def surface(key, links):
    # Necessary graph structure only. The reviewer must still reject plastic appearance.
    required = {"Base Color", "Roughness", "Normal"}
    if not required.issubset(links):
        raise ValueError("flat surface " + key)


def continuity(expected, observations):
    """Exact visible component identity and effective shader, for every sampled instant."""
    if not expected or expected.keys() != observations.keys():
        raise ValueError("incomplete sample set")
    for frame, trusted in expected.items():
        if not trusted or trusted != observations[frame]:
            raise ValueError(f"geometry, visibility or shader drift at {frame}")


def editorial(vetoes, marks, reasons):
    """Reject incomplete review notes or any veto. Never generates a score."""
    if len(vetoes) != 10 or any(v is not False for v in vetoes):
        raise ValueError("visual veto or pending")
    if (
        len(marks) != 6
        or len(reasons) != 6
        or not all(str(x or "").strip() for x in reasons)
    ):
        raise ValueError("incomplete review")
    if (
        any(type(x) is not int or not 0.8 * m <= x <= m for x, m in zip(marks, SCORES))
        or sum(marks) < 90
    ):
        raise ValueError("below threshold")
    return "requires owner confirmation"
