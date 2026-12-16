"""Stack unmodified test renders vertically for phone review. No production data writes."""

import json
import subprocess
from pathlib import Path

from contact_sheet import save
from PIL import Image
from t2_gallery import sha

ROOT = Path(__file__).resolve().parents[1]


def main():
    rev = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    path = ROOT / "out/specimens/xiying"
    directory = ROOT / "previews/T2"
    frames = {}
    gallery = {}
    for name, options in [
        ("B01_7", ("arch", "square")),
        ("B01_9", ("arch", "square")),
        ("B03", ("1", "2")),
    ]:
        out = Image.new("RGB", (960, 1080))
        keys = []
        for i, opt in enumerate(options):
            key = f"QA_{name}_{opt}"
            keys.append(key)
            stem = path / (key + "_gray_preview_0000")
            meta = json.loads(stem.with_suffix(".json").read_text())
            png = stem.with_suffix(".png")
            p = meta["params"]
            assert sha(png) == meta["sha256"] and p["commit"] == rev and p["shot"] == key
            assert p["engine"] == "Cycles CPU" and p["blender"] == "4.3.2" and p["spp"] == 16
            im = Image.open(png)
            assert im.size == (960, 540)
            out.paste(im, (0, 540 * i))
            frames[key] = meta
        a, b = (frames[k] for k in keys)
        assert a["sha256"] != b["sha256"] and a["params"]["manifest"] != b["params"]["manifest"]
        assert all(
            a["params"][k] == b["params"][k]
            for k in ("camera", "rotation_xyz_rad", "lens_mm", "exposure", "seed")
        )
        save(out, "QA_" + name, directory)
        image = directory / ("QA_" + name + ".jpg")
        gallery[image.name] = {"frames": keys, "sha256": sha(image), "bytes": image.stat().st_size}
    (ROOT / "docs/T2_SPECIMENS.json").write_text(
        json.dumps(
            {"test_only": True, "commit": rev, "frames": frames, "gallery": gallery}, indent=2
        )
        + "\n"
    )


if __name__ == "__main__":
    main()
