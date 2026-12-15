# AGENTS.md —— 广州湾 1932 证据分级 3D 复原项目

## 你在做什么
用 Blender（bpy）完全程序化地生成 1932 年法属广州湾（今湛江）西营和赤坎的街景，渲染一段约 196 秒的漫游视频，在 GitHub Actions 上分块渲染并自动发布。
**完整规格见 `docs/SPEC.md`，开工前必须通读。** 史实依据是 `docs/research/广州湾城市风貌复原研究.md`。

## 不可违反的规则
1. **史实**：遵守 SPEC 第 4 节的 H01–H20。报告里没有的事实不得补写；未知的一律标 U、参数化，并写进 `NOTES.md`。
2. **画面内不出现任何可读文字**（招牌、门牌、路牌、船名都不行）。文字只允许出现在 S00 / S99 和字幕中。
3. **不能联网下载资产**：agent 阶段没有网络。所有几何、材质和贴图都必须由代码生成。参考图在 `/opt/gzw_refs/`，只能用于对照拼图。
4. **渲染器只用 Cycles**（CPU；GPU 运行器上用 OptiX/CUDA），禁止 EEVEE 和 Workbench。
5. 在 Codex 任务里**只渲染 smoke 或 preview 预设的静帧**，不要尝试渲染整片。
6. `gzw/` 包不能 import bpy；bpy 代码只放在 `gzw_bl/` 和 `scripts/`。
7. 结果必须确定：同一 commit 构建两次，manifest hash 要完全一致。随机数一律用 `gzw/seeds.py`。
8. 不提交大于 5 MB 的文件；`build/`、`out/`、`cache/` 都在 .gitignore 里。预览图放 `previews/`，每张 ≤ 400 KB。
9. 修改 `data/*.yaml` 中证据等级为 A 的尺寸或位置之前，必须先在 NOTES.md 写明理由和出处。

## 常用命令
```bash
bash scripts/doctor.sh                                   # 环境自检
pytest -q                                                # 纯 Python 测试
python -m gzw.validate --year 1932                       # 史实校验（数据层）
blender -b --factory-startup -P scripts/build_scene.py -- --region xiying --year 1932 --out build/xiying_1932.blend
blender -b --python-exit-code 1 -P tests_blender/run_all.py -- --year 1932     # 几何、尺寸、构图测试
blender -b build/xiying_1932.blend -P scripts/render_shot.py -- --shot S02 --preset preview --frames key
python scripts/contact_sheet.py --shot S02
```

## 每个任务的完成标准
- 上面的测试和校验全部通过（新增功能必须附带测试）。
- 改动涉及的镜头都更新了 `previews/` 下的联系表和证据着色图。
- 在 `NOTES.md` 追加本次新增的估算值、U 参数和偏离 SPEC 的地方。
- PR 描述列出：完成了什么、测试结果、预览图路径、遗留问题。
