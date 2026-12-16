#!/usr/bin/env bash
set -eo pipefail
cd "$(dirname "$0")/.."
source scripts/runtime.sh
mkdir -p out/T4A/log
blender -b --factory-startup -t 2 --python-exit-code 1 -P tests_blender/trial_canopy.py >out/T4A/log/canopy 2>&1
for region in CH AH; do
    blender -b "build/T4A/$region/isolated.blend" -t 3 --python-exit-code 1 -P scripts/t4a_frames.py -- canopy >"out/T4A/$region.log" 2>&1
done
