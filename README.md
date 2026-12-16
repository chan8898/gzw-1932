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

## T6 云端逐帧渲染

[工程验收记录](docs/T6_ACCEPTANCE.md) · [T7 待审清单](docs/T7_QUALITY_BACKLOG.md)

GitHub **Actions → Measured frame farm → Run workflow**。工作流合入默认分支后可用。此次 PR 只验收工程和测试片，未授权全片、正式发布或付费 GPU。GitHub 的 PR 检查只用标准 CPU。原 T5 的两条 LFS 链接为一次性例外。T6 后的大文件由 Actions Artifacts 或获批的 Release 托管。

1. 选择已审核的分支和提交。首次调试建议填 `preset=preview`、`shots=S02`、`variant=both`、`runner=ubuntu-latest`、`max_wall_hours=8`。保留所有开关关闭。农场的 preview 按 960×540、16 spp **逐帧**执行，单镜头也可能耗时很长。只需三帧测量时，在 Cloud 构建对应区域后运行 `source scripts/runtime.sh` 和 `python scripts/plan_render.py benchmark --shots S02 --preset preview`。
2. 全片用 `shots=all`，单镜头重跑填原编号，多个用英文逗号连接，例如 `S02,S07`。子集交付独立 24 fps 中间审片和计划，不拼接非相邻镜头或发布不完整全片。要恢复同一次任务，在 Actions 选择 **Re-run failed jobs**。若改过提交或计划，重新测量并构建。切勿手动混用旧块。
3. `prepare` 执行 pytest、H01–H20、三区重建、确定性、几何构图及重载。每个镜头独立测量首中尾，基准与分块从相同代码重建相应区域。S00、S99 为程序二维图层。使用 `chunk-镜头-起点-终点`，从零计、含起不含止。每块由最慢样本估时，预留启动及编码时间，限制 270 分钟、合计最多 60 块，20 路一批。8 小时是分块波次估算，不含排队、首次安装、基准和最终合成。并发额度较低时按实际槽位重算。
4. `final` 只允许 main 且仓库 Actions 变量 `APPROVED_RENDER_SHA` 精确匹配所有者批准的 40 位提交。默认 1920×1080、64 spp，超预算返回失败。只有经授权选中 `allow_reduce` 才能自动依次试算 48、32 spp，再到 1280×720、32 spp。每档写入计划，仍超预算就停止。帧率始终 24。T8 独立附录完成前，`include_1941=true` 会被拒绝。
5. 失败时先在作业内重试一次。已完成的源帧有独立参数和摘要，无效帧重新渲染。编码校验后删除暂存 PNG。失败缓存按运行号、任务和重试次数隔离。若硬终止、缓存被逐出或产物过期，可能需要从块首或整次重跑。各块、计划和 delivery 产物保存 7 天。完整 delivery 包含所选灰阶或试色净图与字幕版、SRT、13 份联系表、校验报告、计划与文件摘要。未启用正式渲染时可下载测试运行的 Artifacts。
6. 默认 `publish=false`。仅当所有者另行明确批准正式发布，且 `APPROVED_RELEASE_SHA` 与已批准制作的 main 提交相同时，选择 `final`、`all`、`both` 和 `publish=true`，在通过所有验收后自动建草稿、上传并发布 `render-YYYYMMDD-短SHA`。当天同提交标签已存在时不覆盖。按次清除审批变量，避免误触发。仅发布作业有 contents 写权限。
7. 私有仓库先核对 Actions 分钟、存储、并发和费用上限，按实际运行器重测，不按公开仓库额度推算。需 GPU 时必须另获批准，由所有者配置支持 Docker 和 NVIDIA 容器的 Linux larger runner、精确标签 `APPROVED_GPU_RUNNER` 及经核验的官方 Blender 4.3.2 Linux x64 压缩包摘要 `GPU_ARCHIVE_SHA`。手填对应 runner，选择 OptiX，设备不可用时尝试 CUDA。无支持设备、版本或场景摘要不合均终止，绝不自动购买或切换运行器。GPU 路径尚待单独实机验证。

### 分离样片与正式输入

`scripts/assemble.py` 继续只处理 T5 稀疏预览。T6 使用 `scripts/farm_assemble.py`，只消费通过任务清单、摘要及逐帧时间戳检查的中间片。三维各镜头独立渲染，S06 和 S07 重叠处两组输入共享相同时钟及采样种子。二维来源卡按时间线生成。全片 4992 张源帧经 180 帧溶接后为 4812 帧。缺帧即报错。严禁使用 T5 持帧或插帧补齐。原 SPEC、生产画质和历史门槛保持不变。

Cloud 本地复现 5 秒专项时使用干净检出和新建的 `out/farm` 输出区。运行 `source scripts/runtime.sh`、`bash scripts/t4_release.sh`、`python scripts/plan_render.py benchmark --shots S02 --preset preview`、`python scripts/t6_probe.py`、`python scripts/farm_assemble.py`。测试限定 S07 的 [192,312)，不输出全片。不同版本使用独立工作区，勿覆盖既有证据。
