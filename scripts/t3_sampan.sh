#!/usr/bin/env bash
# Rebuild the reviewed boat separately. Do not change branches or any regional scene.
set -eo pipefail
cd "$(dirname "$0")/.."
source scripts/runtime.sh
base=64c559f956c701d78fa97204ec198923fd04207d
old=$(mktemp -d)
trap 'rm -rf -- "$old"' EXIT
git archive "$base" gzw gzw_bl data scripts | tar -x -C "$old"
cp scripts/t3_sampan.py "$old/scripts/"
blender -b --factory-startup -t 4 --python-exit-code 1 -P "$old/scripts/t3_sampan.py" -- Before "$base"
mkdir -p out/T3_scull/xiying
cp "$old"/out/T3_scull/xiying/Before* out/T3_scull/xiying/
blender -b --factory-startup -t 4 --python-exit-code 1 -P scripts/t3_sampan.py -- After "$(git rev-parse HEAD)"
python scripts/t3_sampan_gallery.py
