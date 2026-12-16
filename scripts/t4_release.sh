#!/usr/bin/env bash
# One fail-fast normal build and acceptance path. No trial constructor or renders.
set -eo pipefail
cd "$(dirname "$0")/.."
source scripts/runtime.sh
mkdir -p out/T4M/log
bash scripts/doctor.sh | tee out/T4M/log/doctor
python -m gzw.validate --year 1932 | tee out/T4M/log/validate
python -m pytest -q --junitxml=out/T4M/results.xml | tee out/T4M/log/pytest
for region in chikan xichi_road xiying; do
    blender -b --factory-startup -t 4 --python-exit-code 1 -P scripts/build_scene.py -- \
        --region "$region" --year 1932 --out "build/${region}_1932.blend" | tee "out/T4M/log/$region"
done
blender -b build/chikan_1932.blend -t 2 --python-exit-code 1 -P tests_blender/t4_required.py | tee out/T4M/log/gate
blender -b --factory-startup -t 3 --python-exit-code 1 -P tests_blender/run_all.py -- --year 1932 | tee out/T4M/log/full
echo "PASS T4 release · 1932 D"
