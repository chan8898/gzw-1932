"""Cloud-only S05 input preparation. Never fetch a mutable ref, code, or redirects."""

import argparse
import sys
from hashlib import sha256
from pathlib import Path
from urllib.request import HTTPRedirectHandler, build_opener

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from gzw.r2_human import DERIVATIVE, INPUTS, REPO, UPSTREAM, encode, fit, inputs, verify


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise ValueError("Unexpected upstream redirect")


def store(cache, digest, raw):
    path = cache / digest
    if path.is_symlink():
        raise ValueError("symlink")
    if path.exists():
        if path.read_bytes() != raw:
            raise ValueError("corrupt cache")
    else:
        with path.open("xb") as f:
            f.write(raw)


def prepare(cache, fetch):
    cache.mkdir(parents=True, exist_ok=True)
    if fetch:
        client = build_opener(NoRedirect())
        for key, (size, digest) in INPUTS.items():
            url = f"https://raw.githubusercontent.com/{REPO}/{UPSTREAM}/{key}"
            with client.open(url, timeout=30) as response:
                raw = response.read(size + 1)
            verify(key, raw)
            store(cache, digest, raw)
            print(key, len(raw), digest)
    mesh = fit(inputs(cache))
    raw = encode(mesh)
    h = sha256(raw).hexdigest()
    if h != DERIVATIVE:
        raise ValueError("fit has changed")
    store(cache, h, raw)
    print("body-only", len(mesh["vertices"]), len(mesh["faces"]), len(raw), h)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--fetch", action="store_true", help="explicit approved Cloud setup only"
    )
    parser.add_argument("--cache", type=Path, default=ROOT / "cache/T7A_R2/sha256")
    args = parser.parse_args()
    prepare(args.cache, args.fetch)
