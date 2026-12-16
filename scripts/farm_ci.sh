#!/usr/bin/env bash
set -eo pipefail
source scripts/runtime.sh
python -m pytest -q
python -m gzw.validate --year 1932
for r in xiying xichi_road chikan; do
  blender -b --factory-startup -t 4 --python-exit-code 1 -P scripts/build_scene.py -- --region "$r" --year 1932 --out "build/${r}_1932.blend"
done
python scripts/plan_render.py smoke
