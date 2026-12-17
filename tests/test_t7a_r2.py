"""Adversarial intake tests. Fixtures cannot sign off an asset, render or human review."""

import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo

import pytest

from gzw import r2_intake as r

ROOT = Path(__file__).resolve().parents[1]
KEY = "a" * 64


@pytest.mark.parametrize(
    "case", ["T01", "P02", "P03", "P04", "P05", "P06", "P07", "resume", "multi"]
)
def test_preflight(case):
    head = "b" * 40 if case == "resume" else r.START
    remote = {r.BRANCH: head, "main": r.BASE}

    def entry(name):
        return {"repo": {"full_name": r.REPO}, "ref": name, "sha": remote[name]}

    pr = {
        "state": "open",
        "draft": True,
        "merged": False,
        "head": entry(r.BRANCH),
        "base": entry("main"),
    }
    if case == "P02":
        pr["state"] = "closed"
    if case in ("P03", "multi"):
        pr["draft"] = False
    if case == "P04":
        pr["head"]["sha"] = "b" * 40
    if case in ("P05", "multi"):
        remote["main"] = head
    problems = r.preflight(
        pr, remote, (r.BRANCH, head), case in ("P06", "multi"), case != "P07", head
    )
    assert len(problems) == (
        0 if case in ("T01", "resume") else 3 if case == "multi" else 1
    )


@pytest.mark.parametrize(
    "case,action,expected",
    [
        ("T02", "sample", "DENY"),
        ("T03", "expand", "DENY"),
        ("T04", "expand", "ALLOW"),
        ("T05", "expand", "DENY"),
        ("T06", "expand", "DENY"),
        ("T07", "merge", "DENY"),
        ("T08", "T7B", "DENY"),
        ("T09", "production", "DENY"),
        ("T10", "release", "DENY"),
        ("T11", "paid_gpu", "DENY"),
        ("T12", "other", "DENY"),
        ("S01", "sample", "DENY"),
        ("B07", "sample", "WAIT_REFERENCE"),
        ("S02", "production", "DENY"),
        ("A01", "network_bypass", "DENY"),
        ("A02", "paid_asset", "DENY"),
        ("B08", "static", "WAIT_REFERENCE"),
        ("B29", "sequence", "WAIT_STILL"),
        ("B03", "sample", "BLOCKED_INPUT"),
        ("B35", "production", "DENY"),
        ("challenge", "challenge", "WAIT_STILL"),
    ],
)
def test_scope(case, action, expected):
    assert (
        r.stage(
            action,
            "S02" if action == "expand" or case == "S01" else "S05",
            decision=case != "T02",
            reference=case not in ("B07", "B08"),
            assets=case != "B03",
            still=case not in ("B29", "challenge"),
            candidate=KEY,
            accepted=None if case == "T06" else "b" * 64 if case == "T05" else KEY,
            expansion=None if case == "T03" else KEY,
        )
        == expected
    )


@pytest.mark.parametrize(
    "name",
    [
        "../t.png",
        "C:/t.png",
        "/t.png",
        "t.py",
        "x.blend",
        "t\\a.png",
        "link.png",
        "huge.png",
        "dup.png",
    ],
)
def test_A03(tmp_path, name):
    path = tmp_path / "in.zip"
    with ZipFile(path, "w") as z:
        info = ZipInfo(name)
        if name == "link.png":
            info.external_attr = 0o120777 << 16
        z.writestr(info, b"abc")
        if name == "dup.png":
            z.writestr("DUP.png", b"x")
    with pytest.raises(ValueError):
        r.inspect_zip(path, r.sha(path), 2 if name == "huge.png" else 20)


@pytest.mark.parametrize(
    "case",
    [
        "A04",
        "A05",
        "A06",
        "A07",
        "A08",
        "A10",
        "B04",
        "B05",
        "B06",
        "B09",
        "symlink",
        "scope",
        "grade",
        "cast",
        "reuse",
    ],
)
def test_cache(tmp_path, case):
    # Tiny inert bytes, not a license, model or statement of actual import.
    keys = [
        "author",
        "official_page",
        "download_source",
        "acquired",
        "version",
        "license_id",
        "license_url",
        "obligations",
        "format",
        "dimensions",
        "units_axes",
        "adaptation",
        "history",
        "rebuild",
        "source_to_derivative",
    ]
    item = dict.fromkeys(keys, "fixture")
    item.update(
        status="approved_for_import",
        modify=True,
        redistribute_original=True,
        redistribute_derivative=True,
        obligations_met=True,
        grade="U",
        use="S05",
    )
    for field in ("original", "license", "derivative"):
        path = tmp_path / field
        path.write_text(field)
        h = r.sha(path)
        path.rename(tmp_path / h)
        item[field + "_sha256"] = h
        item[field + "_bytes"] = len(field)
    assets = [
        dict(
            item,
            asset_id=k,
            category=k,
            scene_object_ids=sorted(r.CAST) if k == "body" else ["fixture"],
        )
        for k in r.CATEGORIES
    ]
    lock = {"base": r.START, "shot": "S05", "assets": assets}
    assert r.intake(lock, tmp_path) == []
    original = tmp_path / item["original_sha256"]
    if case in ("A04", "B06", "symlink"):
        if case == "symlink":
            original.rename(tmp_path / "other")
            original.symlink_to(tmp_path / "other")
        else:
            original.unlink()
    if case == "A05":
        assets[0]["license_url"] = None
    if case == "B04":
        assets[0]["license_id"] = ""
    if case == "A06":
        assets[0]["redistribute_original"] = False
    if case == "A07":
        assets[0]["obligations_met"] = False
    if case == "A08":
        original.write_text("tampered")
    if case == "A10":
        assets[0]["source_to_derivative"] = None
    if case == "B05":
        assets[0]["original_sha256"] = ""
    if case == "B09":
        del assets[1:]
    if case == "scope":
        lock["shot"] = "S02"
    if case == "grade":
        assets[0]["grade"] = "A"
    if case == "cast":
        assets[-1]["scene_object_ids"] = ["S07.actor1"]
    if case == "reuse":
        assets.append(assets[0])
    assert r.intake(lock, tmp_path)


@pytest.mark.parametrize(
    "case,n",
    [
        ("B11", 19),
        ("B12", 80),
        ("B13", 79.999999),
        ("B14", 102),
        ("B15", None),
        ("B16", float("nan")),
        ("negative", -1),
        ("infinite", float("inf")),
    ],
)
def test_surface(case, n):
    assert r.coverage(100, n) == (case == "B12")
    assert not r.coverage(0, n)


@pytest.mark.parametrize(
    "case",
    [f"F{i:02}" for i in range(1, 13)]
    + ["M01", "M02", "M03", "M04", "M05", "M06", "old_lock"],
)
def test_receipts(case):
    segment = "preview" if case == "M01" else "hd"
    a, b, w, h, n = r.SEGMENTS[segment]
    rows = [
        {
            "source": i,
            "receipt": f"render-{i}",
            "candidate": KEY,
            "quality": [w, h, n],
            "fps": 24,
            "method": "cycles_cpu",
            "pts_s": (i - a) / 24,
            "source_hash": KEY,
            "observed_source": KEY,
            "decoded_hash": "b" * 64,
            "observed_decode": "b" * 64,
        }
        for i in range(a, b)
    ]
    r.motion(segment, rows, KEY)
    if case in ("F01", "M06"):
        return
    if case in ("F02", "M01", "M02"):
        del rows[5]
    if case == "F03":
        rows[5]["source"] = a
    if case == "F04":
        rows.reverse()
    if case in ("F05", "old_lock"):
        rows[5]["candidate"] = "c" * 64
    if case == "F06":
        rows[5]["quality"] = [960, 540, 16]
    if case in ("F07", "M04"):
        rows[5]["method"] = "interpolated"
    if case == "F08":
        rows[5]["receipt"] = rows[0]["receipt"]
    if case == "F09":
        rows[5]["source_hash"] = "d" * 64
    if case == "F10":
        rows[5]["observed_decode"] = None
    if case in ("F11", "M05"):
        rows[5]["pts_s"] += 1 / 24
    if case == "F12":
        rows.append(rows[-1])
    if case == "M03":
        rows[5]["fps"] = 12
    with pytest.raises(ValueError):
        r.motion(segment, rows, KEY)


@pytest.mark.parametrize(
    "case", ["E03", "E04", "E05", "E06", "E07", "E08", "E09", "E10", "GB", "multi"]
)
def test_resource(case):
    errors = r.resources(
        8 * 1024**3 + (case == "E04")
        if case in ("E03", "E04")
        else 0
        if case == "multi"
        else 8000000000,
        20000001 if case in ("E05", "multi") else 20000000,
        float("nan")
        if case == "E06"
        else 0
        if case == "E08"
        else 121
        if case in ("E10", "multi")
        else 120,
        case != "E07",
    )
    # Do not silently convert the synthetic 8 GiB example into a looser real threshold.
    if case in ("E03", "E04"):
        assert errors == ["memory"]
    if case == "E05":
        assert errors == ["triangles"]
    if case in ("E06", "E07", "E08"):
        assert errors == ["BLOCKED/BENCH"]
    if case in ("E09", "GB"):
        assert not errors
    if case == "E10":
        assert errors == ["FAIL/PERFORMANCE"]
    if case == "multi":
        assert len(errors) == 3


@pytest.mark.parametrize(
    "case",
    [
        "Q01",
        "Q02",
        "Q03",
        "Q04",
        "Q05",
        "Q06",
        "Q07",
        "Q10",
        "B25",
        "B26",
        "B27",
        "B28",
    ],
)
def test_review(case):
    marks = [23, 18, 14, 13, 13, 9]
    veto = [False] * 10
    total = 90
    if case in ("B25", "Q10"):
        marks = [24, 19, 14, 14, 14, 10]
        total = 95
        veto[1] = True
    if case in ("Q01", "B26"):
        marks[0] -= 1
        total -= 1
    if case in ("Q02", "B28"):
        marks[0] = 19
        marks[1:3] = [20, 15]
        marks[-1] = 10
    if case == "Q04":
        marks[0] = 26
        total += 3
    if case == "Q05":
        marks.pop()
    if case == "Q06":
        marks[0] = float("nan")
    if case == "B27":
        total += 1
    if case in ("Q03", "Q07"):
        assert (
            r.review(veto, marks, ["fixture"] * 6, total)
            == "requires owner confirmation"
        )
    else:
        with pytest.raises(ValueError):
            r.review(veto, marks, ["fixture"] * 6, total)


def test_missing_body_mapping(tmp_path):
    # Even a complete list of categories must not let seven inhabitants stand for eight.
    lock = json.loads((ROOT / "docs/T7A_R2_ASSET_LOCK.json").read_text())
    for x in lock["assets"]:
        if x["category"] == "body":
            x.update(status="approved_for_import", scene_object_ids=sorted(r.CAST)[:-1])
    assert "unmapped S05.actor7" in r.intake(lock, tmp_path)


def test_frozen_checkout():
    from scripts.t7a_r2_check import scan

    issues = scan(ROOT)
    assert not [s for s in issues if s.startswith(("absent ", "drift ", "protection"))]
    assert all("missing " + k in issues for k in r.CATEGORIES)


def test_survey():
    d = json.loads((ROOT / "docs/T7A_R2_R1_SURVEY.json").read_text())
    assert set(d["rigs"]) == r.CAST
    trace = d["frame_y_in_frustum_origin_distance_m"]
    assert [x[0] for x in trace] == list(range(576))
    assert d["pressure"] == [496, 394, 542]
    assert set(map(int, d["views"])) == {0, 288, 575, *d["pressure"]}
    for sample in d["views"].values():
        assert (
            sum(sample["objects"].values())
            == sum(sample["materials"].values())
            == 96 * 54
        )
    assert d["views"]["575"]["materials"]["trial.lime"] > 0


def test_frozen_mutations(tmp_path):
    """S03, H01–03, E02: mutate only fixture bytes while retaining the signed-off map."""
    from shutil import copyfile

    from scripts.t7a_r2_check import scan

    (tmp_path / "docs").mkdir()
    for name in ["T7A_R2_PROTECTED_FILES.json", "T7A_R2_ASSET_LOCK.json"]:
        copyfile(ROOT / "docs" / name, tmp_path / "docs" / name)
    cases = {
        "S03": "data/subtitles_zh.yaml",
        "H01": "docs/research/广州湾城市风貌复原研究.md",
        "H02": "data/chikan_d.json",
        "H03": "previews/T7A/S05_raw.jpg",
        "E02": "tests/test_t7a.py",
    }
    for name in cases.values():
        path = tmp_path / name
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_bytes((ROOT / name).read_bytes() + b"!")
    issues = scan(tmp_path)
    for key, name in cases.items():
        assert "drift " + name in issues, key


def test_replay_camera_V03():
    d = json.loads((ROOT / "docs/T7A_RENDER.json").read_text())["shots"]["S05"]
    fields = [
        "camera",
        "rotation_xyz_rad",
        "lens_mm",
        "exposure",
        "look",
        "shift_y",
        "focus",
        "fstop",
        "frame",
        "spp",
        "size",
    ]

    def same(a, b):
        return all(a[k] == b[k] for k in fields)

    original = d["baseline"]["params"]
    raw = d["raw"]["params"]
    assert same(original, raw)
    for key in fields:
        assert not same(original, {**raw, key: None}), key
