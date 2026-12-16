#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
source scripts/runtime.sh
echo "开发和 CPU 预览基线 Blender $BLENDER_VERSION 已获批准，正式生产基线未获批准"
/usr/bin/blender --version | grep -Fx "Blender $BLENDER_VERSION"
test "$(dpkg --print-architecture)" = amd64
for package in blender blender-data; do
    version=$(dpkg-query -W -f='${Version}' "$package")
    echo "$package $version"
    test "$version" = "$DEB_VERSION"
done
echo "$BLENDER_SHA256  /usr/bin/blender" | sha256sum -c -
echo "$OIDN_BIN_SHA256  $OIDN" | sha256sum -c -
"$DEV" -m pip check
"$DEV" -c 'import sys, yaml, jsonschema, PIL, numpy, pytest, OpenEXR; assert sys.version_info[:2] == (3, 12)'
/usr/bin/blender -b --factory-startup --python-exit-code 1 --python-expr '
import bpy, os, sys, yaml, jsonschema, numpy
assert bpy.app.version == tuple(map(int, os.environ["BLENDER_VERSION"].split(".")))
assert bpy.app.build_options.cycles
prefs = bpy.context.preferences.addons["cycles"].preferences
prefs.refresh_devices()
assert any(d.type == "CPU" for d in prefs.devices)
assert bpy.context.scene.cycles.device == "CPU"
print("bpy", bpy.app.version_string)
jsonschema.validate(yaml.safe_load("year: 1932"), {"properties":{"year":{"const":1932}}})
print("Cycles CPU", bpy.app.binary_path, bpy.app.version_string, sys.version)
'
echo "External OIDN $OIDN_VERSION"
"$OIDN" --list_devices | grep -F 'Type: CPU'
ffmpeg -hide_banner -filters 2>/dev/null | grep -F ' subtitles '
ffmpeg -hide_banner -encoders 2>/dev/null | grep -F ' libx264 '
for family in 'Noto Sans CJK SC' 'Noto Serif CJK SC'; do
    fc-match -f '%{family}\n' "$family" | grep -F "$family"
done
for ref in S-P01_wharf.jpg S-P02_government_house.jpg S-P03_chinese_area.jpg S-P04_chamber.jpg S-M05_map_1931.png; do
    [[ -s /opt/gzw_refs/$ref ]] || echo "可选对照图缺失 $ref"
done
