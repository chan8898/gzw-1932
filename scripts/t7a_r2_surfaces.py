"""Offline by default. Only explicit setup may fetch the reviewed JPEGs and CC0 text."""

import argparse
import json
import re
import sys
from pathlib import Path
from urllib.request import Request, build_opener
from hashlib import sha256

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from gzw.r2_intake import intake, sha
from scripts.t7a_r2_body_setup import NoRedirect, store, prepare

CACHE = ROOT / "cache/T7A_R2/sha256"
LOCK = ROOT / "docs/T7A_R2_SURFACE_LOCK.json"
PIN = "d5ec8bdca1243baa2f67eb0f7ec3ef37b5f0b645b9460989897019e55e5b429b"


def catalog():
    if sha(LOCK) != PIN:
        raise ValueError("asset lock changed")
    return json.loads(LOCK.read_text())


def verify(cache):
    lock = catalog()
    errors = intake(
        dict(lock, assets=[r for r in lock["assets"] if r["category"] != "soil"]), cache
    )
    for r in lock["assets"]:
        f = cache / r["original_sha256"]
        if f.is_symlink() or sha(f) != f.name:
            errors.append(f.name)
    if errors:
        raise ValueError(errors)
    return lock["assets"]


def fetch(cache):
    from PIL import Image
    from io import BytesIO

    client = build_opener(NoRedirect())

    def get(url, size, digest):
        with client.open(
            Request(
                url,
                headers={
                    "User-Agent": "GZW1932/1.0 (https://github.com/chan8898/gzw-1932; historical reconstruction)"
                },
            ),
            timeout=60,
        ) as response:
            data = response.read(size + 1)
        if len(data) != size or sha256(data).hexdigest() != digest:
            raise ValueError(url)
        print(size, digest, url, flush=True)
        return data

    prepare(cache, True)
    first = catalog()["assets"][0]
    store(
        cache,
        first["license_sha256"],
        get(first["license_url"], first["license_bytes"], first["license_sha256"]),
    )
    for r in catalog()["assets"]:
        if r["category"] == "body":
            continue
        url = r["download_source"]
        if not re.fullmatch(
            r"https://dl\.polyhaven\.org/file/ph-assets/Textures/jpg/2k/\w+/\w+\.jpg",
            url,
        ):
            raise ValueError(url)
        data = get(url, r["original_bytes"], r["original_sha256"])
        im = Image.open(BytesIO(data), formats=["JPEG"])
        if (
            list(im.size) != r["dimensions"]
            or max(im.size) > 2052
            or not data.endswith(b"\xff\xd9")
        ):
            raise ValueError(url)
        im.load()
        store(cache, r["original_sha256"], data)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--fetch", action="store_true")
    p.add_argument("--cache", type=Path, default=CACHE)
    args = p.parse_args()
    if args.fetch:
        fetch(args.cache)
    print(PIN, len(verify(args.cache)), "verified")
