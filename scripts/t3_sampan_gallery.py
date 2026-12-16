"""Check the original manifest, identical cameras and frame provenance before publication."""

import json

from contact_sheet import save
from PIL import Image
from t3_gallery import OUT, ROOT, sha


def motion(images, dest):
    # Fixed palette and retained background let GIF encode only the changed regions.
    for levels in (64, 32, 16):
        frames = [
            im.convert("L").point(
                lambda v, levels=levels: round(v * (levels - 1) / 255) * 255 / (levels - 1)
            )
            for im in images
        ]
        frames[0].save(
            dest,
            save_all=True,
            append_images=frames[1:],
            duration=[120, 130] * 12,
            loop=0,
            disposal=1,
        )
        if dest.stat().st_size <= 400000:
            break
    with Image.open(dest) as gif:
        assert gif.n_frames == 24 and dest.stat().st_size <= 400000
        elapsed = 0
        for i in range(24):
            gif.seek(i)
            assert gif.convert("L").tobytes() == frames[i].tobytes()
            elapsed += gif.info["duration"]
        assert elapsed == 3000


def main():
    frames = {}
    gallery = {}
    original = json.loads((ROOT / "docs/T3_RENDER_RECORD.json").read_text())
    baseline = original["frames"]["T3_QA/Sampan_gray_preview_0000"]["params"]["manifest"]

    def read(name, frame=0, mode="gray"):
        smoke = name == "Scull"
        preset = "smoke" if smoke else "preview"
        tag = f"{name}_{mode}_{preset}_{frame:04d}"
        path = ROOT / "out/T3_scull/xiying" / (tag + ".png")
        meta = json.loads(path.with_suffix(".json").read_text())
        p = meta["params"]
        assert (
            p["shot"] == name
            and p["mode"] == mode
            and p["frame"] == frame
            and p["preset"] == preset
        )
        assert p["engine"] == "Cycles CPU" and p["blender"] == "4.3.2" and p["seed"] == 1932
        assert p["spp"] == (4 if smoke else 16)
        assert sha(path) == meta["sha256"] and meta["seconds"] > 0
        im = Image.open(path).convert("RGB")
        assert list(im.size) == p["size"] == ([320, 180] if smoke else [960, 540])
        frames[tag] = meta
        return tag, im

    def publish(file, parts):
        tags, images = zip(*parts)
        dest = OUT / file
        if file.endswith(".gif"):
            motion(images, dest)
        else:
            panel = Image.new("RGB", (960, 540 * len(images)))
            for i, im in enumerate(images):
                panel.paste(im, (0, i * 540))
            save(panel, dest.stem, OUT)
        gallery[file] = {"sha256": sha(dest), "bytes": dest.stat().st_size, "frames": tags}

    before, after = read("Before"), read("After")
    a, b = (frames[p[0]]["params"] for p in (before, after))
    assert a["manifest"] == baseline != b["manifest"]
    assert {k for k in a if a[k] != b[k]} == {"commit", "shot", "manifest"}
    publish("Sampan_compare.jpg", [before, after])
    publish("Scull_turns.jpg", [read("Stern", 9), read("Stern", 27)])
    publish("Scull_evidence.jpg", [read("Stern", 9, "evidence")])
    publish("Sculling.gif", [read("Scull", i) for i in range(0, 72, 3)])
    for tag, item in frames.items():
        if tag != before[0]:
            p = item["params"]
            assert p["commit"] == b["commit"] and p["manifest"] == b["manifest"]
    (ROOT / "docs/T3_SAMPAN_RENDER.json").write_text(
        json.dumps({"frames": frames, "gallery": gallery}, indent=2) + "\n"
    )


if __name__ == "__main__":
    main()
