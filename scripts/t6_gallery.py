"""T6 engineering plates and a lightweight mobile copy of the continuous test."""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]

from assemble import soften
from contact_sheet import save
from farm_assemble import decoded, encode_images
from farm_chunk import checksum
from PIL import Image
from plan_render import FARM, PREVIEW, execute, fields, manifests, request
from ref_compare import PAIRS, panel

from gzw.farm import read, write
from gzw.model import load_project

QA = Path("out/T6")
GALLERY = Path("previews/T6")


def stills():
    GALLERY.mkdir(parents=True, exist_ok=True)
    records = {}
    for tag in ["S02", "S07"]:
        (path,) = (QA / "hq").glob(tag + "*.png")
        row = read(path.with_suffix(".json"))
        p = row["params"]
        if (
            p["manifest"] != manifests()[p["region"]]
            or p["size"] != [1920, 1080]
            or p["spp"] != 64
            or checksum(path) != row["sha256"]
        ):
            raise ValueError(tag)
        log = (QA / "log" / tag).read_text()
        m = re.search("PEAK_KIB " + tag + r" \d+ (\d+) (\d+)", log)
        row.update(blender_peak_kib=int(m[1]), children_peak_kib=int(m[2]))
        records[tag] = row
        save(Image.open(path), tag + "_64", GALLERY)
    return records


def render_sheets():
    project = load_project()
    for q in project.film["shots"]:
        if q["id"] not in ("S02", "S07"):
            continue
        n = q["duration_s"] * 24
        modes = ["evidence"] if q["id"] == "S02" else ["trial", "evidence"]
        requests = [
            request(
                q, "preview", PREVIEW, [0, n // 2, n - 1], QA / "plates", "benchmark", m
            )
            for m in modes
        ]
        execute(q["region"], requests, project, 1800)


def panels():
    metadata = {}
    for tag, n in [("S02", 576), ("S07", 624)]:
        for mode, label in [("trial", "sheet"), ("evidence", "evidence")]:
            sheet = Image.new("RGB", (1800, 338))
            for column, f in enumerate([0, n // 2, n - 1]):
                src = (
                    FARM / "bench"
                    if tag == "S02" and mode == "trial"
                    else QA / "plates"
                )
                path = src / (fields(tag, mode, "preview", f) + ".png")
                record = read(path.with_suffix(".json"))
                if checksum(path) != record["sha256"]:
                    raise ValueError(path)
                metadata[path.stem] = record
                image = Image.open(path).convert("RGB")
                sheet.paste(
                    image.resize((600, 338), Image.Resampling.LANCZOS),
                    (column * 600, 0),
                )
            save(sheet, tag + "_" + label, GALLERY)
            if mode == "trial":
                ref = PAIRS[tag][2]
                side = Image.new("RGB", (1920, 540))
                side.paste(image, (0, 0))
                side.paste(panel(ref, Path("/opt/gzw_refs")), (960, 0))
                save(side, "ref_" + tag + "_vs_" + ref[:5].replace("-", ""), GALLERY)
    return metadata


def mobile():
    source = FARM / "delivery/S07_192-312.mp4"
    video = GALLERY / "S07.mp4"
    frames = [soften(im) for im in decoded(source, 120, (320, 180))]
    for crf in (18, 20, 22, 24, 26, 28):
        encode_images(frames, video, (320, 180), 120, crf, "yuv420p")
        if video.stat().st_size <= 400000:
            break
    gif = GALLERY / "S07.gif"
    # GIF uses centiseconds. Round cumulative timestamps to retain the full 5 s.
    delays = [
        10 * (round((i + 1) * 100 / 24) - round(i * 100 / 24)) for i in range(120)
    ]
    for width in (160, 144, 128, 112, 96):
        small = [
            im.resize((width, width * 9 // 16), Image.Resampling.LANCZOS).quantize(20)
            for im in frames
        ]
        small[0].save(
            gif,
            save_all=True,
            append_images=small[1:],
            duration=delays,
            loop=0,
            disposal=2,
        )
        if gif.stat().st_size <= 400000:
            break
    with Image.open(gif) as file:
        assert file.n_frames == 120
        for i in range(120):
            file.seek(i)
            assert file.info["duration"] == delays[i]
    samples = [checksum_frame(i) for i in decoded(video, 120, (320, 180))]
    if len(set(samples)) != 120 or video.stat().st_size > 400000:
        raise ValueError("mobile copy")
    return {"source_sha256": checksum(source), "crf": crf, "decoded_sha256": samples}


def checksum_frame(image):
    import hashlib

    return hashlib.sha256(image.tobytes()).hexdigest()


def main():
    hq = stills()
    clip = mobile()
    sheets = panels()
    files = {
        f.name: {"sha256": checksum(f), "bytes": f.stat().st_size}
        for f in GALLERY.iterdir()
    }
    plan = read(FARM / "render_plan.json")
    chunks = [read(FARM / "chunks" / j["id"] / "chunk_done.json") for j in plan["jobs"]]
    assert max(f["bytes"] for f in files.values()) <= 400000
    write(
        "docs/T6_RENDER.json",
        {
            "stills": hq,
            "preview": sheets,
            "plan": plan,
            "chunks": chunks,
            "mobile": clip,
            "gallery": files,
        },
    )


if __name__ == "__main__":
    if sys.argv[-1] == "render":
        render_sheets()
    else:
        main()
