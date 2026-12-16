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


def test_dense_dissolve(monkeypatch, tmp_path):
    from gzw.timing import timeline

    cut = timeline(
        [
            {"id": "A", "duration_s": 1, "overlap_frames": 0},
            {"id": "B", "duration_s": 1, "overlap_frames": 6},
        ]
    )
    p = {"sources": {tag: {"range": [0, 24]} for tag in ("A", "B")}}

    def generator(p, tag, folder):
        for n in range(24):
            yield n, Image.new("RGB", (16, 10), (n + (70 if tag == "B" else 0), 0, 0))

    monkeypatch.setattr(assembly, "source", generator)
    frames = list(assembly.edit(p, None, cut, tmp_path))
    assert len(frames) == 42
    assert frames[18].getpixel((0, 0))[0] == int(18 * 6 / 7 + 70 / 7)
    assert frames[24].getpixel((0, 0))[0] == 76
    assert frames[-1].getpixel((0, 0))[0] == 93

    def dropped(p, tag, folder):
        yield from ((f, im) for f, im in generator(p, tag, folder) if f != 10)

    monkeypatch.setattr(assembly, "source", dropped)
    with pytest.raises(ValueError, match="exact index"):
        list(assembly.edit(p, None, cut, tmp_path))


@pytest.mark.parametrize("variant", ["bw", "color", "both"])
def test_small_real_grade(project, tmp_path, variant):
    from scripts.grade import outputs

    project.film["shots"] = [{"id": "dummy", "duration_s": 2, "overlap_frames": 0}]
    out = tmp_path / "deliver"
    out.mkdir()
    (out / "gzw_1932.ass").write_text("""[Script Info]
ScriptType: v4.00+
PlayResX: 160
PlayResY: 90
[V4+ Styles]
Format: Name,Fontname,Fontsize
Style: Default,Noto Sans CJK SC,12
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
Dialogue: 0,0:00:00.25,0:00:01.75,Default,,0,0,0,,试验
""")
    size = (160, 90)

    def synthetic():
        for i in range(48):
            yield Image.new("RGB", size, (60 + i, 144, 88))

    src = tmp_path / "test.mp4"
    assembly.encode_images(synthetic(), src, size, 48)
    files = outputs(
        src, project, project.grade, tmp_path, out, out / "filter.txt", variant
    )
    assert len(files) == (4 if variant == "both" else 2)
    for f in files:
        chunk.check_media(f, size, 48, "yuv420p")
    clean, burn = [list(assembly.decoded(f, 48, size)) for f in files[:2]]
    assert clean[24].tobytes() != burn[24].tobytes()


def test_2d_provenance(original, tmp_path):
    from gzw.farm import SMOKE
    from scripts.plan_render import execute, head, manifests, request

    p = plan(
        original, "S00", manifests(), {"S00": [0.1] * 3}, head(), "test", 1, clip=[0, 4]
    )
    (j,) = p["jobs"]
    (q,) = select(original, "S00")
    spec = request(q, "smoke", SMOKE, chunk.indices(j), tmp_path, p["identity"])
    execute("2D", [spec], original, 10)
    assert chunk.pending(p, j, tmp_path) == []
    chunk.encode(p, j, tmp_path, tmp_path / "out", 1)
    chunk.verify(p, j, tmp_path / "out")


@pytest.mark.parametrize(
    "overrides,accepted",
    [
        ({}, True),
        ({"APPENDIX": "true"}, False),
        ({"PUBLISH": "true"}, False),
        ({"PRESET": "final"}, False),
        (
            {
                "PRESET": "final",
                "FINAL_SHA": "approved",
                "GITHUB_REF": "refs/heads/side",
            },
            False,
        ),
        ({"PRESET": "final", "FINAL_SHA": "approved"}, True),
        ({"GPU": "true", "LABEL": "larger"}, False),
        (
            {
                "GPU": "true",
                "GPU_LABEL": "larger",
                "LABEL": "larger",
                "GPU_ARCHIVE_SHA": "a" * 64,
            },
            True,
        ),
        (
            {
                "PRESET": "final",
                "FINAL_SHA": "approved",
                "PUBLISH": "true",
                "RELEASE_SHA": "other",
            },
            False,
        ),
        (
            {
                "PRESET": "final",
                "FINAL_SHA": "approved",
                "PUBLISH": "true",
                "RELEASE_SHA": "approved",
                "SHOTS": "S02",
            },
            False,
        ),
        (
            {
                "PRESET": "final",
                "FINAL_SHA": "approved",
                "PUBLISH": "true",
                "RELEASE_SHA": "approved",
                "VARIANT": "color",
            },
            False,
        ),
        (
            {
                "PRESET": "final",
                "FINAL_SHA": "approved",
                "PUBLISH": "true",
                "RELEASE_SHA": "approved",
            },
            True,
        ),
    ],
)
def test_dispatch_gate(overrides, accepted):
    # Run only the local condition block. No network request, spending or release.
    from pathlib import Path

    import yaml

    config = yaml.load(
        Path(".github/workflows/render.yml").read_text(), Loader=yaml.BaseLoader
    )
    gate = config["jobs"]["prepare"]["steps"][0]["run"]
    env = {
        "GITHUB_SHA": "approved",
        "GITHUB_REF": "refs/heads/main",
        "APPENDIX": "false",
        "GPU": "false",
        "PRESET": "preview",
        "SHOTS": "all",
        "VARIANT": "both",
        "PUBLISH": "false",
    }
    proc = subprocess.run(
        ["/bin/bash", "-eo", "pipefail", "-c", gate],
        check=False,
        env={**env, **overrides},
    )
    assert (proc.returncode == 0) == accepted


def test_entire_edit_consumes_every_index(original, monkeypatch, tmp_path):
    """Use index markers only, without rendering or encoding a film."""
    from gzw.timing import timeline

    shots = original.film["shots"]
    cut = timeline(shots)
    sources = {q["id"]: {"range": [0, q["duration_s"] * 24]} for q in shots}
    consumed = []

    def marker(p, tag, folder):
        for i in range(*sources[tag]["range"]):
            consumed.append((tag, i))
            yield i, Image.new("RGB", (2, 2), (i % 256, i // 256, 1))

    monkeypatch.setattr(assembly, "source", marker)
    assert (
        sum(1 for _ in assembly.edit({"sources": sources}, None, cut, tmp_path)) == 4812
    )
    assert len(consumed) == len(set(consumed)) == 4992
    assert len(list(tmp_path.glob("*_sheet.jpg"))) == 13


@pytest.mark.parametrize(
    "damage",
    [
        "none",
        "missing",
        "unlisted",
        "empty",
        "damaged",
        "commit",
        "subset",
        "preview",
        "frames",
        "receipt",
    ],
)
def test_offline_release_inventory(original, tmp_path, damage):
    """Execute the workflow's local checks, never the release commands."""
    from pathlib import Path

    import yaml

    config = yaml.load(
        Path(".github/workflows/render.yml").read_text(), Loader=yaml.BaseLoader
    )
    script = config["jobs"]["release"]["steps"][-1]["run"].split('tag="render-', 1)[0]
    assert "hashlib.file_digest" in script and "gh release" not in script
    sources = {
        q["id"]: {"range": [0, q["duration_s"] * 24]} for q in original.film["shots"]
    }
    plan = {
        "commit": "approved",
        "sources": sources,
        "fps": 24,
        "shots": "all",
        "preset": "final",
    }
    dest = tmp_path / "delivery"
    dest.mkdir()
    if damage == "commit":
        plan["commit"] = "different"
    if damage == "subset":
        plan["shots"] = "S02"
    if damage == "preview":
        plan["preset"] = "preview"
    if damage == "frames":
        sources["S07"]["range"][1] -= 1
    write(dest / "render_plan.json", plan)
    for name in [
        "gzw_1932.srt",
        "validation_report.md",
        *(tag + "_sheet.jpg" for tag in sources),
        *(f"gzw_1932_{tag}.mp4" for tag in ("bw", "bw_sub", "color", "color_sub")),
    ]:
        (dest / name).write_text("fixture")
    item = dest / "gzw_1932_color_sub.mp4"
    if damage == "empty":
        item.write_text("")
    if damage == "missing":
        item.unlink()
    hashes = {p.name: chunk.checksum(p) for p in dest.iterdir()}
    if damage == "receipt":
        hashes.pop("S07_sheet.jpg")
    write(dest / "checksums.json", hashes)
    if damage == "damaged":
        item.write_text("changed")
    if damage == "unlisted":
        (dest / "other.txt").write_text("unlisted")
    proc = subprocess.run(
        ["/bin/bash", "-eo", "pipefail", "-c", script],
        cwd=tmp_path,
        env={"GITHUB_SHA": "approved", "PATH": "/usr/local/bin:/usr/bin:/bin"},
        check=False,
    )
    assert (proc.returncode == 0) == (damage == "none")
