# Codex 云端执行手册：按顺序提交的任务提示词

## 一、准备（只做一次）
1. 新建 GitHub 仓库，**建议设为公开**：公开仓库的标准运行器是 4 vCPU / 16 GB，免费且不限分钟数。私有仓库的标准运行器只有 2 vCPU，且每月只有 2,000 分钟免费额度，大概率渲染不完，见第三节。
2. 把本包的内容放到仓库根目录，再把研究报告放到 `docs/research/广州湾城市风貌复原研究.md`，然后提交并推送。
3. 在 Codex 中为这个仓库新建云端环境：
   - **Setup script** 填：`bash scripts/install_deps.sh`
   - **Agent internet access** 保持 Off（不需要联网，所有资产都由代码生成）
   - 如果自动解析 Blender 下载地址失败，在环境变量里设置 `BLENDER_URL`，填 Blender 4.2 LTS 的 Linux x64 压缩包地址。
4. 第一个任务（T0）会检查环境。之后每个任务都在上一个 PR **合并后**再提交，不要并行。

## 二、任务提示词（逐条复制到 Codex，一次一条）

### T0 · 骨架、数据与校验器
```
阅读 AGENTS.md 和 docs/SPEC.md 全文。本任务只做骨架和数据，不建模。
1. 按 SPEC 第 2 节建立目录结构、.gitignore、README.md、NOTES.md、scripts/doctor.sh（检查 blender、ffmpeg+libass、Noto CJK 字体、/opt/gzw_refs）。
2. 编写 data/schema.json（SPEC 第 5.1 节），以及 data/common.yaml、forbidden.yaml、xiying_1932.yaml、xichi_road_1932.yaml、chikan_1932.yaml、shots_1932.yaml、subtitles_zh.yaml：把 SPEC 第 6、8、9、11 节的全部对象、坐标、尺寸、证据等级、来源编号、镜头和字幕逐项录入，不能遗漏。
3. 从研究报告的表格中整理 data/sources_index.yaml（所有 E、S、B、R、V 编号及其一句话说明）。
4. 实现 gzw/：schema.py、model.py、validate.py（SPEC 第 14 节的数据层规则全部实现）、timing.py（全片时间轴，扣除转场重叠）、geo.py（罗盘方位与坐标换算、GeoJSON 覆盖接口）、sun.py、seeds.py。
5. 写 pytest：schema 校验；每条 H 规则至少一个"应通过"和一个"应报错"的用例（往数据里注入 NANHUA、门牌、离岸 100 m 的轮船等）；timing 总时长；sun.py 对照 SPEC 第 10 节的数值。
6. 运行 doctor.sh、pytest 和 validate，在 PR 里贴出结果。
```

### T1 · Blender 基础：地形、道路、水体、天空、材质库、证据视图
```
阅读 AGENTS.md 和 docs/SPEC.md 第 3、6、9、10、12.1、14、16 节。
1. 实现 gzw_bl/scene.py、units.py、terrain.py、roads.py（路面分区：青石板、碎石黄泥河沙、明渠；两侧石砌明沟）、water.py（浅滩海水和泥滩，tide 参数）、sky.py（Nishita 天空加太阳灯，由 gzw/sun.py 驱动；用 mist pass 做大气透视）、materials.py（SPEC 第 9 节的全部程序化材质和老化遮罩，每种材质都有灰阶版和试色版参数）、evidence_view.py、lod1_block.py。
2. 实现 scripts/build_scene.py：为三个区域生成白模和地面，输出 manifest（SPEC 第 2 节）。
3. 实现 scripts/render_shot.py 的 smoke 和 preview 预设（只用 Cycles CPU），以及 scripts/contact_sheet.py。
4. 加 tests_blender/：同一 commit 构建两次，manifest hash 一致；路宽和地面标高符合 SPEC。
5. 为 S02、S05 的近似机位各渲染一张白模预览和一张证据着色图，放进 previews/。
```

### T2 · 西营地标
```
阅读 docs/SPEC.md 第 6.1、7.1–7.6、11.0 节。
1. 实现 gov_house.py（B01，朝南，带弧形大台阶、双侧小弧梯、两层通长花栏外廊、钟楼）、residence_veranda.py（B02）、arcade_barrack.py（B03）、bank.py（B06，五座花岗岩拱券）、church_gothic.py（B05）、courtyard_wall.py，以及西营的 LOD1 填充。
2. 每个生成器都在 tests_blender/ 里做尺寸断言（SPEC 第 14 节"尺寸断言"）。U 参数全部写进 NOTES.md。
3. 实现 tests_blender/test_composition.py 中 S02 和 S03c 的构图测试（SPEC 第 11.0 节）；按需在允许范围内自动搜索机位，并回写 yaml。
4. 输出 S02 定格帧、S03b 和 S03c 末帧的 preview 图和证据图；如果 /opt/gzw_refs/S-P02_government_house.jpg 存在，用 scripts/ref_compare.py 生成并排对照图。
```

### T3 · 植被、道具、载具、人物
```
阅读 docs/SPEC.md 第 8 节和第 16 节。
1. 实现 vegetation/lsystem.py、terminalia.py（分层水平轮生枝）、banyan.py（含气根和"依墙"变体）、palm.py、shrub.py；叶片贴图用程序化方式烘焙，全部实例化。
2. 实现 props/ 下的全部载具和道具（SPEC 第 8.2 节表格）。车轮转速要和位移匹配；轮船、船只、招牌一律无字。
3. 实现 people.py（程序化骨架加走路、挑担、拉车、静立、蹲坐动作，SPEC 第 8.3 节的服饰）和 crowd.py（路径生成与简单避让，各镜头的人数区间）。
4. 布置西营的行道树、电杆、人群和黄包车；更新 S02 的预览。检查性能：记录单区域内存峰值和三角面数，写进 NOTES.md。
```

### T4 · 赤坎
```
阅读 docs/SPEC.md 第 6.3、7.7–7.10、11.0 节。
1. 实现两级阶地地形和坎边挡墙；实现 shophouse_old.py（大通街铺屋）、pier_steps.py（P04、P05 用实测参数，其余做巷口加 LOD1）、temple_wall.py（双清庵红墙和庵）、chamber_clocktower.py（B08）、qilou.py（参数化骑楼，含趟栊门、木百叶、灰塑女儿墙、空白招牌，至少 6 种灰塑图案），以及三民片区的 LOD1–2 填充。
2. 布置赤坎的人群、黄包车、手推车、挑担者和古榕。
3. 几何测试：P04 落差和级数、B08 檐高和钟亭顶、H05（古码头无水）、H07。实现 S07 构图测试。
4. 输出 S05、S06、S07 的 preview 和证据图；如果 /opt/gzw_refs/S-P04_chamber.jpg 存在，生成对照图。
```

### T5 · 西赤路、海面、全部镜头、字幕与片头片尾
```
阅读 docs/SPEC.md 第 6.2、11、11.1、12.2 节。
1. 建成西赤路区域（红土田、村落 LOD1、砖窑、鱼塘、公共汽车加淡尘、高脚牛车）；建成 S01 海面（锚泊轮船离岸 ≥ 500 m、舢板、平底帆船、薄雾中的低平岸线）。
2. 按 SPEC 第 11 节实现全部摄像机路径（Bezier 加 ease、步行颠簸、S06 颠簸与台阶同步、lens shift）。
3. 实现 make_map.py（S00 示意地图和 S04b 插图，图上注明"示意图"）、make_titles.py（S99）、make_subtitles.py（生成 srt）、assemble.py 和 grade.py（转场、灰阶/试色调色、颗粒、暗角、字幕烧录）。
4. 渲染全部镜头的 preview 联系表；用 preview 帧（每镜头最多 24 帧，12 fps）拼一个低清样片 out/animatic.mp4，在 PR 里说明，但**不要提交这个视频**。
```

### T6 · 云端渲染农场
```
阅读 docs/SPEC.md 第 12、13 节。
1. 实现 scripts/plan_render.py（基准测试、分块、自动降级、输出动态矩阵 JSON）。
2. 编写 .github/workflows/ci.yml（PR 触发，30 分钟内完成）和 .github/workflows/render.yml（plan → render 矩阵 → assemble → Release），要求：
   - Blender 用 actions/cache 按版本缓存；
   - render 作业设 fail-fast: false、timeout-minutes: 340，可断点续渲，渲染完的分块编码成中间片后删除 PNG；
   - 有 runner 输入，可切换到 GPU larger runner（此时 Cycles 用 OptiX，CUDA 作为回退）；
   - Release 中包含成片（灰阶、试色、字幕版）、srt、联系表、validation_report.md 和 render_plan.json。
3. 在 README 写清楚如何手动触发渲染、如何只重渲某个镜头、如何在私有仓库或 GPU 运行器上使用。
4. 在本任务里用 plan_render.py 对 S02 做一次 preview 预设的基准测试，把结果写进 PR。
```

### T7 · 质量审查与性能优化
```
对照 docs/SPEC.md 第 4、14、16、18 节做一次全面审查：
1. 跑全部测试和校验，修复所有失败项。
2. 逐镜头检查联系表：画面里有没有可读文字、现代物、水体靠古码头、高度超限、人物穿模、闪烁的实例。把发现的问题和修复写进 NOTES.md。
3. 性能：确保 final 预设下 S02、S07 单帧基准 ≤ 120 s（4 vCPU）。超标就优化 LOD、实例化、视锥剔除、采样设置。
4. 把 NOTES.md 整理成三部分：U 参数清单、工程默认值清单、与报告的偏离及理由。
```

### T8（可选）· 1941 附录
```
阅读 docs/SPEC.md 第 17 节。实现 chikan_1941.yaml、shots_1941.yaml、南华大酒店生成器（4 层，梯形或扇形街角平面）、宝石式七方砖柱骑楼、1941 年人群和轿车，以及 1941 年规则集校验。只在附录里允许繁体木匾字号「南華大酒店」「新亞藥房」「寶石」。确认主片 1932 的校验依然禁止这些对象。输出 preview 图。
```

## 三、开始渲染
- 合并 T6 以后，在 GitHub 打开 **Actions → render → Run workflow**，选择 `preset=final`、`variant=both`。
- 时长估算：全片约 4,700 帧。如果 1080p 单帧约 90 秒（4 vCPU），总计约 120 CPU 小时；按 20 个作业并发、每块 ≤ 4.5 小时计算，墙钟时间约 6–8 小时。规划器会根据实测基准自动重新计算，超出 `max_wall_hours` 时会先降采样数、再降到 720p。
- **私有仓库**：标准运行器只有 2 vCPU，且免费分钟数有限，建议改为公开，或在 `runner` 里填付费的 larger runner（4 核以上，或带 T4 GPU 的规格；按分钟计费）。

## 四、人工核图之后如何更新
按报告第 17 节核对 S-P02、S-P04 原照，确定开间数、钟楼收头、朝向等以后，只需要改 `data/overrides/*.yaml`，再给 Codex 一条任务：
```
按 data/overrides/ 中的新参数重建，更新受影响镜头的预览和 NOTES.md，确认所有测试通过。
```
