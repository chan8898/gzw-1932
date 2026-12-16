# 广州湾 1932 · 证据分级历史城市风貌复原

[T4 正式迁移与连续预览](docs/T4_MIGRATION.md) · [所有者裁决及规格修订](docs/T4_OWNER_DECISION.md) · [全量复验记录](docs/T4M_TESTS.txt)

当前赤坎默认使用 D 推测性复原布局。13 镜头、17 条字幕，24 fps，净长 200.5 秒。原规格、T4_REQUIRED 以及 C、A、D 试验报告按当时状态存档，现行差异以裁决文件为准。运行 `bash scripts/t4_release.sh` 可从标准入口构建三区并执行发布检查，不渲染成片。

[打开 T3 西营街景手机验收与三秒跟拍](docs/T3_ACCEPTANCE.md) · [逐帧记录](docs/T3_RENDER_RECORD.json)

[打开 T2 西营地标手机图集与验收报告](docs/T2_ACCEPTANCE.md) · [逐帧记录](docs/T2_RENDER_RECORD.json) · [T4 强制解决清单](docs/T4_REQUIRED.md)

[打开 T1 手机图集与验收报告](docs/T1_ACCEPTANCE.md) · [查看逐帧记录](docs/T1_RENDER_RECORD.json)

主片以 1932 年为唯一年份，按西营、西赤路、赤坎分区。T1 提供 Blender 白模、材质和证据视图，仅供阶段验收。地块尚未配准，未制作成片。

## 在 Codex Cloud 复验

在仓库根目录使用 Bash。所有者已批准 Blender 4.3.2 用于开发和 CPU 预览，正式生产基线仍待审。当前云环境已安装相应依赖。首次配置同类云实例时可执行 `bash scripts/install_cpu_trial.sh`，要求 Debian 13 amd64 预装指定 Blender、FFmpeg、Noto CJK 和 Python 3.12。运行期不下载资产。

```bash
source scripts/runtime.sh
bash scripts/doctor.sh
pytest -q
python -m gzw.validate --year 1932
```

- 环境自检会核对 CLI、内嵌 bpy、Cycles、独立 OIDN、外部 Python、libass、x264、中文字体及可选参考图。开发和 CPU 预览配置与原 4.2 LTS 安装路径分开，4.2 安装保持暂停，详见[版本审议](docs/BLENDER_REVIEW.md)。
- 校验失败返回非零，诊断写入 `out/validation_report.md`。仅成功时生成 `out/timeline.json`，用从 0 开始、左闭右开的帧区间。可用 `--data 目录 --out 目录` 隔离测试数据与结果。
- 纯 Python 代码在 `gzw/`，无需导入 bpy。Blender 代码在 `gzw_bl/` 和 `scripts/`，几何测试在 `tests_blender/`。构建、输出和依赖缓存分别使用忽略目录 `build/`、`out/`、`cache/`。

## T3 西营街景复验

[手机图集与验收报告](docs/T3_ACCEPTANCE.md) · [逐帧记录](docs/T3_RENDER_RECORD.json) · [测试记录](docs/T3_TEST_RESULTS.txt)

在包含 PR #3 历史的完整云端检出中运行。第一步独立重建 T2，并渲染西营四个镜头的首中尾帧与证据图。第二步进行三区复建、保存重载和全量测试，制作独立试件、动作图版与三秒跟拍。所有原帧均为 Cycles CPU 静帧。道具试件与区域成本探针单独存储，避免把后续阶段物件写入实景。

```bash
source scripts/runtime.sh
bash scripts/t3_street.sh
bash scripts/t3_verify.sh
```

## T2 西营地标复验

使用保留 T1 与 PR #3 审核基线 05e6b6f 提交历史的完整检出。先运行上述自检、pytest 和校验。下面的命令从获批版本重建 T1 白模，构建当前三区，只渲染 T2 验收静帧和同机位对照，并运行包含 S02、S03c 的 Blender 回归。

```bash
bash scripts/t2_previews.sh
blender -b --factory-startup -t 4 --python-exit-code 1 -P tests_blender/run_all.py -- --year 1932
blender -b build/xiying_1932.blend -t 4 --python-exit-code 1 -P scripts/search_s02.py
blender -b build/xiying_1932.blend -t 4 --python-exit-code 1 -P scripts/t2_view_audit.py
blender -b --factory-startup -t 4 --python-exit-code 1 -P scripts/t2_specimens.py
python scripts/t2_test_plates.py
```

近景、证据图、联系表和前后对照在 `previews/T2/`。搜索和抽查只打印结果，不改机位。最后两条命令只生成独立试件静帧及图版，参数记录见 [T2 试件](docs/T2_SPECIMENS.json)。地图未配准，建筑精度和未核事项见 NOTES。

## T1 静帧复验

以下旧版命令仅适用于单独检出的 T1 提交 `744b3d99b16eec83dbf851d067bbdb0bd399a21b`，以免覆盖已归档的 T1 图集。

先执行上面的自检与数据校验。完整复验会重建三区、生成三张 smoke、十二张 preview 静帧、发布十一张 JPEG 至 `previews/T1/`，并更新逐帧记录。检查提交号时请使用干净的源码检出。

```bash
bash scripts/t1_previews.sh
blender -b --factory-startup -t 4 --python-exit-code 1 -P tests_blender/run_all.py -- --year 1932
```

单区示例可在同一 Bash 环境运行。

```bash
blender -b --factory-startup -t 4 --python-exit-code 1 -P scripts/build_scene.py -- --region xiying --year 1932 --out build/xiying_1932.blend
blender -b build/xiying_1932.blend -t 4 --python-exit-code 1 -P scripts/render_shot.py -- --shot S02 --preset preview --mode white --frames key
blender -b build/xiying_1932.blend -t 4 --python-exit-code 1 -P scripts/render_shot.py -- --shot S02 --preset preview --mode evidence --frames end
python scripts/contact_sheet.py --shot S02
```

模式为 white、evidence、gray、trial。帧选项为 key、start、middle、end。key 对 preview 取首中尾，对 smoke 取一帧。QA 仅输出单张正交验收视图。渲染器会校验重载的场景与数据，参数、提交、manifest 和 PNG 校验和一致时跳过已有帧，加 `--force` 可重算。各区域 manifest 写入 `build/<region>_manifest.json`，含对象、包围盒、变换、三角面数及几何哈希。无正式渲染入口。

## 数据与证据

八份 YAML 使用 [JSON Schema 2020-12](data/schema.json)。`sources_index.yaml` 的行号指向[原研究报告](docs/research/广州湾城市风貌复原研究.md)，保留原报告的查阅状态和限制。编号在来源表与对象表中分属不同命名空间。每个区域对象按存在、形制、尺寸、颜色、位置分别判级。布置组表达数量或范围，不能当作单体实测清单。

坐标为各区域局部米制，东、北、上依次为正轴。物体 z 为地形偏移，镜头 z 为眼高。正立面默认指向局部 +Y。GeoJSON 接口接收已投影并对齐至局部坐标的 Point、LineString、Polygon，以对象 ID 建索引，暂不自动改写数据。全局种子与对象 ID 生成独立随机流。

[规格](docs/SPEC.md) · [分阶段任务](docs/CODEX_TASKS.md) · [估算和冲突](NOTES.md) · [T0 验收](docs/T0_ACCEPTANCE.md) · [协作规则](AGENTS.md)

### T5 低清样片

[审片报告与逐镜图版](docs/T5_ACCEPTANCE.md) · [测试记录](docs/T5_TESTS.txt) · [渲染记录](docs/T5_RENDER.json)

在配好 Blender 4.3.2、OIDN、Noto CJK、带 libass 的 FFmpeg 和项目 Python 环境的干净检出中运行 `bash scripts/t5_review.sh`。脚本按顺序重建三区、复验 D、检查转场并生成审片材料。会刷新本地预览图和渲染记录。若已有本次完整且校验一致的预览帧，可在 `source scripts/runtime.sh` 后依次运行 `python scripts/assemble.py`、`python scripts/t5_video_check.py` 和 `python scripts/t5_gallery.py`。

`out/animatic.mp4` 是 12 fps 的抽帧全长审片。`out/gzw_1932_{bw,color}[_sub].mp4` 是同批素材按 24 fps 时间线输出的灰阶、试色及中文字幕低清版本。`out/T5/S06-S07.mp4` 单独检验连续 5 秒运动。审片下载由 Git LFS 托管，未安装 LFS 时可从报告点开下载。正式成片规格见原 SPEC 及已批准的 T4 修订。
