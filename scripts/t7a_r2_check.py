"""Offline P0 protection and P1 asset intake. A successful scan is not approval."""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from gzw.r2_intake import START, intake, sha


def scan(root):
    docs = root / "docs"
    if (
        sha(docs / "T7A_R2_PROTECTED_FILES.json")
        != "4adbddc05c8322f4d0f6e72e05ad585c78e97d804d2770f28109968a3459c0ee"
    ):
        return ["protection list digest changed"]
    frozen = json.loads((docs / "T7A_R2_PROTECTED_FILES.json").read_text())
    issues = []
    if frozen["commit"] != START or len(frozen["files"]) != 497:
        issues.append("protection list changed")
    for name, expected in frozen["files"].items():
        path = root / name
        if not path.is_file() or path.is_symlink():
            issues.append("absent " + name)
        elif sha(path) != expected:
            # A clean checkout without LFS smudge contains the frozen pointer only.
            if (
                name not in frozen["lfs_pointers"]
                or sha(path) != frozen["lfs_pointers"][name]
            ):
                issues.append("drift " + name)
            else:
                print("pointer only, not media verification", name)
    lock = docs / "T7A_R2_ASSET_LOCK.json"
    print("lock sha256", sha(lock))
    issues.extend(intake(json.loads(lock.read_text()), root / "cache/T7A_R2/sha256"))
    # Intake validates shape and bytes only. Never promote metadata to a license decision.
    print("sample", "BLOCKED_INPUT" if issues else "PENDING_INDEPENDENT_RIGHTS_REVIEW")
    return issues


if __name__ == "__main__":
    problems = scan(ROOT)
    for issue in problems:
        print(issue)
    sys.exit(2 if problems else 0)
