#!/usr/bin/env bash
# Run after t3_street.sh, on the same checkout. Store logs outside Git.
set -euo pipefail
cd "$(dirname "$0")/.."
source scripts/runtime.sh
mkdir -p out/log build/t3-repeat
bash scripts/doctor.sh | tee out/log/t3-doctor.log
python -m gzw.validate --year 1932 | tee out/log/t3-validate.log
pytest -q --junitxml=out/t3-regression.xml | tee out/log/t3-python.log
B=(blender -b --factory-startup -t 4 --python-exit-code 1)
for region in xiying xichi_road chikan; do
    file="${region}_1932.blend"
    "${B[@]}" -P scripts/build_scene.py -- --region "$region" --year 1932 --out "build/t3-repeat/$file" | tee "out/log/t3-repeat-$region.log"
    cmp "build/${region}_manifest.json" "build/t3-repeat/${region}_manifest.json"
    if [[ $region != xiying ]]; then
        "${B[@]}" "build/$file" -P scripts/t3_region_probe.py | tee "out/log/t3-probe-$region.log"
    fi
done
"${B[@]}" -P tests_blender/run_all.py -- --year 1932 | tee out/log/t3-tests.log
"${B[@]}" -P scripts/t3_plates.py | tee out/log/t3-plates.log
python scripts/t3_gallery.py
