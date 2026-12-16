# T5 验收报告 · 从西营锚地到赤坎海边街

**待所有者审片。** 首版低清样片净长 **3 分 20.5 秒**，13 镜头、17 条中文字幕。S06→S07 连续测试的 18 对重叠源帧逐像素一致，原有双影已消除。建议先看连续短片，再用全片核对叙事和时码。

- [播放或下载转场测试 · 5 秒 · 24 fps](https://github.com/chan8898/gzw-1932/raw/c4ce216d33496041553186aa55cc56cec917d7c9/review/T5/S06-S07.mp4) · [文件页](https://github.com/chan8898/gzw-1932/blob/c4ce216d33496041553186aa55cc56cec917d7c9/review/T5/S06-S07.mp4)
- [下载全长灰阶中文字幕样片 · 200.5 秒 · 12 fps](https://github.com/chan8898/gzw-1932/raw/c4ce216d33496041553186aa55cc56cec917d7c9/review/T5/GZW1932-Review-12fps.mp4) · [文件页](https://github.com/chan8898/gzw-1932/blob/c4ce216d33496041553186aa55cc56cec917d7c9/review/T5/GZW1932-Review-12fps.mp4)
- [完整测试记录](https://github.com/chan8898/gzw-1932/blob/c4ce216d33496041553186aa55cc56cec917d7c9/docs/T5_TESTS.txt) · [渲染参数、逐帧哈希与视频摘要](https://github.com/chan8898/gzw-1932/blob/c4ce216d33496041553186aa55cc56cec917d7c9/docs/T5_RENDER.json) · [估算和限制](https://github.com/chan8898/gzw-1932/blob/c4ce216d33496041553186aa55cc56cec917d7c9/NOTES.md)

短片有连续 120 帧。全片按 T5 限额为每个三维镜头抽取 24 个时点并持帧，动作会有停顿，不能用它判断正式逐帧运动。两个 MP4 均托管于 Git LFS，普通 Git 对象只含指针。下载后可在手机播放器中打开。无环境音源，长片带静音音轨。

交付复核采用独立 LFS 缓存，两份下载与原件逐字节相同并通过解码。云端网络限制了 GitHub 附件上传及网页跳转后的媒体域名，未验证手机实机播放。

## 首项验收 · 四号古码头出巷

[![左列 T4，右列 T5。自上而下为 S06、混合帧、S07](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/Transition.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/Transition.jpg)

同一时间点取全片第 3908 帧（从零计），左列为已归档 T4，右列为 T5。每列从上到下依次是 S06、溶接结果和 S07。旧移轴差 0.20 在 320 像素宽画面上约为 64 像素。两侧现在使用相同的相机和人车时钟。

[![四号古码头至海边街 · 120 帧缩略动图](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/Seam.gif)](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/Seam.gif)

- 以 S07 首帧为 k=0，S06 第 942–959 帧同步 S07 第 0–17 帧。用二次 Bézier 圆滑连接位移切线，重叠期保持朝东、28 mm、水平机身。k=−42…66 平滑抬升移轴至 0.20，焦点从 6 m 过渡至 18 m，光圈 f/4 过渡至 f/5.6，启用景深。
- 独立渲染 138 张，输出全局 3849–3968 帧。18 对输入的相机矩阵、焦距、移轴、光圈、焦平面、人车时钟和 284 个动态网格变换吻合，PNG 哈希相同。按 1/19 至 18/19 混合后像素差为零。相邻帧低通亮度绝对差均值峰值 5.23655，专项报警值 12。无可见双影或突跳。
- S05、S06、S07 的 576、960、624 帧按 0.135 m 近裁剪包络复核。静态几何连续扫掠最小余量依次为 1.368、1.007、0.664 m，动态对象包围盒逐帧最小余量分别为 6.136、7.565、7.565 m。未检出穿墙。S06 在溶接开始前的远端人车采用 S07 起始姿态，重叠起同步运动。
- S07 获批终帧相机矩阵最大差 5.96×10⁻⁸。商会立面 x=0.66735，钟亭最小留白 14.63%，P04 巷口 x=0.22566，198/200 条无遮挡。原定格区间 312 帧最低 139/200。钟盘附加可读性仍为各面 0/5，不计入强制门禁。

## 施工、回归与文件保护

[PR #5](https://github.com/chan8898/gzw-1932/pull/5) 以审核头 8608f35adc111ceea60c7b00af8449c43639ae61 带 SHA 门禁合并，合并提交 [96e60a7](https://github.com/chan8898/gzw-1932/commit/96e60a7d2899e4c0e1690ed69c7fada2cc37d6d3)。本分支基于该 main。保留[所有者裁决](https://github.com/chan8898/gzw-1932/blob/c4ce216d33496041553186aa55cc56cec917d7c9/docs/T4_OWNER_DECISION.md)、原始 SPEC、研究报告、全部既有图版和历史数据。未更改布局、时长、字幕文字或证据等级。

| 验收内容 | 实测结果 |
|---|---|
| 环境与 H01–H20 | Blender 4.3.2，Cycles CPU，110 条来源，61 个对象或组，数据校验通过 |
| Python | 原 465 项及新增 44 项，509 通过，零失败零跳过。覆盖错误时码、字幕篡改、错位、跳焦、光圈、时钟、图像差异和调色配置 |
| Blender | 三区正式入口、重复构建、保存重载、原全量回归及 T5 专项通过。反例包括轮船靠岸、重复客车、缩深、跨坎、假评级、堵巷和错位 |
| 西营 | S02 外挡 38/200，含扶栏 68/200，直接命中踏面 111、踢面 21、扶栏 30。钟盘 5/5。S03c 两尖塔射线均命中 |
| 海面 | 轮船离岸最近 697.14 m，锚链入水。两组各四艘一人摇橹舢板，两艘平底帆船在 S01b 首中尾均入画 |
| 西赤路 | 客车 5 m/s，28 张透明淡尘插片，0.5 帧快门。牛车 0.9 m/s，跟拍 192 帧均保持 12 m。车轮共 1152 个滚动区间 |
| 赤坎 D | 84 户，12 m 进深、4–5 m 面宽。道路 401 站宽 3.393–4.600 m。六直巷、四支巷、十座干码头实体连通。旧投影仅四项已批差异 |
| 合成 | 24 fps 共 4812 帧，10 处溶接累计 180 帧，净长 200.5 秒。灰阶、试色各输出净图与字幕版，四版均为 640×360 H.264 High、CRF 18、yuv420p、faststart。全长审片 2406 帧 |
| 解码 | 全片五个输出解码通过。两种调色逐条核验 17 条字幕中点、可见边界和空档，末段淡黑单独处理。独立转场检查 120 帧，拒绝错误帧数 |

[复现入口](https://github.com/chan8898/gzw-1932/blob/c4ce216d33496041553186aa55cc56cec917d7c9/scripts/t5_review.sh) 在干净检出顺序构建、回归、渲染和合成。此次分批并行执行，各批次提交、耗时和相机参数见渲染记录。435 张正片镜头及转场素材按最终曲线重算核对，另有 4 张路旁特写。下表秒数为单张任务历时之和，包含并发竞争。

| 区域 | 物件 | 三角面 | 累计秒 | manifest SHA-256 |
|---|---:|---:|---:|---|
| 西营 | 1917 | 6079774 | 1858.651 | `e9f545561c158bacb296f4291d7f26cc9f955d39db1011b3f23b636624d9a877` |
| 西赤路 | 266 | 1347754 | 964.637 | `2f7f4086ec7563dbfcd1640f847db21547502f42b7220b8757fd30070fa7c0a6` |
| 赤坎 | 2520 | 1475840 | 2593.265 | `37c2a6e4ba18779498e0cf97829dc11f8cefc4b2a8941c97550ba963626f2217` |

## 全片图版

每组联系表从左到右为首、中、尾帧，点击可放大。三维场景取自实际 Blender 工程。首中尾及证据图均为 960×540、16 spp、OIDN。其余抽样和连续短片为 320×180、4 spp。低清样片对 4 spp 抽样图在缩放前混合 90% OIDN 低动态范围降噪结果，独立 5 秒短片保留原始噪声。主景图为调色前的材质试览，片头、插图、片尾另列成片解码截图。地图和标题为程序绘制的二维图层。

**形制图例**　🟢 A 直接依据　🟡 B 间接支持　🟠 C 类比推定　🔴 U 红色线框表示未知或工程估算。颜色不代表地理位置、颜色本身和尺寸同时获证。

### S00 · 示意地图

00:00.000 至 00:10.000，含入点重叠。岸线与西赤路为 U 级示意，未完成地图配准。

[![示意地图 · 首中尾](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S00_sheet.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S00_sheet.jpg)

**灰阶字幕版片头**

[![灰阶字幕版片头](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/Opening.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/Opening.jpg)


### S01a · 西营外海锚地

00:09.500 至 00:19.500，含入点重叠。V15、E27。轮船形制、船只间距与漂移为估算。

[![西营外海锚地 · 场景](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S01a_view.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S01a_view.jpg)

[![西营外海锚地 · 首中尾](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S01a_sheet.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S01a_sheet.jpg)

[![西营外海锚地 · 形制证据](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S01a_evidence.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S01a_evidence.jpg)

[![西营外海锚地 · 抽样动态](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S01a_movement.gif)](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S01a_movement.gif)


### S01b · 浅滩与帆船

00:18.750 至 00:28.750，含入点重叠。V01、E27。以薄雾处理待核的低平岸线，帆船取镜头内 U 级位置。

[![浅滩与帆船 · 场景](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S01b_view.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S01b_view.jpg)

[![浅滩与帆船 · 首中尾](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S01b_sheet.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S01b_sheet.jpg)

[![浅滩与帆船 · 形制证据](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S01b_evidence.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S01b_evidence.jpg)


### S02 · 霞飞大马路与比利时路

00:28.000 至 00:52.000，含入点重叠。V04。两座历史建筑年代有争议，街景调度属估算。

[![霞飞大马路与比利时路 · 场景](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S02_view.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S02_view.jpg)

[![霞飞大马路与比利时路 · 首中尾](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S02_sheet.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S02_sheet.jpg)

[![霞飞大马路与比利时路 · 形制证据](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S02_evidence.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S02_evidence.jpg)


### S03a · 比利时路西行

00:51.250 至 01:03.250，含入点重叠。B01、B02。院墙及沿街绿荫的细节为推定。

[![比利时路西行 · 首中尾](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S03a_sheet.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S03a_sheet.jpg)

[![比利时路西行 · 形制证据](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S03a_evidence.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S03a_evidence.jpg)


### S03b · 东方汇理银行

01:02.500 至 01:14.500，含入点重叠。B06、E12。拱券主体有资料依据，邻楼采用简化体块。

[![东方汇理银行 · 首中尾](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S03b_sheet.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S03b_sheet.jpg)

[![东方汇理银行 · 形制证据](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S03b_evidence.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S03b_evidence.jpg)


### S03c · 维多尔天主教堂

01:13.500 至 01:25.500，含入点重叠。B05、E12。原街段缺 1932 年实拍，树冠分布为估算。

[![维多尔天主教堂 · 场景](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S03c_view.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S03c_view.jpg)

[![维多尔天主教堂 · 首中尾](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S03c_sheet.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S03c_sheet.jpg)

[![维多尔天主教堂 · 形制证据](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S03c_evidence.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S03c_evidence.jpg)


### S04a · 西赤路公共汽车

01:25.000 至 01:33.000，含入点重叠。V14、E22、E27。红土田、路基与稀疏村落，代表段 600 m。扬尘和班车位置为 U。

[![西赤路公共汽车 · 场景](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S04a_view.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S04a_view.jpg)

[![西赤路公共汽车 · 首中尾](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S04a_sheet.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S04a_sheet.jpg)

[![西赤路公共汽车 · 形制证据](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S04a_evidence.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S04a_evidence.jpg)

[![西赤路公共汽车 · 抽样动态](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S04a_movement.gif)](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S04a_movement.gif)


### S04b · 高脚牛车与路线插图

01:32.000 至 01:40.000，含入点重叠。E22、E28。道路距离由二维示意图表达，村、窑、塘的位置未配准。

[![高脚牛车与路线插图 · 场景](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S04b_view.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S04b_view.jpg)

[![高脚牛车与路线插图 · 首中尾](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S04b_sheet.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S04b_sheet.jpg)

[![高脚牛车与路线插图 · 形制证据](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S04b_evidence.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S04b_evidence.jpg)

[![高脚牛车与路线插图 · 抽样动态](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S04b_movement.gif)](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S04b_movement.gif)

**试色字幕版插图**

[![试色字幕版插图](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/Route.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/Route.jpg)

**牛车侧后方**

[![牛车侧后方](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/Ox.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/Ox.jpg)

**村落**

[![村落](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/Village.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/Village.jpg)

**砖窑**

[![砖窑](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/Kiln.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/Kiln.jpg)

**鱼塘**

[![鱼塘](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/Pond.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/Pond.jpg)


### S05 · 赤坎大通街

01:39.250 至 02:03.250，含入点重叠。R05。方案 D 保留全部 84 户，历史坐标与支巷拓扑仍为 U。

[![赤坎大通街 · 场景](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S05_view.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S05_view.jpg)

[![赤坎大通街 · 首中尾](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S05_sheet.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S05_sheet.jpg)

[![赤坎大通街 · 形制证据](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S05_evidence.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S05_evidence.jpg)


### S06 · 四号古码头

02:03.250 至 02:43.250，含入点重叠。P04 尺寸参照 P05，套用属 C。36 级、5 m 落差，中间保留平台。

[![四号古码头 · 场景](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S06_view.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S06_view.jpg)

[![四号古码头 · 首中尾](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S06_sheet.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S06_sheet.jpg)

[![四号古码头 · 形制证据](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S06_evidence.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S06_evidence.jpg)


### S07 · 海边街与商会钟亭

02:42.500 至 03:08.500，含入点重叠。V10。保留获批 300° 定格，骑楼色彩与人车位置为估算。

[![海边街与商会钟亭 · 场景](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S07_view.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S07_view.jpg)

[![海边街与商会钟亭 · 首中尾](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S07_sheet.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S07_sheet.jpg)

[![海边街与商会钟亭 · 形制证据](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S07_evidence.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S07_evidence.jpg)


### S99 · 片尾来源卡

03:08.500 至 03:20.500，含入点重叠。原第 17 条字幕承载证据说明及来源。净图需配套 SRT，烧录版已合并。

[![片尾来源卡 · 首中尾](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S99_sheet.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/S99_sheet.jpg)

**灰阶字幕版片尾**

[![灰阶字幕版片尾](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/End.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/End.jpg)


## 仍需复审

五份可选参考图缺失。下方对照位明确标缺，不将缺失记录当作实景比对。船位、民居细节、人车调度、巷道位置及色彩保持原证据等级。稀疏样片存在持帧和清晰度切换，低采样短片可见噪声。正式画质与生产性能尚未验证。PR #6 等待所有者复审，不合并，不启动 T6。

[![S02 历史参考图缺失](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/ref_S02_vs_SP02.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/ref_S02_vs_SP02.jpg)

[![S07 历史参考图缺失](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/ref_S07_vs_SP04.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/c4ce216d33496041553186aa55cc56cec917d7c9/previews/T5/ref_S07_vs_SP04.jpg)
