#!/usr/bin/env bash
# Only CPU stills. Extract the approved T1 tree to reconstruct the authentic before views.
set -euo pipefail
cd "$(dirname "$0")/.."
source scripts/runtime.sh
mkdir -p build/t1 out/log
base=744b3d99b16eec83dbf851d067bbdb0bd399a21b
tmp=$(mktemp -d)
git archive "$base" scripts gzw gzw_bl data | tar -x -C "$tmp"
B=(blender -b --factory-startup -t 4 --python-exit-code 1)
"${B[@]}" -P "$tmp/scripts/build_scene.py" -- --region xiying --year 1932 --out build/t1/xiying_1932.blend | tee out/log/t2-before-build.log
for region in xiying xichi_road chikan; do
    "${B[@]}" -P scripts/build_scene.py -- --region "$region" --year 1932 --out "build/${region}_1932.blend" | tee "out/log/t2-build-$region.log"
done
"${B[@]}" build/xiying_1932.blend -P scripts/t2_frames.py -- | tee out/log/t2-frames.log
"${B[@]}" build/t1/xiying_1932.blend -P scripts/t2_frames.py -- --before | tee out/log/t2-before.log
# Rebuild the version submitted for review, independently of T1 and current geometry.
review=05e6b6f83d9fec60ac06b22f661a3bff38336e2f
reviewdir=$(mktemp -d)
mkdir -p build/review
git archive "$review" scripts gzw gzw_bl data | tar -x -C "$reviewdir"
"${B[@]}" -P "$reviewdir/scripts/build_scene.py" -- --region xiying --year 1932 --out build/review/xiying_1932.blend | tee out/log/review-build.log
"${B[@]}" build/review/xiying_1932.blend -P scripts/t2_inspect.py -- before | tee out/log/review-before.log
"${B[@]}" build/xiying_1932.blend -P scripts/t2_inspect.py -- after | tee out/log/review-after.log
python scripts/t2_gallery.py
