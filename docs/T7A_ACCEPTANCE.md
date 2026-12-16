# 广州湾 1932 · T7A 四镜实渲审查

**草稿，建议四镜退回。工程回归通过，画质与 120 秒性能目标均未通过。** 初评分由画面观察给出，尚无所有者人工签认。本轮只渲染限定样本，不进入 T7B、全片生产或发布。

[审片单与扣分](https://github.com/chan8898/gzw-1932/blob/cc58a0946bf2616e00a55b5a786027d0789d891f/docs/T7A_VISUAL_QA.md) · [史料与权限](https://github.com/chan8898/gzw-1932/blob/cc58a0946bf2616e00a55b5a786027d0789d891f/docs/T7A_ASSET_PROVENANCE.json) · [测试原始记录](https://github.com/chan8898/gzw-1932/blob/cc58a0946bf2616e00a55b5a786027d0789d891f/docs/T7A_TESTS.txt) · [开销与连通检查](https://github.com/chan8898/gzw-1932/blob/cc58a0946bf2616e00a55b5a786027d0789d891f/docs/T7A_PERFORMANCE.json) · [静帧凭据](https://github.com/chan8898/gzw-1932/blob/cc58a0946bf2616e00a55b5a786027d0789d891f/docs/T7A_RENDER.json) · [逐帧与解码哈希](https://github.com/chan8898/gzw-1932/blob/cc58a0946bf2616e00a55b5a786027d0789d891f/docs/T7A_MOTION.json)

|镜头|原帧|1080p 用时|初评|主要扣分依据|
|---|---:|---:|---:|---|
|S01a|120|201.797 s|69/100|上层舱室仍呈盒状，远岸树列重复|
|S02|575|493.252 s|72/100|榕树根部块感与树列重复，院墙过于均质|
|S05|288|540.963 s|63/100|居民仍像木偶，立面、步态和队列重复|
|S07|623|436.386 s|73/100|近景梁柱过于光整，人物和车篷仍简化|

PR #7 已按末次授权提交 b84bad1 合并到 [0ac5380](https://github.com/chan8898/gzw-1932/commit/0ac53806158d5ccbb62ff59b0bae353b05c21ebd)。此处保持正式 D 及原时码，未修改史料、规格、历史对象坐标、17 条字幕或既有测试。

**手机审片**　图片点击可查看原尺寸。每镜先看同机位上旧下新，再看未加复古后期的试色、1:1 局部和灰阶。静帧为真实工程 PNG 的 JPEG 展示副本，每张 ≤400,000 B。视频为 H.264，24 fps，逐帧渲染。播放器不支持内嵌时可点 MP4 直接下载。

[首轮 21 块实渲](https://github.com/chan8898/gzw-1932/actions/runs/49843570680) · [赤坎 6 块衣装复拍](https://github.com/chan8898/gzw-1932/actions/runs/49855103404)。原始动态 PNG、侧车 JSON 和分块日志为 Actions Artifacts，需登录 GitHub，保留 14 天。到期后本 PR 中的六段 MP4、源帧哈希与测试记录继续保留。首轮 S05、S07 已作废，保留在 [dbec2be](https://github.com/chan8898/gzw-1932/tree/dbec2be875115e15fc341272d8e4cb0de862ad81/previews/T7A)，勿用于判定当前版本。

**形制图例**　绿 A 高确信，黄 B 有依据，橙 C 推定，红色网纹 U 未知。形制与位置、材质、微观构造分别评级。五份历史图版缺失，参考卡标明原件缺口，禁止把卡片当成已完成照片比对。

## 施工与复验

- 建筑重新细分券拱、旋转体和栏杆，保留线脚棱线，增加门窗收边、百叶和大通街木构层次。地面、灰泥、砖石、金属、瓦、帆布、衣物与水面采用按米标定的程序化表面，使用色差、粗糙度、法线与凹凸。微观参数为 U，不伪造破损。现有排水、管沟与檐口仍有简化，未达到全构造逐件测绘精度。
- 人物重做头颈、衣身、裤腿、袖口、鞋底、手部和承重步态。保留原骨架与批准动线。交通资产重做船壳断面、板带、甲板、索具、车架、轮毂等，复查舢板、木帆船、汽船、人力车、公共汽车与牛车。树干采用连续截面，调整分枝、气根、叶色与透光。原太阳方位和叙事不变，调整日光与天空光，水面采用运动双波法线，未模拟流体与船舶动力学。
- 对比独立重建的 T6 清单。三区 4,703 个原对象全部保留，另增牛车铁件 Ox.iron。西营、赤坎、西赤路分别有 14、9、4 个重点来源组的几何摘要变化。各分区重复构建、保存重载与数据哈希通过，T6 与 T7A 不要求几何哈希相同。人物、树木采用共享网格，部分瓦与构件以着色器、合并网格表达，尚未证明所有瓦片和百叶逐件实例化。
- Python 原有 580 项，新增 46 项，合计 626 项。H01–H20、110 条来源、61 组对象、13 镜头与 17 条字幕数据检查通过。Blender 全量、行程、几何、构图、动画、转场、保存与确定性通过。S06→S07 的 18 帧逐项比对机位、焦距、移轴、景深与 284 个可见演员及车辆网格变换，不等于全片视觉验收。
- S02 运动末帧 200 条射线得到踏面 110、立板 21、自身扶栏 30、外障 39。外障比例 19.5%，含扶栏 34.5%，水平踏面直接可见 55%。钟盘 5/5，S03c 双塔命中。S05 末帧巷心 x=0.50，25/25 净空。S07 末帧立面 x=0.6674、钟亭安全余量 14.63%、P04 巷心 x=0.2257、净空 198/200，保持段最少 137/200。钟盘可读性未满足，依裁决单列。84 栋均按 12 m 进深，面宽 4.225–4.767 m，街宽 3.393–4.600 m，六直巷四支巷通十干阶。
- 足底在四镜 298 个不同采样时刻中针对行走、拉车和挑担者检测。S02、S05、S07 共 1,567 次落脚，五个探针均有地面命中。S05 中心射线落入板缝时最大间隙约 21 mm，五点中最小有符号间隙的最大值为 6.91 mm。S07 人行道存在约 3.01 mm 局部下陷。连续同脚支撑最大位移约 2.39 mm。保留这些偏差，不能据此断言零滑动或零碰撞。
- S02 全 576 帧、S07 全 624 帧，手掌中心至车把或扁担实际表面最大距离约 14.86 mm，在模型手掌半宽 41 mm 内。抬高 250 mm 的三项反例均拒绝，只证明够得着，不代表指节抓握与受力真实。舢板 5、6、7 m 共 219 个姿态，最大握点偏差 0.63011 mm。车轮、路径及 1,152 个路途滚动区间按原套件复验。
- 曾失败的轮毂轮径和船长包络已修复，未改旧断言。初次错误船长任务取消。原衣摆与裤腿外侧相交 2,880/2,880，首次改版仍有 2 次，最终重测为 0。测试排除裤腿正常穿出的衣摆底盖。仅重拍受影响的赤坎同一时段，原失败帧保留。新检查也修正了路肩漏测和扁担反例坐标轴。失败堆栈及复测记录见测试附件。
- 反例覆盖原网格单纯升分辨率、只改滤镜、晚建酒店、擅升证据、平坦材质、重复帧、非主帧换模、隐藏建筑、删除演员、分辨率或采样不足、GPU 和生产越权。另在已加载场景注入隐藏、替换网格与断开法线。对十类人工否决标记逐一验证即使满分也拒绝。程序只能查明已知结构性问题，不能自动识别所有塑料感、穿帮或视觉闪烁。

## 性能与限度


|镜头|Cycles 秒|OIDN 秒|首次 BVH 日志至采样 秒|Blender / 子进程峰值 MiB|
|---|---:|---:|---:|---:|
|S01a|195.742|3.898|1.10|1028.6 / 1252.0|
|S02|487.455|3.608|1.53|1112.8 / 1252.0|
|S05|534.329|4.456|1.24|1354.5 / 1334.2|
|S07|430.560|3.551|1.15|1352.1 / 1339.1|

|动态段|帧数|单帧最小 / 平均 / 最大 秒|HD 超过 120 秒帧数|
|---|---:|---:|---:|
|S01a|72|10.32 / 11.35 / 12.73|预览不参与|
|S01a-HD|24|111.20 / 183.59 / 250.34|16|
|S02|72|16.52 / 24.55 / 33.12|预览不参与|
|S02-HD|24|285.78 / 400.53 / 462.59|24|
|S05|72|25.71 / 33.03 / 38.63|预览不参与|
|S07|72|19.26 / 26.19 / 29.55|预览不参与|

|地区|构建 秒|网格对象 / 唯一 / 复用副本|含实例三角面|试色材质 / 节点|图像纹素|
|---|---:|---:|---:|---:|---:|
|chikan|17.779|2498 / 2086 / 412|1,778,244|20 / 742|8192|
|xichi_road|2.109|265 / 79 / 186|1,388,830|17 / 557|8192|
|xiying|11.669|1895 / 735 / 1160|7,033,462|26 / 658|16384|


本机为 4 vCPU 云端，渲染器用 4 线程。局部检查与渲染可能并行，GitHub 托管 CPU 型号也不固定。时间为实际墙钟值，不用并行平均值代替单帧。Blender 与外部进程记录进程高水位，不能相加作为同时驻留内存。BVH 窗口从首次 BVH 日志到首个样本，包含其他准备，未单独剥离加速结构 CPU 时间。OIDN 计外部高质量降噪命令墙钟。材质开销以试色图节点数、贴图纹素和解包估算记录，非着色器独占计时。实例口径按共享网格数据块统计。

未改变 SPEC §16 的 120 秒、8 GB、2,000 万三角面和 6 分钟门槛。单帧时间已超限，仅登记为后续性能问题，未进入 T7B。保留 150 m 外视锥剔除和现有 LOD，未删主体或减少演员。没有以降低采样、分辨率、帧率或画质换取通过。

## 复现与文件范围

1. 在 0ac5380 的独立源码目录按原入口重建三个区域，把清单保存在 out/T7A/stock/build。T6 的 S02、S07 用原有高质量 PNG，S01a、S05 为此次在未精修基线补渲的同参数对照。对比脚本检查原始 PNG 哈希、相同镜头参数、曝光、焦点、种子和分辨率。
2. 新试色采用 Blender 4.3.2，Cycles CPU，AgX/sRGB，24 fps，快门 0.5，4 次反弹，OIDN 2.5.1 RT high。主帧及 HD 动作为 1920×1080，64 spp 上限，自适应 0.02。其余三秒预览、首中尾和形制图采用原 960×540、16 spp 预设。原试色含工程内物理视角、薄雾和降噪，不加复古后期。灰阶只套用原权重、曲线与轻微暖色，禁用颗粒、暗角和闪变。
3. 西营取 c78a5a7，赤坎静帧取 0d92494、动态取 8a65113。赤坎两次提交的场景代码、数据、脚本、工具相同。过渡提交保留了首轮影片及一次性工作流。复验后移除一次性触发器，保留农场代码和固定样本程序。原视频记录含源帧半开区间、每帧 PNG 与 RGB 哈希、解码像素哈希及 MP4 校验值。网页播放链接不依赖 Artifacts 存续。
4. 运行环境先执行 `source scripts/runtime.sh`。按 AGENTS 生成三区文件。在 Blender 后台依次运行 `tests_blender/run_all.py -- --year 1932`、`tests_blender/t5_journey.py`、`scripts/t7a_probe.py`、`scripts/t7a_grips.py`。衣摆检查以 `build/chikan_1932.blend` 为输入运行 `scripts/t7a_seams.py`。Python 运行 `python -m pytest -q` 与 `python -m gzw.validate --year 1932`。新增检查不取代原门禁。
5. `python scripts/t7a_samples.py matrix` 只列出有限分块。渲染、复拍和拼图需在对应源码与原始帧目录运行。每帧逐一核对来源、参数、演员和 SHA-256。编码后用 ffprobe 检查全部 PTS、帧数、像素格式，以 ffmpeg 完整解码并核对所有像素摘要。相邻帧不同只能排除完全复制，不能独立证明没有插值，因此同时保留逐帧 Cycles 任务与耗时。源文件在分块产物中，工作目录不入库。

## S01a　西营外海锚地

S-P01、V15。保留锚链入水、一人单橹。轮船具体形制与船位 U。 上层舱室仍呈盒状，远岸树列重复。

[S01a · 960 × 540 · 16 spp · 72–143 帧 · 3 秒 MP4](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S01a.mp4) · [GitHub 文件页](https://github.com/chan8898/gzw-1932/blob/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S01a.mp4)

[S01a-HD · 1920 × 1080 · 64 spp · 84–107 帧 · 1 秒 MP4](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S01a-HD.mp4) · [GitHub 文件页](https://github.com/chan8898/gzw-1932/blob/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S01a-HD.mp4)

**同机位对照 · 上 T6，下 T7A**

[![S01a 西营外海锚地 同机位对照 · 上 T6，下 T7A](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S01a_pair.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S01a_pair.jpg)

**T6 基线 · 1920 × 1080**

[![S01a 西营外海锚地 T6 基线 · 1920 × 1080](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S01a_T6.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S01a_T6.jpg)

**T7A 精修实渲 · 1920 × 1080 原始试色，无复古处理**

[![S01a 西营外海锚地 T7A 精修实渲 · 1920 × 1080 原始试色，无复古处理](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S01a_raw.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S01a_raw.jpg)

**复验细节 · 原像素 1:1 裁切，不缩放**

[![S01a 西营外海锚地 复验细节 · 原像素 1:1 裁切，不缩放](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S01a_detail.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S01a_detail.jpg)

**灰阶纪录片风格 · 1920 × 1080**

[![S01a 西营外海锚地 灰阶纪录片风格 · 1920 × 1080](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S01a_bw.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S01a_bw.jpg)

**形制证据及来源对照 · 原照缺失**

[![S01a 西营外海锚地 形制证据及来源对照 · 原照缺失](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S01a_reference.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S01a_reference.jpg)

**试色首中尾 · 左至右第 0、120、239 帧**

[![S01a 西营外海锚地 试色首中尾 · 左至右第 0、120、239 帧](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S01a_keys.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S01a_keys.jpg)

**同三帧 · 形制证据**

[![S01a 西营外海锚地 同三帧 · 形制证据](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S01a_evidence.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S01a_evidence.jpg)


## S02　西营霞飞大马路与公使署

S-P02、E08。形制 A，尺寸、位置 C，开间和色彩待核。 榕树根部块感与树列重复，院墙过于均质。

[S02 · 960 × 540 · 16 spp · 330–401 帧 · 3 秒 MP4](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S02.mp4) · [GitHub 文件页](https://github.com/chan8898/gzw-1932/blob/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S02.mp4)

[S02-HD · 1920 × 1080 · 64 spp · 350–373 帧 · 1 秒 MP4](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S02-HD.mp4) · [GitHub 文件页](https://github.com/chan8898/gzw-1932/blob/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S02-HD.mp4)

**同机位对照 · 上 T6，下 T7A**

[![S02 西营霞飞大马路与公使署 同机位对照 · 上 T6，下 T7A](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S02_pair.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S02_pair.jpg)

**T6 基线 · 1920 × 1080**

[![S02 西营霞飞大马路与公使署 T6 基线 · 1920 × 1080](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S02_T6.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S02_T6.jpg)

**T7A 精修实渲 · 1920 × 1080 原始试色，无复古处理**

[![S02 西营霞飞大马路与公使署 T7A 精修实渲 · 1920 × 1080 原始试色，无复古处理](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S02_raw.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S02_raw.jpg)

**复验细节 · 原像素 1:1 裁切，不缩放**

[![S02 西营霞飞大马路与公使署 复验细节 · 原像素 1:1 裁切，不缩放](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S02_detail.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S02_detail.jpg)

**灰阶纪录片风格 · 1920 × 1080**

[![S02 西营霞飞大马路与公使署 灰阶纪录片风格 · 1920 × 1080](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S02_bw.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S02_bw.jpg)

**形制证据及来源对照 · 原照缺失**

[![S02 西营霞飞大马路与公使署 形制证据及来源对照 · 原照缺失](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S02_reference.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S02_reference.jpg)

**试色首中尾 · 左至右第 0、288、575 帧**

[![S02 西营霞飞大马路与公使署 试色首中尾 · 左至右第 0、288、575 帧](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S02_keys.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S02_keys.jpg)

**同三帧 · 形制证据**

[![S02 西营霞飞大马路与公使署 同三帧 · 形制证据](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S02_evidence.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S02_evidence.jpg)


## S05　赤坎大通街

R05、E17、S-P08。84 栋按 D 布局，街心与逐户坐标 U。1932 街角照没有定位，不作店铺依据。 居民仍像木偶，立面、步态和队列重复。

[S05 · 960 × 540 · 16 spp · 240–311 帧 · 3 秒 MP4](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S05.mp4) · [GitHub 文件页](https://github.com/chan8898/gzw-1932/blob/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S05.mp4)

**同机位对照 · 上 T6，下 T7A**

[![S05 赤坎大通街 同机位对照 · 上 T6，下 T7A](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S05_pair.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S05_pair.jpg)

**T6 基线 · 1920 × 1080**

[![S05 赤坎大通街 T6 基线 · 1920 × 1080](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S05_T6.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S05_T6.jpg)

**T7A 精修实渲 · 1920 × 1080 原始试色，无复古处理**

[![S05 赤坎大通街 T7A 精修实渲 · 1920 × 1080 原始试色，无复古处理](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S05_raw.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S05_raw.jpg)

**首轮退回 · 注意前景居民腰部穿出，原尺寸裁切**

[![S05 赤坎大通街 首轮退回 · 注意前景居民腰部穿出，原尺寸裁切](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S05_first-detail.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S05_first-detail.jpg)

**复验细节 · 原像素 1:1 裁切，不缩放**

[![S05 赤坎大通街 复验细节 · 原像素 1:1 裁切，不缩放](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S05_detail.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S05_detail.jpg)

**灰阶纪录片风格 · 1920 × 1080**

[![S05 赤坎大通街 灰阶纪录片风格 · 1920 × 1080](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S05_bw.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S05_bw.jpg)

**形制证据及来源对照 · 原照缺失**

[![S05 赤坎大通街 形制证据及来源对照 · 原照缺失](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S05_reference.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S05_reference.jpg)

**试色首中尾 · 左至右第 0、288、575 帧**

[![S05 赤坎大通街 试色首中尾 · 左至右第 0、288、575 帧](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S05_keys.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S05_keys.jpg)

**同三帧 · 形制证据**

[![S05 赤坎大通街 同三帧 · 形制证据](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S05_evidence.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S05_evidence.jpg)


## S07　赤坎海边街与商会

S-P04、E13–15。主体形制 A，尺寸 C、位置 U。钟亭构图通过，钟盘不可读只作附加记录。 近景梁柱过于光整，人物和车篷仍简化。

[S07 · 960 × 540 · 16 spp · 192–263 帧 · 3 秒 MP4](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S07.mp4) · [GitHub 文件页](https://github.com/chan8898/gzw-1932/blob/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S07.mp4)

**同机位对照 · 上 T6，下 T7A**

[![S07 赤坎海边街与商会 同机位对照 · 上 T6，下 T7A](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S07_pair.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S07_pair.jpg)

**T6 基线 · 1920 × 1080**

[![S07 赤坎海边街与商会 T6 基线 · 1920 × 1080](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S07_T6.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S07_T6.jpg)

**T7A 精修实渲 · 1920 × 1080 原始试色，无复古处理**

[![S07 赤坎海边街与商会 T7A 精修实渲 · 1920 × 1080 原始试色，无复古处理](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S07_raw.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S07_raw.jpg)

**复验细节 · 原像素 1:1 裁切，不缩放**

[![S07 赤坎海边街与商会 复验细节 · 原像素 1:1 裁切，不缩放](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S07_detail.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S07_detail.jpg)

**灰阶纪录片风格 · 1920 × 1080**

[![S07 赤坎海边街与商会 灰阶纪录片风格 · 1920 × 1080](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S07_bw.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S07_bw.jpg)

**形制证据及来源对照 · 原照缺失**

[![S07 赤坎海边街与商会 形制证据及来源对照 · 原照缺失](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S07_reference.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S07_reference.jpg)

**试色首中尾 · 左至右第 0、312、623 帧**

[![S07 赤坎海边街与商会 试色首中尾 · 左至右第 0、312、623 帧](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S07_keys.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S07_keys.jpg)

**同三帧 · 形制证据**

[![S07 赤坎海边街与商会 同三帧 · 形制证据](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S07_evidence.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/cc58a0946bf2616e00a55b5a786027d0789d891f/previews/T7A/S07_evidence.jpg)
