# 广州湾 1932 · T1 白模与手机端验收报告

**T1 已提交审核，未进入 T2。** PR #1 按所有者指定的 `f33c4160cca4a0a23581910f27826f980d0c4c27` 合并，已核对 main 合并提交 `f224e4e389c033ef5bd7db5dc312ff9db8a29389` 与获批提交的文件树一致。

本次在 Codex Cloud 用 Blender 4.3.2 和 Cycles CPU 构建三区白模。311 项 Python 回归、H01–H20 数据校验、Blender 几何与保存重载测试通过。**待审核的主要问题**是赤坎东侧铺屋进深受限、S05 尾帧看不到巷口、S02 钟楼部分受挡。地图尚未配准，五份参考图缺失。未执行正式渲染，未申请变更生产基线。

[逐帧参数、耗时与图片校验和](https://github.com/chan8898/gzw-1932/blob/6d639cdfd01b58ab05f7defb405f77c10810d0b9/docs/T1_RENDER_RECORD.json) · [历史来源索引](https://github.com/chan8898/gzw-1932/blob/6d639cdfd01b58ab05f7defb405f77c10810d0b9/data/sources_index.yaml)

## 手机图集

点击图片可打开大图。白模与着色图来自同一场景、同一机位。着色依据是对象的形制分级，临时几何按 U 标示。尺寸、位置、涂色等维度须另查原始记录。QA 编号仅用于正交测视图，不进入主片或时间轴。两张原照核验页的右栏在渲染画面之外。

### 西营

#### S02 · 西营海滨行政建筑群白模

[![S02 · 西营海滨行政建筑群白模](https://raw.githubusercontent.com/chan8898/gzw-1932/6d639cdfd01b58ab05f7defb405f77c10810d0b9/previews/T1/S02_white.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/6d639cdfd01b58ab05f7defb405f77c10810d0b9/previews/T1/S02_white.jpg)

E08、E09、V04 记录公使署旧址 B01 与延安路 1 号 B02 隔街相对。 第 575 帧看两院之间的比利时路。院墙和屋面是近似轮廓，钟楼部分受遮挡，弧梯与立面尚未细化。

`previews/T1/S02_white.jpg` · 31,764 字节

#### S02 · 西营街口历史证据着色

[![S02 · 西营街口历史证据着色](https://raw.githubusercontent.com/chan8898/gzw-1932/6d639cdfd01b58ab05f7defb405f77c10810d0b9/previews/T1/S02_evidence.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/6d639cdfd01b58ab05f7defb405f77c10810d0b9/previews/T1/S02_evidence.jpg)

🟢 **A 绿色** 直接或多源证据　🟡 **B 黄色** 间接依据　🟠 **C 橙色** 类比估算　🔴 **U 红色加线框** 未知或临时占位

同机位核对 E08、E09 的主体形制与 R02 街道。 屋面边缘、院墙及远处填充体暂按 U 显示。绿色不表示建筑坐标或原始颜色已核实。

`previews/T1/S02_evidence.jpg` · 69,113 字节

#### S02 · 霞飞大马路转向比利时路

[![S02 · 霞飞大马路转向比利时路](https://raw.githubusercontent.com/chan8898/gzw-1932/6d639cdfd01b58ab05f7defb405f77c10810d0b9/previews/T1/S02_sheet.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/6d639cdfd01b58ab05f7defb405f77c10810d0b9/previews/T1/S02_sheet.jpg)

V04、E09 支持街口空间关系。左至右为第 0、288、575 帧。 临时机位向东、向南各移 2 m，朝向增加 2°，焦距 29 mm。远处街廓和道路终点待配准。

`previews/T1/S02_sheet.jpg` · 49,472 字节

#### QA-XY · 西营整体俯瞰白模

[![QA-XY · 西营整体俯瞰白模](https://raw.githubusercontent.com/chan8898/gzw-1932/6d639cdfd01b58ab05f7defb405f77c10810d0b9/previews/T1/xiying_overview.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/6d639cdfd01b58ab05f7defb405f77c10810d0b9/previews/T1/xiying_overview.jpg)

以 R01、R02 和 V01 的滨岸关系检查布局。按 E06、E27 排除未证实的深水码头。 岸线、潮滩宽度和街区填充均有推测，教堂地块处道路终点未定。

`previews/T1/xiying_overview.jpg` · 44,426 字节

#### S02 · 公使署原照核验栏

[![S02 · 公使署原照核验栏](https://raw.githubusercontent.com/chan8898/gzw-1932/6d639cdfd01b58ab05f7defb405f77c10810d0b9/previews/T1/ref_S02_vs_SP02.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/6d639cdfd01b58ab05f7defb405f77c10810d0b9/previews/T1/ref_S02_vs_SP02.jpg)

左图取 E08 对应的第 575 帧，右栏预留 S-P02。 原照缺失，无法比较钟楼、入口或开间比例。

`previews/T1/ref_S02_vs_SP02.jpg` · 48,772 字节

### 西赤路

#### QA-XC · 西赤路样段整体俯瞰白模

[![QA-XC · 西赤路样段整体俯瞰白模](https://raw.githubusercontent.com/chan8898/gzw-1932/6d639cdfd01b58ab05f7defb405f77c10810d0b9/previews/T1/xichi_road_overview.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/6d639cdfd01b58ab05f7defb405f77c10810d0b9/previews/T1/xichi_road_overview.jpg)

E22 记载 12 km 路线及碎石、黄泥、河沙铺装。V14 提供郊野环境依据。 只建 600 m 样段。6 m 路宽、弯道、鱼塘、窑和村落位置均为工程占位，体块数量不代表户数。

`previews/T1/xichi_road_overview.jpg` · 30,022 字节

### 赤坎

#### S05 · 大通街铺屋白模

[![S05 · 大通街铺屋白模](https://raw.githubusercontent.com/chan8898/gzw-1932/6d639cdfd01b58ab05f7defb405f77c10810d0b9/previews/T1/S05_white.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/6d639cdfd01b58ab05f7defb405f77c10810d0b9/previews/T1/S05_white.jpg)

E17、V09 支持青石条路、单侧明渠和两侧铺屋。 第 288 帧朝南，焦距 28 mm。东侧距坎边的余地不足 12 m，暂用薄体块，进深未验收。

`previews/T1/S05_white.jpg` · 58,780 字节

#### S05 · 大通街历史证据着色

[![S05 · 大通街历史证据着色](https://raw.githubusercontent.com/chan8898/gzw-1932/6d639cdfd01b58ab05f7defb405f77c10810d0b9/previews/T1/S05_evidence.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/6d639cdfd01b58ab05f7defb405f77c10810d0b9/previews/T1/S05_evidence.jpg)

🟢 **A 绿色** 直接或多源证据　🟡 **B 黄色** 间接依据　🟠 **C 橙色** 类比估算　🔴 **U 红色加线框** 未知或临时占位

用 E17、E14 对照上坎街面和古码头高差。 同机位左侧的红色铺屋是截短占位，明渠盖板的位置也待核。绿色只对应形制依据。

`previews/T1/S05_evidence.jpg` · 111,599 字节

#### S05 · 大通街转向四号码头巷口

[![S05 · 大通街转向四号码头巷口](https://raw.githubusercontent.com/chan8898/gzw-1932/6d639cdfd01b58ab05f7defb405f77c10810d0b9/previews/T1/S05_sheet.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/6d639cdfd01b58ab05f7defb405f77c10810d0b9/previews/T1/S05_sheet.jpg)

V09、E14 关联街巷和已离水的 P04。左至右为第 0、288、575 帧。 尾帧朝向铺屋墙面，巷口被遮挡。终点 y 为 3 m，巷口中心 y 为 0 m。保留原路径供审核，未通过成片构图验收。

`previews/T1/S05_sheet.jpg` · 74,809 字节

#### QA-CK · 赤坎整体俯瞰白模

[![QA-CK · 赤坎整体俯瞰白模](https://raw.githubusercontent.com/chan8898/gzw-1932/6d639cdfd01b58ab05f7defb405f77c10810d0b9/previews/T1/chikan_overview.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/6d639cdfd01b58ab05f7defb405f77c10810d0b9/previews/T1/chikan_overview.jpg)

E14、E15、E16 支持高坎与填海区的关系，图中示意 R05、R06 和三民片区 R08。 格网、地块和骑楼进深待配准。仅 P04、P05 具独立阶梯，其余八处保留组记录。

`previews/T1/chikan_overview.jpg` · 69,803 字节

#### S07 · 赤坎商会原照核验栏

[![S07 · 赤坎商会原照核验栏](https://raw.githubusercontent.com/chan8898/gzw-1932/6d639cdfd01b58ab05f7defb405f77c10810d0b9/previews/T1/ref_S07_vs_SP04.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/6d639cdfd01b58ab05f7defb405f77c10810d0b9/previews/T1/ref_S07_vs_SP04.jpg)

左图取第 623 帧，仅检查 E13、V10 所述 B08 与街口的体量关系。右栏预留 S-P04。 原照缺失，现有白模的钟亭未完整入画。比例、开间和构图均待核。

`previews/T1/ref_S07_vs_SP04.jpg` · 54,486 字节

## 实现与可复验范围

- 场景源码提交为 [`18eb66329f033282ecbcfee770eb1d1b5d848502`](https://github.com/chan8898/gzw-1932/commit/18eb66329f033282ecbcfee770eb1d1b5d848502)，本轮图集与逐帧记录归档于 [`6d639cdfd01b58ab05f7defb405f77c10810d0b9`](https://github.com/chan8898/gzw-1932/commit/6d639cdfd01b58ab05f7defb405f77c10810d0b9)。图集使用固定提交的原图地址。
- `gzw_bl/` 提供米制地形、道路和明沟、潮位和泥滩、建筑外包体、太阳位置驱动的 Nishita 天空与太阳灯、Mist 通道、视锥外远景剔除和证据视图。
- 灰阶与试色材质覆盖石灰墙、花岗岩、青砖、红砖、青石、路面、木材、瓦和土壤。测试检查雨痕、积垢、潮湿、微表面、苔藓或地衣节点及材质绑定。试色没有提升证据等级。
- `scripts/` 新增分区构建、静帧渲染、外部降噪与合成、联系表、原照核验栏、渲染记录及批量复验入口。`tests_blender/run_all.py` 实测重载后的网格。未改动 SPEC、任务书、研究原件或 data。
- 11 张 JPEG 含 4 张街景主图、3 张整体俯瞰、2 张三帧联系表、2 张带缺图提示的对照页。7 张单图为 960×540，联系表为 1800×338，对照页为 1920×540。单张上限按 400,000 字节检查，最大 111,599 字节。未用概念图或外部模型。

### 分区构建与确定性

下列对象数包含相机、灯及拆分的网格，不等于历史建筑数量。构建用时包括保存，不含 Blender 进程启动。每区在两个独立进程生成的 manifest 文件逐字节相同。另在测试中保存、重载、重新计算并在同进程再次构建，比较完整记录。没有要求 .blend 容器或跨硬件图像位级相同。

**xiying** · 112 对象 · 1,934 三角面 · 0.673 秒

- 场景 manifest 哈希 `c86edcfd770645d5d4069400efe36164bb84539640c0998b9be5cae0af0ab837`
- JSON 文件 SHA-256 `77db6d5196a9dd73246fd1ce4c8aabdbaa30fbac23674ec1ed8161fd04fe0b31`

**xichi_road** · 20 对象 · 7,646 三角面 · 0.698 秒

- 场景 manifest 哈希 `0e6cbf925593a178f123b0676107c40d18e15755cc41bcc90d07c02a05a242aa`
- JSON 文件 SHA-256 `80d234b45b11a8a7ab9d8d85c5648821478467b21db6f861768d6c493714d61b`

**chikan** · 385 对象 · 31,978 三角面 · 0.89 秒

- 场景 manifest 哈希 `5eeffa5d31d799f42400bd5f1b0e9f30423f5bf2b91cf46aff0785b98e2c54f4`
- JSON 文件 SHA-256 `801ca05a996a68778ef483725626ab33858108db60acebce3ab7f26b6a62e44f`

### 测试结果

| 检查 | 本次结果 |
|---|---|
| 环境 | doctor 通过。CLI 和 bpy 均为 4.3.2，Cycles CPU 可用，外部 OIDN 2.5.1 CPU 可用。五份可选对照资料缺失 |
| 纯 Python | pytest 311 通过，0 失败、0 错误、0 跳过，11.15 秒。Ruff 静态检查通过 |
| 历史规则 | 1932 数据层 H01–H20 通过。110 条来源、61 条对象或组、13 镜头、17 字幕、4,524 帧，重叠后 188.5 秒 |
| 西营 | R01、R02、两条横路分别宽 12、9、8、8 m。两侧明沟宽 0.4 m。射线测得地面 3、3.5、4 m，岸顶 3 m，泥滩 0.5 至 0 m，海面 0 m。潮位改为 0.3 m 后网格与哈希均改变 |
| 西营高度 | B01 檐口 11.4 m、钟楼 15.75 m，B02 檐口 9.2 m。初测 B05 尖塔超出目标 0.0275 m，改按各自底面中心取地面后原断言通过 |
| 西赤路 | R09 中线实测 600.000015 m，路宽 6 m，田面 0 m，塘面 −0.18 m。仅验证工程默认值 |
| 赤坎 | 高坎与填海区分别 5、0 m。R05 共 401 个断面，宽 3.393436 至 4.599613 m。R06 和 R_dz 分别 8、7 m，R08 的 13 段为 8 m |
| 赤坎地标 | B08 檐口 9.6 m、钟亭 13.8 m。P04、P05 各为 20.5 × 2.35 m，36 级、落差 5 m。P04 套用的尺寸仍待核实 |
| Blender | 13 组 PASS 日志。检查有限坐标、网格、来源绑定、地标包围盒、材质模式、U 线框、太阳方向、Mist、透视关键点相对地高、正交相机、重复构建、保存与重载 |
| 负例与缓存 | 以 1941 构建主片触发 H01，西营载入 S05 触发区域不匹配。固定参数重跑 S02 白模末帧命中校验和缓存 |
| 图像 | 下列 15 张静帧均实渲。核对 PNG 哈希和所属 manifest，检查 JPEG 格式、分辨率、非空、字节数，记录每张图对应的原帧和 SHA-256 |

### 史实与验收边界

- H01–H03、H08–H11、H13、H17–H19 已做数据回归。T1 核查来源、路面、街区分离和街道尺度，未验收后续立面、道具、全片文字或所有遮挡。R02 和院墙保留，没有扩大成广场。
- H04、H05、H12、H20 的船舶离岸距离、十处古码头逐处定位、植被及车辆逐帧计数尚不具备验收条件。赤坎现有网格无水体。H06、H07 高度检查仅涵盖当前建筑体块，未覆盖树木和后续细部。
- H14–H16 采用三个独立场景、日间光照和相对地高不超过 3 m 的透视关键点。正交图只用于查验布局。没有检验整段摄影运动或剪辑。
- 大通街西侧保留 12 m 进深。东侧至坎边仅约 2 m，不能容纳同样进深，保留原数据并将截短体标 U。须待配准或所有者裁决，不把这一项计作通过。S02、S05 近似机位只用于 T1，未宣称达到成片构图。
- S-P01、S-P02、S-P03、S-P04、S-M05 缺失，没有完成像素比对或地图配准。材质和光照的工程选择、占位建筑及机位偏差见 [NOTES](../NOTES.md)。未修改历史等级或质量阈值。
- 本轮白模的构建用时和三角面数低于 §16 上限。没有测量进程峰值常驻内存或 1080p 正式单帧耗时，不据此批准正式生产。

### 静帧参数与实测耗时

4 线程、Cycles CPU、24 fps 时间基准、固定种子 1932。smoke 为 320×180、4 spp，无降噪。preview 为 960×540、16 spp，以线性多层 EXR、法线和反照率做外部 OIDN RT high CPU 降噪，合成 Mist 后用 AgX Medium High Contrast、sRGB 输出 PNG，再转为 JPEG。秒数含单帧渲染、处理与写图，不含启动 Blender。焦距单位为毫米，正交视图列出覆盖宽度。

| 区域 | 镜头 / 帧 | 模式 | 预设 | 镜头 | 秒 |
|---|---|---|---|---|---:|
| xiying | QA / 0 | white | preview | 885.0 m | 7.947 |
| xiying | S02 / 575 | evidence | preview | 29.0 mm | 7.176 |
| xiying | S02 / 0 | white | preview | 29.0 mm | 6.682 |
| xiying | S02 / 288 | white | preview | 29.0 mm | 5.980 |
| xiying | S02 / 575 | white | preview | 29.0 mm | 8.595 |
| xiying | S02 / 575 | white | smoke | 29.0 mm | 1.370 |
| xichi_road | QA / 0 | white | preview | 693.0 m | 8.484 |
| xichi_road | S04a / 96 | gray | smoke | 50.0 mm | 1.481 |
| chikan | QA / 0 | white | preview | 632.0 m | 9.368 |
| chikan | S05 / 288 | evidence | preview | 28.0 mm | 12.841 |
| chikan | S05 / 0 | white | preview | 28.0 mm | 16.965 |
| chikan | S05 / 288 | white | preview | 28.0 mm | 15.423 |
| chikan | S05 / 575 | white | preview | 28.0 mm | 15.964 |
| chikan | S05 / 288 | white | smoke | 28.0 mm | 1.750 |
| chikan | S07 / 623 | white | preview | 32.0 mm | 13.934 |

### 复验命令

在已安装依赖的云端工作区使用上列场景源码提交复现本次记录。使用其他提交时，记录中的源码 SHA 会随检出版本改变。

```bash
source scripts/runtime.sh
bash scripts/doctor.sh
python -m gzw.validate --year 1932
pytest -q --junitxml=out/t1-regression.xml
bash scripts/t1_previews.sh
blender -b --factory-startup -t 4 --python-exit-code 1 -P tests_blender/run_all.py -- --year 1932
for region in xiying xichi_road chikan; do
    blender -b --factory-startup -t 4 --python-exit-code 1 -P scripts/build_scene.py -- --region "$region" --year 1932 --out "build/repeat/${region}_1932.blend"
    cmp "build/${region}_manifest.json" "build/repeat/${region}_manifest.json"
done
```
