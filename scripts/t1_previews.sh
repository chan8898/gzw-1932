#!/usr/bin/env bash
# T1 diagnostics only. Run from this checkout, with cached CPU dependencies.
set -euo pipefail
cd "$(dirname "$0")/.."
source scripts/runtime.sh
mkdir -p build out/log
for region in xiying xichi_road chikan; do
    blender -b --factory-startup -t 4 --python-exit-code 1 -P scripts/build_scene.py -- \
        --region "$region" --year 1932 --out "build/${region}_1932.blend" | tee "out/log/build_$region.log"
done

render_t1_frames() {
    local region=$1 shot=$2 mode=$3 frames=$4 preset=${5:-preview}
    blender -b "build/${region}_1932.blend" -t 4 --python-exit-code 1 -P scripts/render_shot.py -- \
        --shot "$shot" --mode "$mode" --frames "$frames" --preset "$preset" \
        | tee "out/log/${region}_${shot}_${mode}_${preset}.log"
}
render_t1_frames xiying S02 white end smoke
render_t1_frames chikan S05 white middle smoke
render_t1_frames xichi_road S04a gray middle smoke
render_t1_frames xiying S02 white key
render_t1_frames xiying S02 evidence end
python scripts/contact_sheet.py --shot S02
render_t1_frames chikan S05 white key
render_t1_frames chikan S05 evidence middle
python scripts/contact_sheet.py --shot S05
for region in xiying xichi_road chikan; do
    render_t1_frames "$region" QA white key
done
python scripts/contact_sheet.py --shot QA
render_t1_frames chikan S07 white end
python scripts/ref_compare.py --shot S02
python scripts/ref_compare.py --shot S07
python scripts/t1_record.py
