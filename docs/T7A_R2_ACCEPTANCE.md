# 赤坎大通街 · S05 第 288 帧人工审片

**WAIT_STILL · 只请审核写实方向。** 数字历史复原，非 1932 年原始影像。PR #8 保持草稿。画质未签认，性能未通过。本轮未拍其他源帧，没有新视频。

[原色 PNG](../review/T7A_R2/S05_0288.png)　[灰阶 PNG](../review/T7A_R2/gray.png)　[下载完整原图包](https://github.com/chan8898/gzw-1932/actions/runs/50008461996/artifacts/17092764591)　[人工审片表](T7A_R2_VISUAL_QA.md)

### R1 原机位

![R1 赤坎大通街 原机位](../previews/T7A_R2/S05/R1.jpg)

### R2 修订版 · 请先看这张原色图

![R2 第288帧 原色](../previews/T7A_R2/S05/street.jpg)

### 白衣居民与同行者 · 100% 裁切

![R2 领口与足底](../previews/T7A_R2/S05/hem.jpg)

### 青石板、明渠与沟沿 · 100% 裁切

![石板沟沿](../previews/T7A_R2/S05/flags.jpg)

最需要人工判断的是前景人物的肩袖与步态观感、两列行人的相似性、连续门窗的重复感和街尾空间。木纹、砖缝和石面起伏已可见，左侧门洞仍暗，辅助正面图中的脸手细节有限。未靠加雾、改曝光或布置无证据的摊位遮掩。**不建议凭这一帧认定纪录片级画质达标。**

|分项|此次实际结果|
|---|---|
|范围|只在 S05 的 D 副本换装。主帧、返工及诊断均用第 288 帧。未改 84 户锚点、进深、街宽、人物路径或主摄影机|
|史料|五份 Commons 原件重新取得并目视核对。S-P08 未获许可，未下载。地图未作米级配准，微观构造、颜色与居民外观均 U|
|输入|锁定 8 组 Poly Haven 表面、24 张 JPEG 及 3 个 MakeHuman 数据文件。独立空缓存复建、逐项校验，实物不是历史实证|
|主帧|Blender 4.3.2、Cycles CPU、1920×1080、64 spp 上限、自适应 0.02、24 fps、快门 0.5、OIDN 2.5.1、AgX。独立运行器生成的 PNG 与 Cloud 原图逐字节相同|
|贡献|七类有可见投影，按实际底色权重折算各 92.5%。灰泥投影为零，另有试件，原镜头该类待测。八人均使用真实派生网格与原控制器|
|复验|756 项 Python、H01–H20、T4 D 发布回归、T5 转场与碰撞、旧版 T7A 探针和 497 文件保护核验通过。候选重载与两处复建的求值绑定摘要相同|
|衣物|每人 80 个周期采样时刻加 288，合计 648 个姿态。指定衣裤、前臂等检测对无交叉。尚无连续画面验收|
|性能|**FAIL**。Cloud 258.196 秒，免费 Actions 307.586 秒，均超过 120 秒。未获准进入性能专项|
|后续|首尾、压力帧、两段动态、独立挑战及整镜最终签认均待后续授权，不以 288 的结果替代|

[实测绑定及遮罩](T7A_R2_REAL_ASSET_USAGE.json) · [八类 A/B 对照](T7A_R2_ASSET_CONTRIBUTION.md) · [资产来源与五图](T7A_R2_ASSET_PROVENANCE.md) · [逐次性能](T7A_R2_PERFORMANCE.json) · [测试记录](T7A_R2_STILL_TESTS.txt) · [渲染清单](T7A_R2_RENDER.json) · [新候选的独立 CI](https://github.com/chan8898/gzw-1932/actions/runs/50007547786)

## 同机位补充比较

### T6 对照

![T6 原始机位](../previews/T7A_R2/S05/T6.jpg)

### R2 灰阶

![R2 灰阶验看](../previews/T7A_R2/S05/gray.jpg)

沿用 T7A 静帧的亮度曲线与微暖灰阶，未加划痕、暗角或颗粒。曝光 −0.25，28 mm，对焦 15 m，f/5.6，移轴 0，雾强度 0.22。主图保留固定的原始 OIDN 与显示变换。完整相机参数见渲染清单。T6 旧静帧记录缺快门等若干字段，按其固定提交核查农场脚本，未逆写旧记录。

### 东侧前两开间 · 100%

![东侧门板与砖墙](../previews/T7A_R2/S05/east.jpg)

### 西侧前两开间 · 100%

![西侧木窗、门洞与沟盖](../previews/T7A_R2/S05/west.jpg)

### 远景与两侧檐线 · 100%

![街尾背景与两侧檐线](../previews/T7A_R2/S05/distance.jpg)

以上局部为主图原像素裁切，手机页面可能自适应显示。前排部分屋檐超出原画框，未改变原镜头以补齐视野。[无损原图和裁切](../review/T7A_R2/)提供原尺寸数据。

### 原始形制证据着色与实际材质遮罩

![形制分级诊断图](../previews/T7A_R2/S05/form.jpg)

A 绿为高确信，B 黄为有依据，C 蓝为推定，U 红为未知或工程估算。图为同帧 960×540、16 spp 独立 Cycles 诊断，按场景 form 属性着色。当地砖木铺屋类型和青石路有依据，具体分户、装饰与服装仍主要标红。图中颜色不能提升任何历史评级。

![实际材质分区遮罩](../previews/T7A_R2/S05/masks.jpg)

蓝为青砖，砖红为红砖，灰绿为石，棕为木，黄为织物，紫为瓦，褐为土，白为灰泥。黑色不属于这八类。[逐类中性替代与遮罩图](T7A_R2_ASSET_CONTRIBUTION.md)列出分别关闭每一类表面后的变化。

## 局部诊断与返工

以下视角仅限检查。试件均为 800×450、12 spp 的第 288 帧。正侧背检查沿用原运动模糊，不能代替同机位动态验收。试件在候选代码提交前工作树上生成，日志中的 HEAD 是当时父提交。最终提交的主帧与独立复验分别绑定到同一已提交代码，未借用辅助视角作为主图。

![修订版近身背面](../previews/T7A_R2/S05/fixback.jpg)

![修订版侧面](../previews/T7A_R2/S05/fixside.jpg)

![修订版正面](../previews/T7A_R2/S05/fixfront.jpg)

![先行门洞局部试件](../previews/T7A_R2/S05/p6door.jpg)

![灰泥局部试件](../previews/T7A_R2/S05/p6lime.jpg)

初次衣片建网出现跨裁片连面，修正后发现裤腰穿出上衣。八轮检测中含交叉的姿态依次为 648、142、16、2、0、1、0、0。第六轮改动后回归的一例也保留。原版 [三周期记录与候选记录](T7A_R2_SEAMS.json)仅覆盖规定测试对。足底五点最小间隙范围约 −1.001 至 6.967 毫米，中心探针在缝上最多 21 毫米，支撑相邻采样最大水平位移 2.004 毫米。未用结果替代真人步态和逐帧目视复审。

![失败试件 跨裁片拉伸](../previews/T7A_R2/S05/cut3.jpg)

![失败试件 裤腰外露](../previews/T7A_R2/S05/back2.jpg)

第一轮完整主帧里仍能看到领口两侧多余肩片，裤腿波纹过于规则。[保留首轮原色 PNG](../review/T7A_R2/first.png)。随后收紧颈部保留面，接合领圈，按人物改变袖长和褶皱，修正墙角砖行与墙根明暗，重做主图、消融和异机复测。

![返工前 领口与裤脚](../previews/T7A_R2/S05/first_hem.jpg)

![返工后 领口与裤脚](../previews/T7A_R2/S05/hem.jpg)

## 复建、计时与审计入口

- 候选代码 [d5b7019](https://github.com/chan8898/gzw-1932/commit/d5b70197111dee6f7a0dd66fb7ed1d86cacd649b)，图版 [e99c70b](https://github.com/chan8898/gzw-1932/commit/e99c70b2b1e1095e2bbe6281289735a97515cc13)。[初版 CI](https://github.com/chan8898/gzw-1932/actions/runs/50006251634)与[新版 CI](https://github.com/chan8898/gzw-1932/actions/runs/50007547786)各自保留。
- 受保护 D manifest 为 `91d87e552bcd909fa8f20dbc275dda811eff5d76773a02955bc9ea6c3939da65`。新版求值绑定摘要为 `4c1065124add4346b484193618d18a812d39ca1da1d687f96a94a1c85bb05ddc`。这是指求值几何、UV、插槽、依赖和人身映射的摘要，需与代码、锁和渲染参数合用。
- [本次有效锁](T7A_R2_SURFACE_LOCK.json)为 `d5ec8bdca1243baa2f67eb0f7ec3ef37b5f0b645b9460989897019e55e5b429b`。包括 24 张表面原件及人体数据三项。P1 的 [ASSET_LOCK](T7A_R2_ASSET_LOCK.json)和 BODY_LOCK 是当时的申请与独立试件记录，未改写成通过。旧检查对该空申请仍须拒绝。S05 单独入口先执行有效锁校验，不允许回退到旧网格。
- 主 PNG 为 `20990efc9ded35a78d63a6f2feda005e9fb26424abfc5b4e8a9c8b60bf1dee9e`，两处实渲一致。EXR 含独立作业元数据，摘要分别登记。原图包共 14,642,240 字节，ZIP SHA-256 为 `998764626957872f42dea7226aeb4263654c21d01da267df484cbcbf336b1dc1`，下载后与仓库 12 项逐一核对。Actions 需登录，原图包到 2027-01-16 UTC，三份复验产物到 2026-12-31 UTC。可长期使用[仓库文件](../review/T7A_R2/)和[公开原图](https://raw.githubusercontent.com/chan8898/gzw-1932/e99c70b2b1e1095e2bbe6281289735a97515cc13/review/T7A_R2/S05_0288.png)。已核对公开字节和解码，未经手机实机测试。
- Cloud 4 vCPU 配额，32 GiB 内存限额。Actions 标准免费 CPU，nproc 为 4，容器未设相同内存上限。两端计时独立，无本项目并发重载争用，不视为同一物理机。加载已建 D 后，候选构建分别 8.099 / 7.401 秒，追踪约 249.16 / 298.32 秒，OIDN 2.62 / 3.22 秒。两次单帧均值 282.891 秒，极差 49.391 秒。外部 OIDN 子进程与 Blender 的并发总 RSS 未独立采集。Blender 进程峰值 3,481,030,656 / 3,569,250,304 字节。不能证明完整区域所有时刻峰值达标。
- 当前帧渲染可用网格对象 1,772，求值三角面 3,750,368，独立着色变体 41，图像按 RGB8 约 283,189,248 字节。求值图记录的独立实例数为 0，保持原瓦列阵列和共享控制骨架，裁片及独立 UV 需要单独网格。未把这些计为完全实例化，保留后续资源检查。无性能放行。
- [资产复建日志](T7A_R2_REBUILD_TESTS.txt) · [主图 Cycles 日志](T7A_R2_CYCLES.txt) · [局部试件日志](T7A_R2_PROOFS.txt) · [消融日志](T7A_R2_AB_LOG.txt) · [反例对照](T7A_R2_NEGATIVES.md) · [挑战帧和停止点](T7A_R2_CHALLENGE_REVIEW.md) · [原始授权边界](T7A_R2_OWNER_DECISION.md)。日志较长，可用 Raw 查看。

复建命令只适用于另行获准的空目录，固定代码提交、4 CPU 和原工具链。只读复查可直接使用现有产物。选择旧版本时另检出 66f95a6，无需修改 main、原始 SPEC、NOTES 或历史数据。微观工程假设记录在[本轮计划](T7A_R2_PLAN.md)与[来源表](T7A_R2_ASSET_PROVENANCE.md)。

```bash
source scripts/runtime.sh
python scripts/t7a_r2_surfaces.py --fetch
blender -b --factory-startup --disable-autoexec -t 4 --python-exit-code 1 -P scripts/build_scene.py -- --region chikan --year 1932 --out build/chikan_1932.blend
blender -b build/chikan_1932.blend --disable-autoexec -t 4 --python-exit-code 1 -P scripts/t7a_r2_frame.py -- audit reopened
blender -b build/chikan_1932.blend --disable-autoexec -t 4 --python-exit-code 1 -P scripts/t7a_r2_frame.py -- master owner288
```

---

## 历次记录 · 以下阻断和缺图状态均为当时的现场快照
# S05 赤坎大通街 · T7A-R2 阶段核验
## 最新续点 · 人体适配完成隔离复验，街景仍 BLOCKED_INPUT

**第 288 帧没有实渲图，暂不可提交画质签认。** [本轮详细记录](T7A_R2_BODY_FIT.md) · [官方来源和单项许可](T7A_R2_BODY_LOCK.json) · [八人逐姿态数据](T7A_R2_BODY_POSES.json) · [测试日志](T7A_R2_BODY_TESTS.txt)

|项目|现状|
|---|---|
|网络|已保存的九个域名仍未进入运行实例。扫描材质入口 CONNECT 403，无法核验逐项许可与原包|
|人体|从 MakeHuman 官方 GitHub 获得可核验的 CC0 基础网格、骨架和权重。八名居民的原始动作控制器均已完成隔离绑定与第 288 帧保存重载；街景替换数仍为 0|
|初测与整改|648 个测试姿态中有自交的姿态从 526 个降至 412 个，第三轮为 0。仅基础网格，未覆盖衣物和真实地面|
|复建|756 项 Python 测试，包含本轮新增 22 项。H01–H20、D、三区重建与重载通过。[独立免费 CPU 复建](https://github.com/chan8898/gzw-1932/actions/runs/50001558778)和[原 CI](https://github.com/chan8898/gzw-1932/actions/runs/50001558514)均通过|
|仍缺|七类扫描材质、差异化人物与服饰、街景精模及实渲、逐类覆盖和贡献、性能和人工审片。未取得的资料不升格|

请在云环境设置中审核、保存、发布并应用第 5 版受限网络草稿，或按[补件说明](T7A_R2_BODY_FIT.md#剩余阻断)提供有完整许可的原始材质包。只做 S05，保持原草稿，不启动付费 GPU、其他镜头精修、连续验收渲染或正式生产。

---

## 以下是 966a04f 时的原始记录

**BLOCKED_INPUT · 停在资产准入。** G0 三组实拍方向已由所有者确认。没有获得可逐件核验的扫描材质或匿名人体，没有 R2 样板、试件、原帧、视频或人工画质评分。当前不具备提交主静帧审片的条件。数字历史复原，非 1932 原始影像。

[已确认的实拍方向](T7A_R2_REALISM_TARGET.md) · [权利与补件清单](T7A_R2_ASSET_PROVENANCE.md) · [实测入口日志](T7A_R2_REBUILD_TESTS.txt)

|必需输入|实际入场|待解决|
|---|---:|---|
|青石、青砖、红砖、灰泥、木、布、瓦|0 类|单品、权利、实际文件与派生缺失|
|八位居民|0/8 已替换|无可用外部匿名基础网格，未生成服装与动作派生|
|有效投影、隔离 A/B、独立复建|未测|不能用旧图、射线计数或文件清单代替|

## 原始比较基线，非 R2 成果

**T6 第 288 帧**　原基线补渲，原始 PNG 已比对摘要。下图是手机用 JPEG。

![T6 同机位基线](../previews/T7A/S05_T6.jpg)

**R1 第 288 帧**　未复古试色，原评退回。两版共有相机、曝光及采样字段一致。

![R1 第288帧旧试色](../previews/T7A/S05_raw.jpg)

**R1 原像素裁切**　近处肩部断面、队列和沿街开间仍有明显重复。禁止以此替代新样板。

![R1 退回细节](../previews/T7A/S05_detail.jpg)

[仅供回看 R1 的 72 帧旧视频](https://raw.githubusercontent.com/chan8898/gzw-1932/4519ed50e8e73597bce181be332c734f6e8a60c2/previews/T7A/S05.mp4) · 已在云端对仓库文件复查 960×540、24 fps、PTS、源记录与完整解码哈希。未验证手机实机播放，没有 R2 视频或临时高清产物。

## 本轮实测

- **P0**　核实 PR #8、main、远端与本地，初始干净。保留 [497 个文件摘要](T7A_R2_PROTECTED_FILES.json)。[所有者裁决](T7A_R2_OWNER_DECISION.md)仅覆盖 S05，未修改生成器、数据、既有测试或原图。
- **工程**　隔离复跑原 626 项，新增 108 项，合计 734 项。原 D 84 户、十处干阶、构图、保存重载、转场与人物回归通过。三区重建 manifest 和原清单逐字节一致。S05 全 576 帧穿墙 0，末帧巷口 25/25；S06→S07 18 帧的 284 个活动网格变换一致。原衣摆外侧相交 S05 为 0/1280、S07 为 0/1600。仅代表原场景。首次测试夹具错误及漏报人体映射反例已留档并整改。
- **历史**　H01–H20 原校验通过，110 条来源，13 镜头、17 字幕，4812 帧。五份待核图未取得，S-P08 仍仅见目录。D 的分户与拓扑仍 U。原成片叙事和历史评级不变。
- **画质**　[第 0、288、575 与三枚压力帧的预登记](T7A_R2_ASSET_CONTRIBUTION.md)和 [Blender 逐帧原场景踏查](T7A_R2_R1_SURVEY.json)已完成。原场景 96×54 稀疏射线不作有效覆盖率。R2 的 G1–G4 均未通过验收。[人工审片单](T7A_R2_VISUAL_QA.md) · [挑战帧次序](T7A_R2_CHALLENGE_REVIEW.md)
- **性能**　BLOCKED/BENCH。未启动任何 S05 R2 渲染，缺独占 4 vCPU 可比实测。原 120 秒与全部资源限制不变。[预算及替换计划](T7A_R2_PLAN.md)
- **输入**　[申请锁](T7A_R2_ASSET_LOCK.json) SHA-256 为 `d7e06d8fb6b7ae6e6fdc8894b3d82f76fe44b2dfb045891ef9f27aed8e569ac9`，只有 blocked 申请位，没有合格资产摘要。云端现行受限策略拒绝三个官方许可页和五份对照图，原站是否可用未知。两轮 HEAD 的 CONNECT 均为 403。预检按预期退出 2。

## 恢复条件

受限网络域名变更仅保存为云环境草稿。需在环境设置审核、保存、发布并应用到运行实例，随后复核官方页面、具体来源、许可和下载可用性。也可按补件清单经获准渠道上传合法免费原包与许可。网络恢复不自动放行资产。取得可核验的输入后先做小试件，再交第 288 帧人工确认，未经此次确认不渲染连续样本或其他验收帧。

[测试和原始失败记录](T7A_R2_TESTS.txt) · [119 项反例状态](T7A_R2_NEGATIVES.md) · [使用缺口](T7A_R2_REAL_ASSET_USAGE.json) · [静帧](T7A_R2_RENDER.json) · [动态](T7A_R2_MOTION.json) · [性能](T7A_R2_PERFORMANCE.json)

PR #8 保持草稿。未扩镜，未启动 T7B、付费服务、全片生产、合并或发布。
