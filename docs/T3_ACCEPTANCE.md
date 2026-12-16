# 广州湾 1932 · T3 西营街景与程序化资产验收

西营四个镜头已加入行道树、庭院植被、木电杆与分镜人群。S02 另有古榕、巡警及一辆双轮人力车。**请复审 S02 遮挡统计、S03c 双塔与树冠，以及独立道具和人物动作。** 全部图片来自本次 Codex Cloud 的 Blender 4.3.2 Cycles CPU 静帧。点按可放大。

[完整测试输出](https://github.com/chan8898/gzw-1932/blob/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/docs/T3_TEST_RESULTS.txt) · [逐帧记录](https://github.com/chan8898/gzw-1932/blob/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/docs/T3_RENDER_RECORD.json) · [估算及资源预算](https://github.com/chan8898/gzw-1932/blob/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/NOTES.md) · [史料索引](https://github.com/chan8898/gzw-1932/blob/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/data/sources_index.yaml) · [T4 强制项](https://github.com/chan8898/gzw-1932/blob/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/docs/T4_REQUIRED.md)

**复验**　350 项 Python 测试通过，零失败、零跳过。H01–H20 数据校验、Blender 全量回归与三区保存重载通过。S02 末帧外部遮挡 **19%**，满足所有者指定的 30% 硬门槛。含扶栏为 **34%**，只认水平踏面时未直视率为 **44.5%**，后两项均超 30%。未改相机、台阶、扶栏或历史坐标。

**范围**　赤坎铺屋进深 12 m 仍未通过，保留到 T4 强制验收。西赤路交通、海上船只和赤坎人群仅作独立试件或路径测试。地图未配准，五份可选参考资料缺失。未启动 T4，未执行正式生产渲染。

## S02 · 西营海滨行政建筑群

第 575 帧。E08、E09、E21、E25、E28、V04。右为公使署和院角古榕，左为延安路 1 号，路中有车夫和黄包车。巡警在院墙外。树位、树冠、线路及人物调度为工程估算。

[![S02 西营街景](https://raw.githubusercontent.com/chan8898/gzw-1932/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/previews/T3/S02.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/previews/T3/S02.jpg)

`previews/T3/S02.jpg` · 133,837 字节

### 同机位对照

上为获批 T2，下为 T3。独立检出并重建审核版本，核对镜头、焦距、移轴、旋转、采样、种子、曝光和薄雾。原有建筑证据等级不变。

[![S02 上 T2 下 T3](https://raw.githubusercontent.com/chan8898/gzw-1932/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/previews/T3/S02_compare.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/previews/T3/S02_compare.jpg)

`previews/T3/S02_compare.jpg` · 212,770 字节

### 黄包车跟拍 · 3 秒

隔离试件，E28。24 fps 动作每 3 帧取样一次，24 张 320 × 180、4 spp 的 smoke 静帧合成循环 GIF。以与车轴相同的速度跟拍，车轮转动和腿部动作来自 Blender。用于检查运动，无正式视频输出。

[![黄包车 3 秒动态检查](https://raw.githubusercontent.com/chan8898/gzw-1932/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/previews/T3/Tracking.gif)](https://raw.githubusercontent.com/chan8898/gzw-1932/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/previews/T3/Tracking.gif)

`previews/T3/Tracking.gif` · 316,176 字节

### S02 · 西营街景证据图

E08、E09、V04。院角与行人路径待核。着色只表示形制，不能用于证明精确位置、数量、时代细节或颜色。

🟢 **A 绿** 直接或多源证据　🟡 **B 黄** 间接依据　🟠 **C 橙** 类比估算　🔴 **U 红加线框** 未知或工程占位

[![西营街景形制证据](https://raw.githubusercontent.com/chan8898/gzw-1932/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/previews/T3/S02_evidence.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/previews/T3/S02_evidence.jpg)

`previews/T3/S02_evidence.jpg` · 243,714 字节

### S02 · 西营街景首中尾

E08、E09、V04。从左至右为第 0、288、575 帧。院角与行人路径待核。

[![西营街景联系表](https://raw.githubusercontent.com/chan8898/gzw-1932/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/previews/T3/S02_sheet.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/previews/T3/S02_sheet.jpg)

`previews/T3/S02_sheet.jpg` · 172,483 字节

S-P02 原照缺失，右栏为缺图提示，暂不能进行影像比对。

[![S02 与缺图提示](https://raw.githubusercontent.com/chan8898/gzw-1932/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/previews/T3/ref_S02_vs_SP02.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/previews/T3/ref_S02_vs_SP02.jpg)

`previews/T3/ref_S02_vs_SP02.jpg` · 152,812 字节

## S03c · 绿荫路双尖塔

第 287 帧。E12、E21、V05。树冠间可见双尖塔。塔高和轴线仍待配准。

[![绿荫路双尖塔](https://raw.githubusercontent.com/chan8898/gzw-1932/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/previews/T3/S03c.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/previews/T3/S03c.jpg)

`previews/T3/S03c.jpg` · 154,885 字节

### S03c · 绿荫路双尖塔证据图

E12、E21、V05。树冠间可见双尖塔。塔高和轴线仍待配准。着色只表示形制，不能用于证明精确位置、数量、时代细节或颜色。

🟢 **A 绿** 直接或多源证据　🟡 **B 黄** 间接依据　🟠 **C 橙** 类比估算　🔴 **U 红加线框** 未知或工程占位

[![绿荫路双尖塔形制证据](https://raw.githubusercontent.com/chan8898/gzw-1932/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/previews/T3/S03c_evidence.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/previews/T3/S03c_evidence.jpg)

`previews/T3/S03c_evidence.jpg` · 262,920 字节

### S03c · 绿荫路双尖塔首中尾

E12、E21、V05。从左至右为第 0、144、287 帧。树冠间可见双尖塔。塔高和轴线仍待配准。

[![绿荫路双尖塔联系表](https://raw.githubusercontent.com/chan8898/gzw-1932/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/previews/T3/S03c_sheet.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/previews/T3/S03c_sheet.jpg)

`previews/T3/S03c_sheet.jpg` · 214,164 字节

## S03a · 比利时路与院墙

第 287 帧。E08、E09、E21、V04。院墙开口、树列缺口及廊下明暗待核。

[![比利时路与院墙](https://raw.githubusercontent.com/chan8898/gzw-1932/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/previews/T3/S03a.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/previews/T3/S03a.jpg)

`previews/T3/S03a.jpg` · 116,463 字节

### S03a · 比利时路与院墙证据图

E08、E09、E21、V04。院墙开口、树列缺口及廊下明暗待核。着色只表示形制，不能用于证明精确位置、数量、时代细节或颜色。

🟢 **A 绿** 直接或多源证据　🟡 **B 黄** 间接依据　🟠 **C 橙** 类比估算　🔴 **U 红加线框** 未知或工程占位

[![比利时路与院墙形制证据](https://raw.githubusercontent.com/chan8898/gzw-1932/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/previews/T3/S03a_evidence.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/previews/T3/S03a_evidence.jpg)

`previews/T3/S03a_evidence.jpg` · 206,827 字节

### S03a · 比利时路与院墙首中尾

E08、E09、E21、V04。从左至右为第 0、144、287 帧。院墙开口、树列缺口及廊下明暗待核。

[![比利时路与院墙联系表](https://raw.githubusercontent.com/chan8898/gzw-1932/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/previews/T3/S03a_sheet.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/previews/T3/S03a_sheet.jpg)

`previews/T3/S03a_sheet.jpg` · 167,246 字节

## S03b · 银行街角

第 287 帧。E12、E21、V06。保留原街角近距离裁切，银行坐标、路宽和街树细节待核。

[![银行街角](https://raw.githubusercontent.com/chan8898/gzw-1932/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/previews/T3/S03b.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/previews/T3/S03b.jpg)

`previews/T3/S03b.jpg` · 111,467 字节

### S03b · 银行街角证据图

E12、E21、V06。保留原街角近距离裁切，银行坐标、路宽和街树细节待核。着色只表示形制，不能用于证明精确位置、数量、时代细节或颜色。

🟢 **A 绿** 直接或多源证据　🟡 **B 黄** 间接依据　🟠 **C 橙** 类比估算　🔴 **U 红加线框** 未知或工程占位

[![银行街角形制证据](https://raw.githubusercontent.com/chan8898/gzw-1932/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/previews/T3/S03b_evidence.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/previews/T3/S03b_evidence.jpg)

`previews/T3/S03b_evidence.jpg` · 181,773 字节

### S03b · 银行街角首中尾

E12、E21、V06。从左至右为第 0、144、287 帧。保留原街角近距离裁切，银行坐标、路宽和街树细节待核。

[![银行街角联系表](https://raw.githubusercontent.com/chan8898/gzw-1932/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/previews/T3/S03b_sheet.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/previews/T3/S03b_sheet.jpg)

`previews/T3/S03b_sheet.jpg` · 164,815 字节

## 独立模型近景

以下均为独立诊断场景。地面、背景、试色与试件相机不写入历史镜头表。动作联系表从左到右为第 0、6、12 帧，间隔 0.25 秒，每帧独立渲染。

### 黄包车与拉车动作

E28、V04。双杆、车篷、直径 1.1 m 双轮。服饰与车篷细部为估计。

[![黄包车与拉车动作](https://raw.githubusercontent.com/chan8898/gzw-1932/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/previews/T3/Pull.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/previews/T3/Pull.jpg)

`previews/T3/Pull.jpg` · 72,225 字节

**黄包车与拉车动作 · 三帧动作**　E28、V04。双杆、车篷、直径 1.1 m 双轮。服饰与车篷细部为估计。

[![黄包车与拉车动作动作](https://raw.githubusercontent.com/chan8898/gzw-1932/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/previews/T3/Pull_motion.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/previews/T3/Pull_motion.jpg)

`previews/T3/Pull_motion.jpg` · 107,003 字节

### 普通行人步行

E28、V04。对襟短衣、长裤、草鞋。帽形、面料和步态为工程设定。

[![普通行人步行](https://raw.githubusercontent.com/chan8898/gzw-1932/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/previews/T3/Walk.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/previews/T3/Walk.jpg)

`previews/T3/Walk.jpg` · 32,264 字节

**普通行人步行 · 三帧动作**　E28、V04。对襟短衣、长裤、草鞋。帽形、面料和步态为工程设定。

[![普通行人步行动作](https://raw.githubusercontent.com/chan8898/gzw-1932/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/previews/T3/Walk_motion.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/previews/T3/Walk_motion.jpg)

`previews/T3/Walk_motion.jpg` · 48,481 字节

### 挑担与两只竹筐

E28、V10。短打、斗笠与扁担。负重和竹编结构简化，未布置进赤坎。

[![挑担与两只竹筐](https://raw.githubusercontent.com/chan8898/gzw-1932/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/previews/T3/Carry.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/previews/T3/Carry.jpg)

`previews/T3/Carry.jpg` · 45,585 字节

**挑担与两只竹筐 · 三帧动作**　E28、V10。短打、斗笠与扁担。负重和竹编结构简化，未布置进赤坎。

[![挑担与两只竹筐动作](https://raw.githubusercontent.com/chan8898/gzw-1932/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/previews/T3/Carry_motion.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/previews/T3/Carry_motion.jpg)

`previews/T3/Carry_motion.jpg` · 69,796 字节

### 巡警、站立与蹲坐

E28、V04、SPEC §8.3。中间为白盔、卡其制服巡警，两侧为普通居民。制服剪裁未核。

[![巡警、站立与蹲坐](https://raw.githubusercontent.com/chan8898/gzw-1932/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/previews/T3/Uniform.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/previews/T3/Uniform.jpg)

`previews/T3/Uniform.jpg` · 47,698 字节

### 分层大叶榄仁

E21、V04。分层水平轮生枝与枝端叶片。约 5% 红色老叶只在试色中区分。

[![分层大叶榄仁](https://raw.githubusercontent.com/chan8898/gzw-1932/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/previews/T3/Terminalia.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/previews/T3/Terminalia.jpg)

`previews/T3/Terminalia.jpg` · 89,794 字节

### 依墙榕与气根

E21、V10。沿独立测试墙下垂的根帘。墙体和根系形态为算法试件。

[![依墙榕与气根](https://raw.githubusercontent.com/chan8898/gzw-1932/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/previews/T3/Banyan.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/previews/T3/Banyan.jpg)

`previews/T3/Banyan.jpg` · 129,406 字节

### 庭院棕榈与普通灌木

E21、S-P07。羽叶形态为试作，品种与叶色未知。

[![庭院棕榈与普通灌木](https://raw.githubusercontent.com/chan8898/gzw-1932/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/previews/T3/Garden.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/previews/T3/Garden.jpg)

`previews/T3/Garden.jpg` · 76,848 字节

### 木板手推车与空白木匾

E28、E29、V10、H09。木匾无字，车身与招牌均无真实店家指向。

[![木板手推车与空白木匾](https://raw.githubusercontent.com/chan8898/gzw-1932/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/previews/T3/Handcart.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/previews/T3/Handcart.jpg)

`previews/T3/Handcart.jpg` · 52,329 字节

### 高脚牛车

E28、V14。直径 1.6 m 实木轮，简化耕牛有四肢步行循环。车架和套具待核。

[![高脚牛车](https://raw.githubusercontent.com/chan8898/gzw-1932/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/previews/T3/Ox.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/previews/T3/Ox.jpg)

`previews/T3/Ox.jpg` · 49,823 字节

### 西赤路客车试件

E27、V14。仅以 S04a 身份在隔离环境生成一辆无字客车。外形 U，未写入现有西赤路场景。

[![西赤路客车试件](https://raw.githubusercontent.com/chan8898/gzw-1932/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/previews/T3/S04a.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/previews/T3/S04a.jpg)

`previews/T3/S04a.jpg` · 43,401 字节

### 六米舢板

E27、S-D10。一人划桨，座板和桨架为简化形态。

[![六米舢板](https://raw.githubusercontent.com/chan8898/gzw-1932/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/previews/T3/Sampan.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/previews/T3/Sampan.jpg)

`previews/T3/Sampan.jpg` · 34,700 字节

### 平底木帆船

E27、V15。长 16 m，双撑条硬帆。帆形与吨位关系未核。

[![平底木帆船](https://raw.githubusercontent.com/chan8898/gzw-1932/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/previews/T3/Junk.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/previews/T3/Junk.jpg)

`previews/T3/Junk.jpg` · 46,007 字节

### 沿海锚泊轮船

E27、V15。长 70 m，单烟囱，无字无旗，锚链延至水线以下。上层建筑为 U 级简化外形。

[![沿海锚泊轮船](https://raw.githubusercontent.com/chan8898/gzw-1932/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/previews/T3/Steamer.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/ddc0fe1a1501598b71a5b9f31650157f6f2424a8/previews/T3/Steamer.jpg)

`previews/T3/Steamer.jpg` · 38,401 字节

## 自动验收与适用范围

| S02 末帧首命中 | 条数 |
|---|---:|
| 水平踏面 | 111 |
| 台阶竖面 | 21 |
| 自身扶栏 | 30 |
| 院墙、门柱、压顶 | 28 + 6 + 1 |
| 车夫（斗笠、头部） | 2 + 1 |

大台阶每级 10 点，共 200 条。外部遮挡 38/200，计入扶栏 68/200，只接受水平踏面时 89/200 未直视。第 17 至 23 秒按整秒另测七次，均为 35/200 外部遮挡。南面钟盘要求完整五条命中，空、缺、多、错均拒绝。S02 南立面中心 x = 0.622446，B02 东北角 x = 0.162414，塔尖最小留白 24.10%。S03c 双尖塔最小留白 40.19%。所有指定点首命中正确。

- 西营有 191 株行道树、1 株古榕、2 株庭院棕榈、29 根木电杆。最高树约 13.958 m，老叶占 5.036%。树干和叶簇网格链接到场景外的原型集合，叶片透明图在证据模式也生效。射线按几何插片检测，未用透明像素豁免遮挡。
- S02 含车夫和巡警共 4 人，S03a、S03b、S03c 分别 2、2、4 人。13 骨骼共享骨架，步频 1.8 Hz。以连续路径和净空包络检查人际、建筑、树干、电杆和车辆，最小相机平面净距下界 17.344 m。28 个车夫姿态实测握杆最大偏差 1.39 cm，腿部避开车厢和轮组。未做逐根手指或软布碰撞。
- 黄包车速度 1.22 m/s，轮径 1.1 m，角速度约 2.218 rad/s。两轮逐帧检查 1,152 个区间，另测独立手推车、牛车、客车及人力车的 720 个区间。反例覆盖 5% 滑转、轮径错误、路径穿墙、额外客车、跨区客车、错误船长或帆数、近岸轮船、非法人物角色及动作。
- Python 原 333 项和新增 17 项通过。Blender 测试输出有 50 组 PASS，包含原 T2 五座地标、接缝、12 个参数试件及构图反例。S05、S07 仅测隔离通行带人数（8 和 12），未在赤坎布置。没有把 H01–H20 数据层通过扩展为未施工镜头通过。

### T3 性能实测

Codex Cloud，4 个 CPU 线程。构建耗时取两次独立构建中较长值，构建和预览内存分别列 Blender 进程的峰值 RSS（MiB），不含独立 OIDN 进程。西营为本轮 16 张街景预览，另两区各用既有场景中帧独立测一次。多任务并行会影响耗时。没有执行 final，不能据此判定 1080p、64 spp 的 120 秒目标。

| 区域 | 对象 | 实例展开三角面 | 构建秒 | 构建 MiB | 预览 MiB | 预览每帧秒 |
|---|---:|---:|---:|---:|---:|---:|
| 西营 | 1,685 | 6,044,982 | 10.229 | 394.8 | 964.2 | 20.829–79.741 |
| 西赤路 | 20 | 7,646 | 1.669 | 263.6 | 618.4 | 25.497 |
| 赤坎 | 385 | 31,978 | 2.691 | 288.0 | 660.1 | 81.271 |

- xiying manifest `a6e685c22d9c90de911dc00bcda6157b8064e92f5142f159dff72fb770cc5da8`
- xichi_road manifest `40cb0e10712419e10a14d2f1c7d2bd513724fd88af56a606b0c4aea1386a7cbb`
- chikan manifest `e1e6f3fb8480811ea0418013b1191a134d3abcbd189274c860904fbfb624ef2e`

## 版本与复验

PR #3 在合并前核实头为 `05de7b7281aa3415ab95e2e59bb50411d9ef7277`，按指定 SHA 合并。main 合并提交 `f7836d2541ee12d99a4a93dc0fe81fa75aaae4fd` 树与批准头一致。原 T1、T2 图片、历史研究、场景数据、规格、T4 清单未变。

街景源码 `abac8f7`，独立试件 `9a209e5`，探针 `16d458f`。在 `60a54b2` 把原型独立保存后，西营两次重建的 manifest 仍与渲染版本逐字节相等，13 个试件摘要也相同。独立重渲 S02 末帧耗时 54.901 秒，PNG SHA-256 与原帧一致，详见测试记录。

交付记录包含 38 帧 960 × 540、16 spp 预览和 24 帧 smoke，种子 1932，AgX、sRGB，preview 使用 OIDN 2.5.1。记录内 62 帧合计 1124.770 秒，按各帧处理与写盘时间累加，不计构建、重复验证和启动。30 张 JPEG 和 1 张 GIF 最大 316,176 字节。提交号、源场景摘要、相机、帧号、逐帧用时和文件校验值见逐帧记录。

完整检出并配置开发工具后，以下两条脚本可重建全部预览及图集。运行时保留审核基线 Git 历史，记录将使用当前源码提交。

```bash
source scripts/runtime.sh
bash scripts/t3_street.sh
bash scripts/t3_verify.sh
```
