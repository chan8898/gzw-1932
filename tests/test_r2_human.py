"""S05 P1 tests with no implicit network requests or real subject data."""

import json
from pathlib import Path

import numpy as np
import pytest

from gzw import r2_human as mh
from gzw.r2_intake import CAST, sha
from scripts.t7a_r2_body_setup import NoRedirect, store

ROOT = Path(__file__).resolve().parents[1]


def test_isolated_lock():
    lock = json.loads((ROOT / "docs/T7A_R2_BODY_LOCK.json").read_text())
    assert lock["approved_for_street"] is False and lock["visual_candidate"] is None
    d = lock["derivation"]
    assert (
        d["controller_ids"] == sorted(CAST)
        and not d["production_bindings"]
        and not d["rendered_frames"]
    )
    assert d["sha256"] == mh.DERIVATIVE
    assert d["code"] == {k: sha(ROOT / k) for k in d["code"]}
    assert len(lock["assets"]) == len(mh.INPUTS)
    for row in lock["assets"]:
        k = row["asset_id"].removeprefix("MakeHuman/")
        assert row["version"] == mh.UPSTREAM
        assert (row["original_bytes"], row["original_sha256"]) == mh.INPUTS[k]
        assert (
            row["download_source"]
            == f"https://raw.githubusercontent.com/{mh.REPO}/{mh.UPSTREAM}/{k}"
        )


@pytest.mark.parametrize("name", mh.INPUTS)
def test_same_length_corruption(name):
    with pytest.raises(ValueError, match="Unverified"):
        mh.verify(name, b"?" * mh.INPUTS[name][0])


def test_missing_bytes_and_symlink(tmp_path):
    with pytest.raises(ValueError):
        mh.inputs(tmp_path)
    target = tmp_path / "plain"
    target.write_bytes(b"0" * mh.INPUTS["LICENSE.md"][0])
    (tmp_path / mh.INPUTS["LICENSE.md"][1]).symlink_to(target)
    with pytest.raises(ValueError):
        mh.inputs(tmp_path)
    with pytest.raises(ValueError):
        store(tmp_path, mh.INPUTS["LICENSE.md"][1], target.read_bytes())


def test_no_unreviewed_redirect():
    with pytest.raises(ValueError):
        NoRedirect().redirect_request(None, None, 302, None, None, None)


@pytest.mark.parametrize(
    "payload",
    [
        "mtllib external.mtl",
        "call unsafe.obj",
        "csh anything",
        "v 1 1 1",
        "g body\nf 1/1 1/1 1/1",
    ],
)
def test_obj_rejects(payload):
    with pytest.raises(ValueError):
        mh.parse(payload)


@pytest.mark.parametrize(
    "key,dst",
    [
        ("upperleg01.L", "hip-1"),
        ("toe1-1.R", "foot1"),
        ("lowerarm02.L", "elbow-1"),
        ("finger1-3.R", "elbow1"),
    ],
)
def test_anchors(key, dst):
    assert mh.bone(key) == dst


def test_swing():
    points = np.array([[0.0, 0.0, 0.0], [1.0, 0.0, 0.0], [0.5, 1.0, 0.0]])
    dst = np.array([0.0, 0.0, 1.0])
    tip = np.array([0.0, 0.0, -1.0])
    out = mh.align(points, points[0], points[1], dst, tip)
    np.testing.assert_allclose(out, [dst, tip, [0, 1, 0]], atol=1e-10)


@pytest.mark.parametrize("w", [float("nan"), -1, 1.1, 0.5])
def test_invalid_or_incomplete_weights(w):
    with pytest.raises(ValueError):
        mh.weights({"head": [(0, w)]})
