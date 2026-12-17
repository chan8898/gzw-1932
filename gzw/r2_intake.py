"""Read-only S05 intake checks. No downloader, importer, production or approval action."""

import re
from hashlib import file_digest
from math import isfinite
from pathlib import Path, PurePosixPath
from stat import S_ISREG
from zipfile import ZipFile

from .t7a_review import editorial

START = "4519ed50e8e73597bce181be332c734f6e8a60c2"
BASE = "0ac53806158d5ccbb62ff59b0bae353b05c21ebd"
BRANCH = "codex/t7a-documentary"
REPO = "chan8898/gzw-1932"
CATEGORIES = (
    "stone",
    "blue_brick",
    "red_brick",
    "lime",
    "wood",
    "cloth",
    "tile",
    "body",
)
CAST = {f"S05.actor{i}" for i in range(8)}
SEGMENTS = {"preview": (240, 312, 960, 540, 16), "hd": (276, 300, 1920, 1080, 64)}


def sha(path):
    with Path(path).open("rb") as handle:
        return file_digest(handle, "sha256").hexdigest()


def preflight(pr, remote, local, dirty, decision, checkpoint=START):
    """checkpoint is an independently recorded continuation, never inferred from PR head."""
    errors = []
    if (
        pr.get("state") != "open"
        or pr.get("merged") is not False
        or pr.get("draft") is not True
    ):
        errors.append("PR state")
    for key, ref, expected in [("base", "main", BASE), ("head", BRANCH, checkpoint)]:
        entry = pr.get(key, {})
        if (
            entry.get("repo", {}).get("full_name") != REPO
            or entry.get("ref") != ref
            or entry.get("sha") != expected
            or remote.get(ref) != expected
        ):
            errors.append(key)
    if local != (BRANCH, checkpoint) or dirty:
        errors.append("checkout")
    if decision is not True:
        errors.append("owner scope")
    return errors


def inspect_zip(path, expected, max_bytes):
    """Inspect data-only submissions before extraction. No scripts, external refs or symlinks."""
    if sha(path) != expected:
        raise ValueError("HASH")
    with ZipFile(path) as z:
        names = set()
        total = 0
        for f in z.infolist():
            raw = f.orig_filename
            p = PurePosixPath(raw)
            mode = f.external_attr >> 16
            if (
                p.is_absolute()
                or not p.parts
                or ".." in p.parts
                or "\\" in raw
                or ":" in raw
                or raw != f.filename
                or f.flag_bits & 1
                or (mode & 0o170000 and not S_ISREG(mode) and not f.is_dir())
                or str(p).casefold() in names
            ):
                raise ValueError("path")
            names.add(str(p).casefold())
            if f.is_dir():
                if mode & 0o170000 not in (0, 0o040000):
                    raise ValueError("path")
                continue
            if p.suffix.lower() not in {
                ".png",
                ".jpg",
                ".jpeg",
                ".tif",
                ".tiff",
                ".exr",
                ".obj",
                ".txt",
            }:
                raise ValueError("unsupported payload")
            total += f.file_size
            if total > max_bytes:
                raise ValueError("budget")
        if not total or z.testzip() is not None:
            raise ValueError("archive")
        return total


def intake(lock, cache):
    """Necessary conditions only. Independent license/content review remains mandatory."""
    errors = []
    if lock.get("shot") != "S05" or lock.get("base") != START:
        errors.append("scope")
    mapped = set()
    approved = set()
    seen = set()
    for item in lock.get("assets", []):
        key = item.get("asset_id")
        group = item.get("category")
        if not key or key in seen or group not in CATEGORIES:
            errors.append("invalid/duplicate id")
            continue
        seen.add(key)
        if item.get("status") != "approved_for_import":
            errors.append(f"{key}: blocked")
            continue
        problems = []
        for field in (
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
            "scene_object_ids",
            "rebuild",
            "source_to_derivative",
            "use",
        ):
            if not item.get(field):
                problems.append(field)
        for field in (
            "modify",
            "redistribute_original",
            "redistribute_derivative",
            "obligations_met",
        ):
            if item.get(field) is not True:
                problems.append(field)
        if group == "body" and not CAST.issuperset(item.get("scene_object_ids") or []):
            problems.append("cast")
        if item.get("use") != "S05" or item.get("grade") != "U":
            problems.append("scope/grade")
        for field in ("original", "license", "derivative"):
            h = item.get(field + "_sha256")
            if not isinstance(h, str) or not re.fullmatch("[0-9a-f]{64}", h):
                problems.append(field + ": no hash")
                continue
            path = cache / h
            if path.is_symlink() or not path.is_file() or path.stat().st_size == 0:
                problems.append(field + ": missing/untrusted")
            elif sha(path) != h or item.get(field + "_bytes") != path.stat().st_size:
                problems.append(field + ": HASH/size")
        if problems:
            errors.append(f"{key}: " + ", ".join(problems))
        else:
            approved.add(group)
            if group == "body":
                mapped.update(item["scene_object_ids"])
    errors.extend("unmapped " + name for name in sorted(CAST - mapped))
    return errors + ["missing " + key for key in sorted(set(CATEGORIES) - approved)]


def coverage(visible, contributing):
    """Effective alpha-weighted samples for one material class on one frame. No rounding."""
    return (
        all(type(n) in (float, int) and isfinite(n) for n in (visible, contributing))
        and visible > 0
        and 0 <= contributing <= visible
        and contributing / visible >= 0.8
    )


def motion(segment, rows, candidate):
    """Cross-check ordered receipts against independently observed file and decode hashes."""
    a, b, w, h, n = SEGMENTS[segment]
    if not re.fullmatch("[0-9a-f]{64}", candidate) or len(rows) != b - a:
        raise ValueError("segment")
    jobs = set()
    for i, r in enumerate(rows):
        if (
            r["source"] != a + i
            or r["candidate"] != candidate
            or r["quality"] != [w, h, n]
            or r["method"] != "cycles_cpu"
            or r["fps"] != 24
            or r["pts_s"] != i / 24
            or not r["receipt"]
            or r["receipt"] in jobs
            or not re.fullmatch("[0-9a-f]{64}", r["source_hash"])
            or not re.fullmatch("[0-9a-f]{64}", r["decoded_hash"])
            or r["source_hash"] != r["observed_source"]
            or r["decoded_hash"] != r["observed_decode"]
        ):
            raise ValueError(f"frame {a + i}")
        jobs.add(r["receipt"])


def review(vetoes, marks, reasons, total):
    editorial(vetoes, marks, reasons)
    if type(total) is not int or sum(marks) != total:
        raise ValueError("total")
    return "requires owner confirmation"


def stage(
    action,
    shot,
    *,
    decision=False,
    reference=False,
    assets=False,
    still=False,
    candidate=None,
    accepted=None,
    expansion=None,
):
    """Dry run of authorization prerequisites only. No external side effects or signature creation."""
    if decision is not True:
        return "DENY"
    if action == "expand":
        if (
            shot in ("S01a", "S02", "S07")
            and isinstance(candidate, str)
            and re.fullmatch("[0-9a-f]{64}", candidate)
            and accepted == expansion == candidate
        ):
            return "ALLOW"
        return "DENY"
    if shot != "S05" or action not in (
        "survey",
        "sample",
        "static",
        "sequence",
        "challenge",
    ):
        return "DENY"
    if action == "survey":
        return "ALLOW"
    if reference is not True:
        return "WAIT_REFERENCE"
    if assets is not True:
        return "BLOCKED_INPUT"
    if action in ("challenge", "sequence") and still is not True:
        return "WAIT_STILL"
    return "ALLOW"


def resources(peak_bytes, triangles, seconds, exclusive):
    """Report both resource and production-time issues, without conflating them."""
    problems = []
    if type(peak_bytes) != int or not 0 < peak_bytes <= 8000000000:
        problems.append("memory")
    if type(triangles) != int or not 0 < triangles <= 20000000:
        problems.append("triangles")
    if (
        exclusive is not True
        or type(seconds) not in (float, int)
        or not isfinite(seconds)
        or seconds <= 0
    ):
        problems.append("BLOCKED/BENCH")
    elif seconds > 120:
        problems.append("FAIL/PERFORMANCE")
    return problems
