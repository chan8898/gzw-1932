"""Validate current frame provenance, pair close views with matching T1 poses and compress."""

import hashlib
import json
import subprocess
from pathlib import Path

from contact_sheet import save
from PIL import Image, ImageStat

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "previews/T2"
SOURCE = ROOT / "out/T2/xiying"
T1 = "744b3d99b16eec83dbf851d067bbdb0bd399a21b"


REVIEW = "05e6b6f83d9fec60ac06b22f661a3bff38336e2f"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    rev = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    OUT.mkdir(exist_ok=True, parents=True)
    info = json.loads((ROOT / "build/xiying_manifest.json").read_text())
    before = json.loads((ROOT / "docs/T1_RENDER_RECORD.json").read_text())["scenes"]["xiying"][
        "manifest"
    ]
    for name, data in json.loads((ROOT / "docs/T1_RENDER_RECORD.json").read_text())[
        "gallery"
    ].items():
        assert sha(ROOT / "previews/T1" / name) == data["sha256"]
    review = json.loads(
        subprocess.check_output(["git", "show", REVIEW + ":docs/T2_RENDER_RECORD.json"], cwd=ROOT)
    )["manifest"]
    record = {
        "review_commit": REVIEW,
        "review_manifest": review,
        "commit": rev,
        "baseline": T1,
        "manifest": info["hash"],
        "before": before,
        "objects": len(info["objects"]),
        "triangles": info["triangles"],
        "frames": {},
        "gallery": {},
    }

    def frame(key, mode, n):
        name = f"{key}_{mode}_preview_{n:04d}"
        meta = json.loads((SOURCE / (name + ".json")).read_text())
        p = meta["params"]
        expected = (
            review if key.endswith("_before") else before if mode == "white" else info["hash"]
        )
        assert p["commit"] == rev and p["manifest"] == expected
        assert p["engine"] == "Cycles CPU" and p["blender"] == "4.3.2" and p["spp"] == 16
        assert (p["shot"], p["mode"], p["frame"]) == (key, mode, n)
        path = SOURCE / (name + ".png")
        assert sha(path) == meta["sha256"]
        im = Image.open(path).convert("RGB")
        assert im.size == (960, 540) and ImageStat.Stat(im.convert("L")).stddev[0] > 2
        record["frames"][name] = meta
        return name, im

    def publish(key, images, sheet=False):
        names, imgs = zip(*images)
        width, height = (600, 338) if sheet else (960, 540)
        out = Image.new("RGB", (len(imgs) * width, height))
        for i, im in enumerate(imgs):
            out.paste(im.resize((width, height), Image.Resampling.LANCZOS), (width * i, 0))
        save(out, key, OUT)
        path = OUT / (key + ".jpg")
        record["gallery"][path.name] = {
            "frames": names,
            "bytes": path.stat().st_size,
            "sha256": sha(path),
        }

    for key in ("S02", "S03b", "S03c", "B01", "B02", "B03", "B06", "B05"):
        n = 575 if key == "S02" else 287 if key.startswith("S") else 0
        main = frame(key, "gray", n)
        color = frame(key, "evidence", n)
        views = [main, color]
        if not n:
            white = frame(key, "white", 0)
            views.append(white)
        for field in ("camera", "rotation_xyz_rad", "lens_mm", "shift_y", "exposure"):
            assert all(
                record["frames"][v[0]]["params"][field]
                == record["frames"][main[0]]["params"][field]
                for v in views
            )
        publish(key, [main])
        publish(key + "_evidence", [color])
        if n:
            publish(
                key + "_sheet",
                [frame(key, "gray", 0), frame(key, "gray", (n + 1) // 2), main],
                True,
            )
        else:
            publish(key + "_compare", [white, main])
    for key in ("B01", "B02", "B06"):
        old = frame(key + "_before", "gray", 0)
        new = frame(key + "_after", "gray", 0)
        a, b = [record["frames"][v[0]]["params"] for v in (old, new)]
        for field in (
            "camera",
            "rotation_xyz_rad",
            "lens_mm",
            "shift_y",
            "exposure",
            "seed",
            "size",
            "spp",
            "mist",
            "look",
        ):
            assert a[field] == b[field]
        publish(key + "_joints", [old, new])
    assert len(record["frames"]) == 33 and len(record["gallery"]) == 27
    (ROOT / "docs/T2_RENDER_RECORD.json").write_text(json.dumps(record, indent=2) + "\n")


if __name__ == "__main__":
    main()
