#!/usr/bin/env bash
# Only entered for the explicitly approved GPU label. Debian CPU build remains the default.
set -euo pipefail
source scripts/runtime.sh
file="blender-$BLENDER_VERSION-linux-x64.tar.xz"
[[ "$GPU_ARCHIVE_SHA" =~ ^[a-f0-9]{64}$ ]]
if [[ ! -e "cache/$file" ]]; then
  curl -fsSL --retry 3 "https://download.blender.org/release/Blender4.3/$file" -o "cache/$file"
fi
echo "$GPU_ARCHIVE_SHA  cache/$file" | sha256sum -c -
mkdir -p cache/gpu
tar -xf "cache/$file" -C cache/gpu --strip-components=1
py=cache/gpu/4.3/python/bin/python3.11
"$py" -m ensurepip
"$py" -m pip install --only-binary=:all: pyyaml jsonschema
echo "$PWD/cache/gpu" >> "$GITHUB_PATH"
