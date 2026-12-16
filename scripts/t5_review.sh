#!/usr/bin/env bash
# Rebuild and replay the T5 preview in a clean checkout. No farm or production jobs.
set -eo pipefail
cd "$(dirname "$0")/.."
source scripts/runtime.sh
mkdir -p out/T5/log previews/T5
bash scripts/t4_release.sh
blender -b --factory-startup -t 2 --python-exit-code 1 -P tests_blender/t5_journey.py | tee out/T5/log/journey
function review_plates {
    blender -b "build/${1}_1932.blend" -t 4 --python-exit-code 1 -P scripts/t5_frames.py -- "$2" > "out/T5/log/$1.$2" 2>&1
}
review_plates chikan seam
python scripts/t5_seam.py | tee out/T5/log/transition
for region in chikan xichi_road xiying; do
    review_plates "$region" sheets
    review_plates "$region" animatic
done
review_plates xichi_road details
blender -b --factory-startup -t 2 --python-exit-code 1 -P tests_blender/t5_sources.py | tee out/T5/log/sources
python scripts/assemble.py
python scripts/t5_video_check.py | tee out/T5/log/video
python scripts/t5_gallery.py | tee out/T5/log/gallery
