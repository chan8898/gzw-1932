#!/usr/bin/env bash
set -eo pipefail
cd "$(dirname "$0")/.."
source scripts/runtime.sh
mkdir -p out/T4A
for batch in C survey views motion; do
    file=build/T4A/11.0/isolated.blend
    if [[ "$batch" == C ]]; then file=build/chikan_1932.blend; fi
    blender -b "$file" -t 4 --python-exit-code 1 -P scripts/t4a_frames.py -- "$batch" | tee "out/T4A/$batch.log"
done
