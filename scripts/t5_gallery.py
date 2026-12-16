"""Assemble the actual review plates. No mock images or altered camera framing."""

import json
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
import itertools

from assemble import OUT, Edit, still
from contact_sheet import save
from ref_compare import PAIRS, panel
from t4_migration_gallery import grid, sha

from gzw.model import load_project

DEST = ROOT / "previews/T5"


def strip(images):
    return grid([im.resize((600, 338), Image.Resampling.LANCZOS) for im in images], 3)


def moving(edit, tag):
    times = edit.plates[tag]
    # Keep the shot duration. Frame count is intentionally sparse for the animatic.
    length = edit.info[tag][1]
    boundaries = (
        [0]
        + [round((a + b) / 2 * 100 / 24) for a, b in itertools.pairwise(times)]
        + [round(length * 100 / 24)]
    )
    delay = [(b - a) * 10 for a, b in itertools.pairwise(boundaries)]
    path = DEST / (tag + "_movement.gif")
    for width in (288, 240, 192, 160):
        images = [
            edit.image(tag, n)
            .resize((width, width * 9 // 16), Image.Resampling.LANCZOS)
            .quantize(48)
            for n in times
        ]
        images[0].save(
            path,
            save_all=True,
            append_images=images[1:],
            duration=delay,
            loop=0,
            disposal=2,
        )
        if path.stat().st_size <= 400000:
            break
    assert path.stat().st_size <= 400000


def plates(edit, name):
    region, count = edit.info[name]
    steps = (0, count // 2, count - 1)
    views = [edit.image(name, f) for f in steps]
    save(strip(views), name + "_sheet", DEST)
    if region == "2D":
        return
    maps = [
        still(name, f, region, edit.hashes[region], edit.size, mode="evidence")
        for f in steps
    ]
    save(strip(maps), name + "_evidence", DEST)
    if name in ("S01a", "S01b", "S04a", "S04b", "S05", "S06", "S07", "S02", "S03c"):
        save(views[-1 if name in ("S07", "S02", "S03c") else 1], name + "_view", DEST)
    if name in PAIRS:
        _, _, reference = PAIRS[name]
        save(
            grid([views[-1], panel(reference, Path("/opt/gzw_refs"))], 2),
            f"ref_{name}_vs_{reference[:5].replace('-', '')}",
            DEST,
        )
    if name in ("S01a", "S04a", "S04b"):
        moving(edit, name)


def main():
    DEST.mkdir(exist_ok=True, parents=True)
    edit = Edit(load_project(), (960, 540))
    for tag in edit.info:
        plates(edit, tag)
    for tag in ("Ox", "Pond", "Village", "Kiln"):
        save(
            still(tag, 96, "xichi_road", edit.hashes["xichi_road"], edit.size),
            tag,
            DEST,
        )
    plates_meta = {}
    duration = {}
    for region in edit.hashes:
        for path in sorted((OUT / "T5" / region).glob("*.json")):
            record = json.loads(path.read_text())
            p = record["params"]
            assert p["engine"] == "Cycles CPU" and p["blender"] == "4.3.2"
            assert (
                p["manifest"] == edit.hashes[region]
                and sha(path.with_suffix(".png")) == record["sha256"]
            )
            assert p["spp"] == {"preview": 16, "smoke": 4}[p["preset"]]
            plates_meta[path.stem] = record
            duration[region] = round(duration.get(region, 0) + record["seconds"], 3)
    assert len(plates_meta) == 11 * (3 + 3 + 21) + 4 + 138
    gallery = {}
    for path in sorted(DEST.glob("*")):
        with Image.open(path) as im:
            frames = getattr(im, "n_frames", 1)
            for i in range(frames):
                im.seek(i)
                im.load()
            assert path.stat().st_size <= 400000
            gallery[path.name] = {
                "size": im.size,
                "frames": frames,
                "bytes": path.stat().st_size,
                "sha256": sha(path),
            }
    data = {
        "manifest": edit.hashes,
        "seconds": duration,
        "plates": plates_meta,
        "gallery": gallery,
        "transition": json.loads((OUT / "T5/transition.json").read_text()),
        "videos": json.loads((OUT / "T5/videos.json").read_text()),
    }
    (ROOT / "docs/T5_RENDER.json").write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n"
    )
    print("PASS", len(plates_meta), "sources", duration, len(gallery), "gallery files")


if __name__ == "__main__":
    main()
