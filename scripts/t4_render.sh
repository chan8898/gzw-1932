#!/usr/bin/env bash
set -eo pipefail
cd "$(dirname "$0")/.."
source scripts/runtime.sh
mkdir -p out/T4
for batch in survey street details motion landings; do
    blender -b build/chikan_1932.blend -t 4 --python-exit-code 1 -P scripts/t4_frames.py -- "$batch" | tee "out/T4/$batch.log"
done
