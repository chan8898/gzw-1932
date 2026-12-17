"""Use a private copy of the real locked inputs. Never mutate the approved cache."""

import tempfile
import shutil
from pathlib import Path
from t7a_r2_surfaces import CACHE, verify, ROOT
from t7a_r2_body_setup import prepare


def check():
    with tempfile.TemporaryDirectory(dir=ROOT / "out") as tmp:
        dest = Path(tmp) / "input"
        shutil.copytree(CACHE, dest)
        rows = verify(dest)

        def reject(label):
            try:
                verify(dest)
            except (FileNotFoundError, ValueError):
                print("REJECT", label)
            else:
                raise AssertionError(label)

        for row in rows:
            file = dest / row["original_sha256"]
            original = file.read_bytes()
            file.unlink()
            reject("missing " + row["asset_id"])
            file.write_bytes(bytes([original[0] ^ 1]) + original[1:])
            reject("wrong byte " + row["asset_id"])
            file.unlink()
            file.symlink_to(CACHE / file.name)
            reject("symlink " + row["asset_id"])
            file.unlink()
            file.write_bytes(original)
        for index in (0, -1):
            path = dest / rows[index]["license_sha256"]
            data = path.read_bytes()
            path.write_bytes(b"CC0")
            reject("invalid legal evidence " + rows[index]["asset_id"])
            path.write_bytes(data)
        derivative = dest / rows[-1]["derivative_sha256"]
        derivative.unlink()
        reject("missing body fit")
        prepare(dest, False)
        assert verify(dest) == rows == verify(CACHE)
        print("PASS restored independently after 84 actual mutations")


if __name__ == "__main__":
    check()
