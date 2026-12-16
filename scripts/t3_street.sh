#!/usr/bin/env bash
# T3 actual preview frames only. Rebuild the owner-approved version independently.
set -euo pipefail
cd "$(dirname "$0")/.."
source scripts/runtime.sh
mkdir -p build/t2 out/log
base=05de7b7281aa3415ab95e2e59bb50411d9ef7277
tmp=$(mktemp -d)
git archive "$base" scripts gzw gzw_bl data | tar -x -C "$tmp"
B=(blender -b --factory-startup -t 4 --python-exit-code 1)
for region in xiying xichi_road chikan; do
    "${B[@]}" -P scripts/build_scene.py -- --region "$region" --year 1932 --out "build/${region}_1932.blend" | tee "out/log/t3-$region.log"
done
"${B[@]}" build/xiying_1932.blend -P scripts/t3_frames.py | tee out/log/t3-street.log
"${B[@]}" -P "$tmp/scripts/build_scene.py" -- --region xiying --year 1932 --out build/t2/xiying_1932.blend
"${B[@]}" build/t2/xiying_1932.blend -P scripts/t3_frames.py -- before
