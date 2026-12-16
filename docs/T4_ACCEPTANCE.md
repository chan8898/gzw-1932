# 广州湾 1932 · T4 赤坎历史城区复验

**未通过，待所有者裁决。** 现坐标下，大通街东侧 40 处均放不下足尺铺屋。未平移街道、坎边和码头，未用缩短的建筑替代合格模型。场景保留 40 个 U 级体块供核查。全量测试末尾保留失败断言。请勿合并或开始 T5。

[布局依据与三种方案](https://github.com/chan8898/gzw-1932/blob/19c890790a3ed4ce92ae9aa740e7ded48c8b09c9/docs/T4_LAYOUT.md) · [84 处逐栋尺寸](https://github.com/chan8898/gzw-1932/blob/19c890790a3ed4ce92ae9aa740e7ded48c8b09c9/docs/T4_LOTS.csv) · [完整测试](https://github.com/chan8898/gzw-1932/blob/19c890790a3ed4ce92ae9aa740e7ded48c8b09c9/docs/T4_TEST_RESULTS.txt) · [逐帧参数和校验值](https://github.com/chan8898/gzw-1932/blob/19c890790a3ed4ce92ae9aa740e7ded48c8b09c9/docs/T4_RENDER_RECORD.json) · [估算与限制](https://github.com/chan8898/gzw-1932/blob/19c890790a3ed4ce92ae9aa740e7ded48c8b09c9/NOTES.md)

## 一、先看空间冲突

**大通街 28 号样段 · QA 正射俯视**　取 Y 8.24 m，西在左。绿色为有资料支持的形制，红线框为待核项。图外黄线表示足尺要求。坎外的红色庭院为商会后院的推定细部。

[![大通街 12 米校核俯视图](https://raw.githubusercontent.com/chan8898/gzw-1932/19c890790a3ed4ce92ae9aa740e7ded48c8b09c9/previews/T4/Plan.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/19c890790a3ed4ce92ae9aa740e7ded48c8b09c9/previews/T4/Plan.jpg)

**同一位置 · QA 向北剖视**　相机裁出深 2.50 m 的切片，黑色为背光剖切轮廓。两道短竖线之间量的是墙身。SH.1.28 实测 1.88592 m，若强放 12 m，后墙越坎 10.01408 m。

[![大通街横剖视及墙身进深](https://raw.githubusercontent.com/chan8898/gzw-1932/19c890790a3ed4ce92ae9aa740e7ded48c8b09c9/previews/T4/Section.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/19c890790a3ed4ce92ae9aa740e7ded48c8b09c9/previews/T4/Section.jpg)

|实测项目|结论|
|---|---|
|R05 全段|200 m，401 断面，宽 3.39344–4.59961 m。明渠另计。通过。|
|西侧 44 栋|面宽 4.48 m，进深 12 m。通过。|
|东侧 40 处|面宽 4.48 m，原体块深 1.42057–2.39926 m，缺 9.60074–10.57943 m。**40 处未通过**。|
|独立足尺试件|40 件另存重载均为 4.48 × 12 m。套用现状前沿，全部越坎 9.50074–10.47943 m。未放入历史场景。|
|巷口|P04、P05 与明渠、墙身、挑檐、井及红墙净空通过。其余 8 个推定巷口上端连通投影与 14 个标识重叠。**未通过**。|

**建议保留现状待配准。** E14、E17、B09、R05、V08–V10 支持石阶尺寸、传统街巷和建筑关系，不能确定每条后墙位置。优先查证大通街连同两排铺屋西移约 11 m 的可行性，需重分巷口、重定 S05 并接续 S06。另一方向是坎边东移约 11 m，若阶脚不变，石阶仅剩 9.5 m，破坏 P05 尺寸。两案均未实施，均超出单纯机位微调的权限。

## 二、实景复验

全部新图来自同一份重载的 Blender 场景。可点图放大。灰阶用于看形体，试色仅作材质预览。证据图按 **形制** 着色，位置、尺寸、颜色需单独看证据字段。

🟢 **A 绿** 直接或多源证据　🟡 **B 黄** 间接依据　🟠 **C 橙** 类比估算　🔴 **U 红加线框** 未知或工程占位

### 赤坎全景 · QA

两级阶地、挡墙、R05、R06、大众路和三民 40 个街块。E15、E17 支持街区形态，远景使用 LOD1–2，网格及个体轮廓为 U。全景供布局核查。

[![赤坎城区与三民街区全景](https://raw.githubusercontent.com/chan8898/gzw-1932/19c890790a3ed4ce92ae9aa740e7ded48c8b09c9/previews/T4/District.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/19c890790a3ed4ce92ae9aa740e7ded48c8b09c9/previews/T4/District.jpg)

### 大通街 · S05

E17、V09。西排砖石底层、通风孔、木构上层、硬山瓦面和镬耳山墙，青石路西侧有明渠。东排保留未通过的体块。红砖瞭望墙现为 5.2 m，约占东排合计面宽 2.9%，约 5% 的分布待巷口裁决后落实。

[![大通街第 288 帧](https://raw.githubusercontent.com/chan8898/gzw-1932/19c890790a3ed4ce92ae9aa740e7ded48c8b09c9/previews/T4/S05.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/19c890790a3ed4ce92ae9aa740e7ded48c8b09c9/previews/T4/S05.jpg)

**S05 形制分级**　画面左侧为东排 U 标识。绿色铺面仍有 C 级尺寸和 U 级落位。

[![大通街形制证据](https://raw.githubusercontent.com/chan8898/gzw-1932/19c890790a3ed4ce92ae9aa740e7ded48c8b09c9/previews/T4/S05_evidence.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/19c890790a3ed4ce92ae9aa740e7ded48c8b09c9/previews/T4/S05_evidence.jpg)

**S05 同机位上 T1、下 T4**　上图为仓库原有白模。原图及研究报告均未改写。

[![大通街同机位白模和 T4 对比](https://raw.githubusercontent.com/chan8898/gzw-1932/19c890790a3ed4ce92ae9aa740e7ded48c8b09c9/previews/T4/Compare.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/19c890790a3ed4ce92ae9aa740e7ded48c8b09c9/previews/T4/Compare.jpg)

**S05 首中尾**　0、288、575 帧。末帧 P04 顶中心在 (0.983, 0.019)，仅擦到右下边缘。**尚未清楚对准巷口**，未擅改终点。

[![S05 首中尾](https://raw.githubusercontent.com/chan8898/gzw-1932/19c890790a3ed4ce92ae9aa740e7ded48c8b09c9/previews/T4/S05_sheet.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/19c890790a3ed4ce92ae9aa740e7ded48c8b09c9/previews/T4/S05_sheet.jpg)

### 四号古码头与双清庵 · S06

E14、V08。四号借用五号实测尺寸，等级 C。两处均为 36 级，长 20.5 m，宽 2.35 m，落差 5 m。第 18 级加宽作平台。踏面中部磨耗约 9 mm、边角和苔缝为 U。十处古码头均为陆上干阶。

[![P04 自街口上望](https://raw.githubusercontent.com/chan8898/gzw-1932/19c890790a3ed4ce92ae9aa740e7ded48c8b09c9/previews/T4/Pier4.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/19c890790a3ed4ce92ae9aa740e7ded48c8b09c9/previews/T4/Pier4.jpg)

**P04 踏面特写 · QA 试色**

[![P04 石阶磨耗与缝隙](https://raw.githubusercontent.com/chan8898/gzw-1932/19c890790a3ed4ce92ae9aa740e7ded48c8b09c9/previews/T4/Stone.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/19c890790a3ed4ce92ae9aa740e7ded48c8b09c9/previews/T4/Stone.jpg)

**双清庵红墙与古榕 · QA 试色**　红墙有据，墙顶 7.5 m 为 C，树位、屋顶和砖色待核。俯视图可见庵、石阶及商会相邻关系。

[![双清庵红墙与古榕](https://raw.githubusercontent.com/chan8898/gzw-1932/19c890790a3ed4ce92ae9aa740e7ded48c8b09c9/previews/T4/Red.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/19c890790a3ed4ce92ae9aa740e7ded48c8b09c9/previews/T4/Red.jpg)

[![双清庵与四号码头俯视](https://raw.githubusercontent.com/chan8898/gzw-1932/19c890790a3ed4ce92ae9aa740e7ded48c8b09c9/previews/T4/Grove.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/19c890790a3ed4ce92ae9aa740e7ded48c8b09c9/previews/T4/Grove.jpg)

**S06 第 336 帧与形制分级**　按原机位向东下行。巷外街口可见，临街首级中心 y 为 −0.062，落在下边界之外，级数由网格逐级测量。

[![四号码头下行街景](https://raw.githubusercontent.com/chan8898/gzw-1932/19c890790a3ed4ce92ae9aa740e7ded48c8b09c9/previews/T4/S06.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/19c890790a3ed4ce92ae9aa740e7ded48c8b09c9/previews/T4/S06.jpg)

[![四号码头下行证据](https://raw.githubusercontent.com/chan8898/gzw-1932/19c890790a3ed4ce92ae9aa740e7ded48c8b09c9/previews/T4/S06_evidence.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/19c890790a3ed4ce92ae9aa740e7ded48c8b09c9/previews/T4/S06_evidence.jpg)

**S06 首中尾**　0、336、671 帧。

[![S06 首中尾](https://raw.githubusercontent.com/chan8898/gzw-1932/19c890790a3ed4ce92ae9aa740e7ded48c8b09c9/previews/T4/S06_sheet.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/19c890790a3ed4ce92ae9aa740e7ded48c8b09c9/previews/T4/S06_sheet.jpg)

**五号古码头 · QA**　B09、E14，规格采用五号尺寸 A。井口和榕树位置保留估算。下图俯视显示坎顶、石阶与街口。

[![P05 石阶上望](https://raw.githubusercontent.com/chan8898/gzw-1932/19c890790a3ed4ce92ae9aa740e7ded48c8b09c9/previews/T4/Pier5.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/19c890790a3ed4ce92ae9aa740e7ded48c8b09c9/previews/T4/Pier5.jpg)

[![P05 坎顶与古井](https://raw.githubusercontent.com/chan8898/gzw-1932/19c890790a3ed4ce92ae9aa740e7ded48c8b09c9/previews/T4/Well.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/19c890790a3ed4ce92ae9aa740e7ded48c8b09c9/previews/T4/Well.jpg)

### 海边街骑楼 · QA

E15、E29、V10。153 个细部开间含 69 个拱券开间、六类卷草浅浮雕、三种趟栊状态、木百叶和 54 块空白木匾。柱距、明暗、开合与旧化为工程估算。未加入门牌、店名、彩色玻璃或满洲窗。

[![海边街骑楼群](https://raw.githubusercontent.com/chan8898/gzw-1932/19c890790a3ed4ce92ae9aa740e7ded48c8b09c9/previews/T4/Arcade.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/19c890790a3ed4ce92ae9aa740e7ded48c8b09c9/previews/T4/Arcade.jpg)

[![灰塑与百叶试色](https://raw.githubusercontent.com/chan8898/gzw-1932/19c890790a3ed4ce92ae9aa740e7ded48c8b09c9/previews/T4/Bays.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/19c890790a3ed4ce92ae9aa740e7ded48c8b09c9/previews/T4/Bays.jpg)

### 广州湾商会会馆 · S07

E13、V10。五开间和小穹顶为 U。主体檐高 9.6 m，屋顶中央四面钟亭 3.6 × 3.6 m，顶高 13.8 m。街景可见穹顶，檐口遮住表盘。另列两张正交近景，近裁剪避开对街建筑，不能替代街景构图测试。

[![商会与 P04 巷口第 623 帧](https://raw.githubusercontent.com/chan8898/gzw-1932/19c890790a3ed4ce92ae9aa740e7ded48c8b09c9/previews/T4/S07.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/19c890790a3ed4ce92ae9aa740e7ded48c8b09c9/previews/T4/S07.jpg)

[![商会与巷口证据](https://raw.githubusercontent.com/chan8898/gzw-1932/19c890790a3ed4ce92ae9aa740e7ded48c8b09c9/previews/T4/S07_evidence.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/19c890790a3ed4ce92ae9aa740e7ded48c8b09c9/previews/T4/S07_evidence.jpg)

[![商会柱廊与钟亭正交特写](https://raw.githubusercontent.com/chan8898/gzw-1932/19c890790a3ed4ce92ae9aa740e7ded48c8b09c9/previews/T4/Court.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/19c890790a3ed4ce92ae9aa740e7ded48c8b09c9/previews/T4/Court.jpg)

[![钟亭表盘与穹顶](https://raw.githubusercontent.com/chan8898/gzw-1932/19c890790a3ed4ce92ae9aa740e7ded48c8b09c9/previews/T4/Bell.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/19c890790a3ed4ce92ae9aa740e7ded48c8b09c9/previews/T4/Bell.jpg)

**S07 首中尾**　0、312、623 帧。

[![S07 首中尾](https://raw.githubusercontent.com/chan8898/gzw-1932/19c890790a3ed4ce92ae9aa740e7ded48c8b09c9/previews/T4/S07_sheet.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/19c890790a3ed4ce92ae9aa740e7ded48c8b09c9/previews/T4/S07_sheet.jpg)

**3 秒低清动态试览**　S07 第 504–573 帧每 3 帧取一张，24 张静帧，8 fps。检查街口人流与黄包车行进。4 spp 未去噪，颗粒明显，车轮受画面下沿裁切，转速另由几何测试核对。

[![街口人流与黄包车](https://raw.githubusercontent.com/chan8898/gzw-1932/19c890790a3ed4ce92ae9aa740e7ded48c8b09c9/previews/T4/Crossing.gif)](https://raw.githubusercontent.com/chan8898/gzw-1932/19c890790a3ed4ce92ae9aa740e7ded48c8b09c9/previews/T4/Crossing.gif)

**S07 原照对照**　缺 S-P04，右栏为明确标识的缺图提示，未作像素级核证。

[![商会近似视角及缺图提示](https://raw.githubusercontent.com/chan8898/gzw-1932/19c890790a3ed4ce92ae9aa740e7ded48c8b09c9/previews/T4/ref_S07_vs_SP04.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/19c890790a3ed4ce92ae9aa740e7ded48c8b09c9/previews/T4/ref_S07_vs_SP04.jpg)

## 三、构图和回归

|S07 §11.0|实测|要求|
|---|---|---|
|会馆立面中心 x|0.66735，前向射线命中 B08.floor|0.50–0.78|
|钟亭顶|中心 (0.53170, 0.84717)，射线命中 B08.tower。取整个顶盖全部顶点，四边最小留白 14.63%|≥3%|
|巷口中心 x|0.22566|0.03–0.35|
|无遮挡率|末帧 198/200，99%。全部 312 个定格帧最低 139/200，69.5%，出现在第 477 帧|≥60%|

P04 取 X −4、宽 2.35 m、Z 0.14–2.64 m 的入口平面，均分 20 × 10 格。越界和前方命中均记为遮挡。锁定机位后静态射线与逐帧移动网格分别计算。原 (9, −1) 和 32 mm 的顶点 y 为 1.01518，入口 118/200。调整至 (10.2, −2.65)、28 mm，水平移动 2.040 m，保留 300°、shift_y 0.20。只更改 S07 结构化机位和焦距，原始规格文字留存。

|检查|结果|
|---|---|
|环境及数据|Blender CLI / bpy 4.3.2，Cycles CPU。H01–H20 数据校验通过，110 条来源、61 个对象或组、13 镜头、17 字幕。几何另测。|
|Python|原 363 项单独通过，增加 38 项后 401 通过，0 失败、0 跳过。包括 4/5 m 面宽、12 m 进深偏差、负净空、无效数值、119/120 条临界及空射线反例。|
|Blender|旧项全部执行。新增 H05、H07、台阶磨耗、会馆墙角、骑楼、井位、通行、钟亭和构图检查通过。注入窗台越界、开缝、井移位、错误尺寸、过高钟亭、隐藏占位、窄路和临水均拒绝。**总程序及独立 T4_REQUIRED 均返回 1**，东排 40 项待裁决。|
|人物与交通|S05 8 人、S07 12 人。576 + 624 帧逐帧检查通行带，最小余量 0.330 与 0.409 m。人车包围盒相交候选 53 次，三角网格检查未发现交叉。车夫与车把的主动接触除外。黄包车双轮 1,248 个相邻帧间隔滚动测试通过。手推车停放。|
|T1–T3|76 张旧图和原有文档、研究、历史场景数据未改动。西营 S02 末帧外部遮挡 38/200，含自身扶栏 68/200，水平踏面直接可见 111/200。S03c 双尖塔命中。13 个独立试件摘要与 T3 一致，单橹船 219 个姿态和 13 个反例复验通过。|

## 四、可追溯交付

PR #4 合并前核对审核头 `0e066fc5f47ca84e9d8c84b4ba8d809eeee88459`，合并后 main 为 `623ca36cef8622afd87dcdef8647bf9374acc1b4`，树一致。场景生成代码为 `cfdc65fab48b160e83f074c9d16bfe7d773350ec`。本报告的图集提交包含附加俯视机位、测试和图版脚本。按上述场景生成，未改变附图中的几何。

|地区|对象|三角面|复建耗时|构建进程峰值|
|---|---:|---:|---:|---:|
|西营|1,685|6,044,982|8.784 s|397,564 KiB|
|西赤路|20|7,646|0.851 s|257,580 KiB|
|赤坎|2,422|1,429,880|14.993 s|484,876 KiB|

三区各自重复构建的 manifest 文件逐字节一致，保存、重载、再构建的场景摘要一致。全片镜头表计入数据散列，调整 S07 后，三区总摘要均变化。西营和西赤路全部对象记录与 T3 相同。新旧摘要并列见测试记录。

- 西营 `18e7c61aa4c3d58cce6327a6b312d474e8e04fed5eac025c424adab5d7dffe75`
- 西赤路 `bfaa5387e93b81f12b187a77b8402362fac8b47dd9201cb8a8fe29de8a530706`
- 赤坎 `526b1027e6f6e1b12096ed14798920581602c7a0ca0dfe7b120f628c035f5dd1`

开发与预览用 Blender 4.3.2，Cycles CPU，种子 1932。新图均出自本工程，无外部生成图或正式视频。下述合计仅含交付原帧渲染和处理，不含废弃试片或排队时间。

- preview 960 × 540，16 spp，OIDN CPU。25 帧，合计 781.439 秒，单帧 6.807–59.492 秒。
- smoke 320 × 180，4 spp。24 帧，合计 69.041 秒，单帧 2.658–3.245 秒。
- Blender 预览进程采样峰值 1,225,804 KiB。25 份图版，单文件最大 242,760 B。正式生产性能仍待验证。

生成器包括阶地、明渠、旧铺屋、石阶、商会、双清庵、骑楼、三民街块及人群。复验命令见测试记录。先在三个区域分别执行构建命令，输出到 build/，再运行以下命令。最后一条保留东侧硬门槛。

```bash
source scripts/runtime.sh
blender -b build/chikan_1932.blend --python-exit-code 1 -P tests_blender/chikan_paths.py
blender -b --factory-startup --python-exit-code 1 -P tests_blender/run_all.py -- --year 1932
```

另行执行 `bash scripts/t4_render.sh` 和 `python scripts/t4_gallery.py` 生成静帧与图集。五份参考图仍缺，地图尚未配准。未进入 T5，未批准或启动正式生产渲染。
