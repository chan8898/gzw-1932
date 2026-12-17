"""Separate false colour diagnostic. Never used for contribution or beauty review."""

import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t7a_r2_frame import ROOT, assemble, audit, bpy, sha

out = ROOT / "out/T7A_R2"
s = bpy.context.scene
lib, cast = assemble(s, None)
assert audit(s, lib, cast) == json.loads((out / "owner288/binding.json").read_text())
assert s.frame_current == 288
for obj in s.objects:
    if obj.type != "MESH" or obj.hide_render:
        continue
    form = obj["form"]
    key = "form." + form
    if "tree" in obj and obj["surface"] != "bark":
        key += "." + obj["surface"]
    for slot in obj.material_slots:
        slot.link = "OBJECT"
        slot.material = bpy.data.materials[key]
s.cycles.device = "CPU"
s.cycles.samples = 16
s.cycles.max_bounces = 4
s.cycles.use_adaptive_sampling = False
s.render.resolution_x = 960
s.render.resolution_y = 540
s.render.resolution_percentage = 100
s.render.use_motion_blur = True
s.render.motion_blur_shutter = 0.5
s.render.image_settings.file_format = "PNG"
s.render.image_settings.color_mode = "RGB"
s.render.image_settings.color_depth = "8"
target = out / "form288.png"
assert not target.exists()
s.render.filepath = str(target)
if bpy.ops.render.render(write_still=True) != {"FINISHED"}:
    raise RuntimeError("diagnostic")
print("FORM 288 960x540 16 Cycles CPU", sha(target))
