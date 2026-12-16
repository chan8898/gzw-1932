"""Farm regression cases, including real libx264 encoding and decode failures."""

import subprocess
from copy import deepcopy

import pytest
from PIL import Image

from gzw.farm import digest, plan, read, schedule, select, validate_plan, write
from scripts import farm_assemble as assembly
from scripts import farm_chunk as chunk


def test_full_matrix(original):
    times = {q["id"]: [6, 12, 10] for q in original.film["shots"]}
    hashes = {q["region"]: q["region"] for q in original.film["shots"]}
    p = plan(original, "all", hashes, times, "test", "final", 8)
    validate_plan(p, original, hashes, "test")
    assert sum(j["end"] - j["start"] for j in p["jobs"]) == 4992
    assert max(j["seconds"] for j in p["jobs"]) <= 16200
    assert len(p["jobs"]) <= 60 and p["fps"] == 24
    for tag, source in p["sources"].items():
        assert sorted(
            i for j in p["jobs"] if j["shot"] == tag for i in chunk.indices(j)
        ) == list(range(*source["range"]))


@pytest.mark.parametrize(
    "bad", ["S07,S07", "S05,", "S07;echo", "1941", "S02,S07,S02", ""]
)
def test_forbidden_requests(original, bad):
    with pytest.raises(ValueError):
        select(original, bad)


@pytest.mark.parametrize(
    "case",
    [
        "wrong commit",
        "manifest",
        "missing",
        "duplicate",
        "extra",
        "time",
        "fps",
        "quality",
        "stale seal",
    ],
)
def test_matrix_attacks(original, case):
    p = plan(original, "S07", {"chikan": "m"}, {"S07": [5] * 3}, "abc", "preview", 8)
    if case == "wrong commit":
        p["commit"] = "other"
    if case == "manifest":
        p["sources"]["S07"]["manifest"] = "other"
    if case == "missing":
        p["jobs"].pop()
    if case == "duplicate":
        p["jobs"].append(deepcopy(p["jobs"][0]))
    if case == "extra":
        p["jobs"][0]["start"] = -1
    if case == "time":
        p["jobs"][0]["end"] -= 1
    if case == "fps":
        p["fps"] = 12
    if case == "quality":
        p["tiers"][-1]["spp"] = 4
    if case != "stale seal":
        p["identity"] = digest({k: v for k, v in p.items() if k != "identity"})
    else:
        p["identity"] = "forged"
    with pytest.raises(ValueError):
        validate_plan(p, original, {"chikan": "m"}, "abc")


@pytest.mark.parametrize("bad", [0, -1, float("inf"), float("nan")])
def test_invalid_sample(bad):
    with pytest.raises(ValueError):
        schedule(
            {"X": {"range": [0, 400], "region": "chikan"}},
            {"X": [1, 2, bad]},
            "final",
            8,
        )


def test_ladder():
    s = {"X": {"range": [0, 24], "region": "chikan"}}
    t = {"X": [100] * 3}
    with pytest.raises(ValueError, match="approval"):
        schedule(s, t, "final", 0.25)
    jobs, h = schedule(s, t, "final", 0.25, True)
    assert [(e["size"][1], e["spp"]) for e in h] == [
        (1080, 64),
        (1080, 48),
        (1080, 32),
        (720, 32),
    ]
    assert sum(j["end"] - j["start"] for j in jobs) == 24
    with pytest.raises(ValueError, match="infeasible"):
        schedule(s, t, "final", 0.05, True)
    s["X"]["range"] = [0, 99999]
    with pytest.raises(ValueError, match="60 chunks"):
        schedule(s, t, "final", 999, True)


@pytest.fixture
def sample(original, tmp_path):
    p = plan(
        original,
        "S07",
        {"chikan": "m"},
        {"S07": [2, 3, 2]},
        "abc",
        "test",
        1,
        clip=[5, 9],
    )
    (j,) = p["jobs"]
    dest = tmp_path / "chunks" / j["id"]
    for i in chunk.indices(j):
        f, side = chunk.paths(p, j, tmp_path, i)
        Image.new("RGB", (320, 180), (i * 10, 120, 90)).save(f)
        params = {
            "shot": "S07",
            "frame": i,
            "manifest": "m",
            "farm": p["identity"],
            "commit": "abc",
            "size": [320, 180],
            "spp": 4,
            "mode": "trial",
            "engine": "Cycles CPU",
            "preset": "smoke",
        }
        write(side, {"params": params, "sha256": chunk.checksum(f), "seconds": 1})
    return p, j, tmp_path, dest


def test_real_encode_and_resume(sample):
    p, j, work, dest = sample
    assert chunk.pending(p, j, work) == []
    chunk.encode(p, j, work, dest, 1)
    assert not list(work.glob("*.png"))
    chunk.inventory(p, dest.parent)
    assert [i for i, _ in assembly.source(p, "S07", dest.parent)] == [5, 6, 7, 8]
    with pytest.raises(ValueError):
        chunk.check_media(dest / "mezzanine.mp4", [320, 180], 5)


@pytest.mark.parametrize(
    "fault",
    [
        "missing",
        "bad png",
        "partial json",
        "absent meta",
        "wrong frame",
        "wrong manifest",
        "wrong commit",
        "wrong device",
        "wrong mode",
        "wrong size",
    ],
)
def test_restore_only_good(sample, fault):
    p, j, work, dest = sample
    png, side = chunk.paths(p, j, work, 6)
    if fault == "missing":
        png.unlink()
    elif fault == "bad png":
        png.write_bytes(b"truncated")
    elif fault == "partial json":
        side.write_text("{")
    elif fault == "absent meta":
        side.unlink()
    else:
        row = read(side)
        row["params"][fault.split()[1] if fault != "wrong device" else "engine"] = (
            "wrong"
        )
        write(side, row)
    assert chunk.pending(p, j, work) == [6]
    with pytest.raises((ValueError, OSError)):
        chunk.encode(p, j, work, dest, 0)
    assert not (dest / "chunk_done.json").exists()


@pytest.mark.parametrize(
    "fault",
    [
        "truncated",
        "duplicate",
        "wrong manifest",
        "extra",
        "missing",
        "different plan",
        "reordered",
    ],
)
def test_bad_delivery(sample, fault):
    p, j, work, dest = sample
    chunk.encode(p, j, work, dest, 1)
    receipt = dest / "chunk_done.json"
    r = read(receipt)
    if fault == "truncated":
        (dest / "mezzanine.mp4").write_bytes(b"invalid")
    if fault == "duplicate":
        r["frames"][1] = r["frames"][0]
    if fault == "wrong manifest":
        r["manifest"] = "bad"
    if fault == "extra":
        (dest.parent / "extra").mkdir()
    if fault == "different plan":
        p["identity"] = "bad"
    if fault == "reordered":
        r["frames"].reverse()
    r.pop("seal")
    r["seal"] = digest(r)
    write(receipt, r)
    if fault == "missing":
        receipt.unlink()
    with pytest.raises((ValueError, OSError)):
        chunk.inventory(p, dest.parent)


def test_encoding_failure_preserves_checkpoint(sample, monkeypatch):
    p, j, work, dest = sample
    monkeypatch.setenv("PATH", "")
    with pytest.raises(OSError):
        chunk.encode(p, j, work, dest, 1)
    assert chunk.pending(p, j, work) == [] and not (dest / "chunk_done.json").exists()


def test_no_repeats(sample):
    p, j, work, dest = sample
    a, b = chunk.paths(p, j, work, 6)
    f, _ = chunk.paths(p, j, work, 5)
    a.write_bytes(f.read_bytes())
    write(b, {**read(b), "sha256": chunk.checksum(a)})
    with pytest.raises(ValueError, match="duplicate"):
        chunk.encode(p, j, work, dest, 1)


def test_timeout_and_retry():
    calls = []

    def flaky(limit):
        calls.append(limit)
        if len(calls) == 1:
            raise subprocess.TimeoutExpired("blender", 1)
        return 4

    assert chunk.retry(flaky, 10) == 4 and len(calls) == 2
    with pytest.raises(TimeoutError):
        chunk.retry(flaky, 0)
    with pytest.raises(subprocess.TimeoutExpired):
        chunk.retry(
            lambda _: subprocess.run(["sleep", "1"], timeout=0.01, check=True), 1
        )


def test_sparse_edit_unavailable():
    assert not hasattr(assembly, "Edit")
    assert not hasattr(assembly, "indices")
