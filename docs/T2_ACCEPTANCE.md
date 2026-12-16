# 广州湾 1932 · T2 西营历史地标验收报告

本轮在 [审核基线 05e6b6f](https://github.com/chan8898/gzw-1932/commit/05e6b6f83d9fec60ac06b22f661a3bff38336e2f) 上补强原 PR #3。**请复审三处转角修复、隔离试件及 S02 遮挡口径。** 本轮未改 1932 年参数、机位、SPEC、历史资料和 T1 原图。仅用 Codex Cloud 与 Blender 4.3.2 Cycles CPU 做静帧预览。

**S02 外部遮挡达标，直接可见性仍有局限。** 按 §11.0 在大台阶每级水平踏面取 10 点，20 级共 200 条，按首次交点及其世界法线分项。原报告把台阶网格的 135 次命中都记作水平踏面，本轮已更正。

| 首次命中 | 条数 | 占比 |
|---|---:|---:|
| 水平踏面 | 114 | 57% |
| 台阶竖面 | 21 | 10.5% |
| 楼梯自身扶栏 | 30 | 15% |
| 外部障碍（院墙 28、门柱 6、压顶 1） | 35 | 17.5% |

- **大台阶整体受外部遮挡**为 35/200 = **17.5%，通过**。沿用原 PR 对 §11.0 的解释，包含扶栏的楼梯整体是目标，主要检查外部遮挡物。30% 硬门槛保持，60 条通过、61 条拒绝。植被未加入，后续仍须重测。
- **台阶被遮挡（含自身扶栏）**为 (35 + 30)/200 = **32.5%，超过 30%**。这项衡量是否直接看到台阶网格，竖面也算台阶。再限定为只接受水平踏面，未直视比例为 (35 + 30 + 21)/200 = **43%，也超过 30%**。两项均未按 30% 判为通过。
- 南钟盘中心与上下左右 5/5 首命中刻线或指针。抽查固定 301°、32 mm 下的 71 个范围内位置，5 个满足原构图检查，其中最多直视 123 处水平踏面，最多命中 137 处台阶。抽查非穷举，未改机位或移动遮挡物。

**复验结果**　Python 原 311 项和新增 22 项全部通过。新增 4 个正例或边界通过，18 个反例如期拒绝，含钟盘键缺失、空列表、4/6 条、未命中、打到屋顶，台阶射线缺失或多余、统计不一致、伪装同名前缀和 61/200 超限。Blender 完整回归通过，含 12 组几何变体、4 组非法参数、23 项构图反例及 10 项地标反例。H01–H20 数据层通过，三区重复生成及保存重载一致。

[逐帧渲染记录](https://github.com/chan8898/gzw-1932/blob/f26429def2332326f0b8438612ecb57e93a5a8ff/docs/T2_RENDER_RECORD.json) · [试件记录](https://github.com/chan8898/gzw-1932/blob/f26429def2332326f0b8438612ecb57e93a5a8ff/docs/T2_SPECIMENS.json) · [测试输出](https://github.com/chan8898/gzw-1932/blob/f26429def2332326f0b8438612ecb57e93a5a8ff/docs/T2_TEST_RESULTS.txt) · [估算与冲突](https://github.com/chan8898/gzw-1932/blob/f26429def2332326f0b8438612ecb57e93a5a8ff/NOTES.md) · [T4 强制解决清单](https://github.com/chan8898/gzw-1932/blob/f26429def2332326f0b8438612ecb57e93a5a8ff/docs/T4_REQUIRED.md)

**仍未通过**　赤坎大通街东侧铺屋进深不足 12 m，保留 T4 强制验收。地图尚未配准，五份可选参考资料缺失。未启动 T3 或正式生产渲染。

## 转角近景复核

左为审核基线，右为修复后。相同相机、曝光、采样和随机种子。原先黑色竖带处实测有两层重合外表面。改由正背墙贯通、侧墙内收，错开隅石接头，并分开券脚的柱身、柱头与柱脚。沿两个外法线分别测墙皮和隅石，272 个采样点从每点两层变为一层，两版均未检出缺面。檐线网格无零面积面。修复后横向细暗边与突出线脚、退进窗洞的阴影位置一致。结论限于所查部位。

### B01 公使署东南角 · 左修复前，右修复后

E08、V04。80 个墙体采样点。关注腰线下黑块和上层券脚，分缝待原照核实。

[![B01 公使署东南角接缝对比](https://raw.githubusercontent.com/chan8898/gzw-1932/f26429def2332326f0b8438612ecb57e93a5a8ff/previews/T2/B01_joints.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/f26429def2332326f0b8438612ecb57e93a5a8ff/previews/T2/B01_joints.jpg)

`previews/T2/B01_joints.jpg` · 218,950 字节

### B02 延安路 1 号东北角 · 左修复前，右修复后

E09、V04。96 个墙体与隅石采样点。北廊逆光，隅石分段属估计。

[![B02 延安路 1 号东北角接缝对比](https://raw.githubusercontent.com/chan8898/gzw-1932/f26429def2332326f0b8438612ecb57e93a5a8ff/previews/T2/B02_joints.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/f26429def2332326f0b8438612ecb57e93a5a8ff/previews/T2/B02_joints.jpg)

`previews/T2/B02_joints.jpg` · 122,513 字节

### B06 东方汇理银行东南角 · 左修复前，右修复后

E12、V06。96 个墙体与隅石采样点。关注窗间墙和转角，细部尺寸待核。

[![B06 东方汇理银行东南角接缝对比](https://raw.githubusercontent.com/chan8898/gzw-1932/f26429def2332326f0b8438612ecb57e93a5a8ff/previews/T2/B06_joints.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/f26429def2332326f0b8438612ecb57e93a5a8ff/previews/T2/B06_joints.jpg)

`previews/T2/B06_joints.jpg` · 219,605 字节

## 参数化试件 · 不进入历史场景

B01 的开间数现在联动底层门窗与分缝、中央三间凸出的收口、侧门与小梯定位。南、东两面均按支承形式生成券或方柱平梁。以 2 cm 间距在两层横扫净空，验证实际跨数和拱顶截面。3、5、7、9、11 间分别生成两种支承。B03 一层、两层均逐层测出 12 跨，复核窗洞、腰线、檐高与屋脊。12 份几何指纹互异，计算只取网格、变换与阵列信息。

试件在空场景用项目深拷贝生成，不保存场景，检查原记录未变。拒绝未知支承、两开间和 B03 的零层、三层。对照图中每组相机参数一致。

### B01 七开间 · 上下对照

E08。上为现用券廊，下为方柱试件。七开间仍待 S-P02 核对。

[![B01 七开间试件](https://raw.githubusercontent.com/chan8898/gzw-1932/f26429def2332326f0b8438612ecb57e93a5a8ff/previews/T2/QA_B01_7.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/f26429def2332326f0b8438612ecb57e93a5a8ff/previews/T2/QA_B01_7.jpg)

`previews/T2/QA_B01_7.jpg` · 175,679 字节

### B01 九开间 · 上下对照

E08。上为券廊，下为方柱。九开间仅作工程测试。

[![B01 九开间试件](https://raw.githubusercontent.com/chan8898/gzw-1932/f26429def2332326f0b8438612ecb57e93a5a8ff/previews/T2/QA_B01_9.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/f26429def2332326f0b8438612ecb57e93a5a8ff/previews/T2/QA_B01_9.jpg)

`previews/T2/QA_B01_9.jpg` · 180,153 字节

### B03 西营邮政局 · 上下对照

E10。上为现用一层，檐高 5.5 m、脊高 7 m。下为两层试件，檐高 10.1 m、脊高 11.6 m。层数与尺寸均未核定。

[![B03 西营邮政局试件](https://raw.githubusercontent.com/chan8898/gzw-1932/f26429def2332326f0b8438612ecb57e93a5a8ff/previews/T2/QA_B03.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/f26429def2332326f0b8438612ecb57e93a5a8ff/previews/T2/QA_B03.jpg)

`previews/T2/QA_B03.jpg` · 142,843 字节

## 西营镜头与五座地标

点图可放大。灰阶图和证据图共用相机。证据颜色只对应形制，不能用于判定开间、颜色、位置、年代或尺寸。参见[史料索引](https://github.com/chan8898/gzw-1932/blob/f26429def2332326f0b8438612ecb57e93a5a8ff/data/sources_index.yaml)。

### S02 · 西营海滨行政建筑群

**第 575 帧 · 灰阶**　E08、E09、V04。左侧为延安路 1 号转角，右侧为公使署旧址。南面钟盘与塔尖可见。院墙与屋面细节待核，古榕未加入，遮挡需在 T3 重验。

[![西营海滨行政建筑群灰阶](https://raw.githubusercontent.com/chan8898/gzw-1932/f26429def2332326f0b8438612ecb57e93a5a8ff/previews/T2/S02.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/f26429def2332326f0b8438612ecb57e93a5a8ff/previews/T2/S02.jpg)

`previews/T2/S02.jpg` · 79,568 字节

**S02 · 西营海滨行政建筑群证据图**　E08、E09、V04。院墙与屋面细节待核，古榕未加入，遮挡需在 T3 重验。

🟢 **A 绿** 直接或多源证据　🟡 **B 黄** 间接依据　🟠 **C 橙** 类比估算　🔴 **U 红加线框** 未知或工程占位

[![西营海滨行政建筑群历史证据着色](https://raw.githubusercontent.com/chan8898/gzw-1932/f26429def2332326f0b8438612ecb57e93a5a8ff/previews/T2/S02_evidence.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/f26429def2332326f0b8438612ecb57e93a5a8ff/previews/T2/S02_evidence.jpg)

`previews/T2/S02_evidence.jpg` · 132,654 字节

**S02 · 西营海滨行政建筑群联系表**　E08、E09、V04。从左到右为首、中、尾帧。院墙与屋面细节待核，古榕未加入，遮挡需在 T3 重验。

[![西营海滨行政建筑群首中尾](https://raw.githubusercontent.com/chan8898/gzw-1932/f26429def2332326f0b8438612ecb57e93a5a8ff/previews/T2/S02_sheet.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/f26429def2332326f0b8438612ecb57e93a5a8ff/previews/T2/S02_sheet.jpg)

`previews/T2/S02_sheet.jpg` · 83,286 字节

### S03b · 比利时路与民治路口

**第 287 帧 · 灰阶**　E12、V06。由街口看银行五券及双柱入口，保留原机位。近距离斜视裁到上层，完整立面见 B06。铺面细节与邻近福音堂体量未核。

[![比利时路与民治路口灰阶](https://raw.githubusercontent.com/chan8898/gzw-1932/f26429def2332326f0b8438612ecb57e93a5a8ff/previews/T2/S03b.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/f26429def2332326f0b8438612ecb57e93a5a8ff/previews/T2/S03b.jpg)

`previews/T2/S03b.jpg` · 76,594 字节

**S03b · 比利时路与民治路口证据图**　E12、V06。近距离斜视裁到上层，完整立面见 B06。铺面细节与邻近福音堂体量未核。

🟢 **A 绿** 直接或多源证据　🟡 **B 黄** 间接依据　🟠 **C 橙** 类比估算　🔴 **U 红加线框** 未知或工程占位

[![比利时路与民治路口历史证据着色](https://raw.githubusercontent.com/chan8898/gzw-1932/f26429def2332326f0b8438612ecb57e93a5a8ff/previews/T2/S03b_evidence.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/f26429def2332326f0b8438612ecb57e93a5a8ff/previews/T2/S03b_evidence.jpg)

`previews/T2/S03b_evidence.jpg` · 113,347 字节

**S03b · 比利时路与民治路口联系表**　E12、V06。从左到右为首、中、尾帧。近距离斜视裁到上层，完整立面见 B06。铺面细节与邻近福音堂体量未核。

[![比利时路与民治路口首中尾](https://raw.githubusercontent.com/chan8898/gzw-1932/f26429def2332326f0b8438612ecb57e93a5a8ff/previews/T2/S03b_sheet.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/f26429def2332326f0b8438612ecb57e93a5a8ff/previews/T2/S03b_sheet.jpg)

`previews/T2/S03b_sheet.jpg` · 92,397 字节

### S03c · 绿荫路双尖塔

**第 287 帧 · 灰阶**　E12、V05。原定仰拍末帧，两座尖塔均完整入画。下部在画外，全貌见 B05。塔高与轴线尚待配准核图。

[![绿荫路双尖塔灰阶](https://raw.githubusercontent.com/chan8898/gzw-1932/f26429def2332326f0b8438612ecb57e93a5a8ff/previews/T2/S03c.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/f26429def2332326f0b8438612ecb57e93a5a8ff/previews/T2/S03c.jpg)

`previews/T2/S03c.jpg` · 42,495 字节

**S03c · 绿荫路双尖塔证据图**　E12、V05。下部在画外，全貌见 B05。塔高与轴线尚待配准核图。

🟢 **A 绿** 直接或多源证据　🟡 **B 黄** 间接依据　🟠 **C 橙** 类比估算　🔴 **U 红加线框** 未知或工程占位

[![绿荫路双尖塔历史证据着色](https://raw.githubusercontent.com/chan8898/gzw-1932/f26429def2332326f0b8438612ecb57e93a5a8ff/previews/T2/S03c_evidence.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/f26429def2332326f0b8438612ecb57e93a5a8ff/previews/T2/S03c_evidence.jpg)

`previews/T2/S03c_evidence.jpg` · 64,172 字节

**S03c · 绿荫路双尖塔联系表**　E12、V05。从左到右为首、中、尾帧。下部在画外，全貌见 B05。塔高与轴线尚待配准核图。

[![绿荫路双尖塔首中尾](https://raw.githubusercontent.com/chan8898/gzw-1932/f26429def2332326f0b8438612ecb57e93a5a8ff/previews/T2/S03c_sheet.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/f26429def2332326f0b8438612ecb57e93a5a8ff/previews/T2/S03c_sheet.jpg)

`previews/T2/S03c_sheet.jpg` · 70,837 字节

### B01 · 公使署旧址

**近景 QA · 灰阶**　E08、V04、S-P02。南面主梯通往二层平台，两侧设小弧梯，券廊延至东面。七开间、屋面收合、塔帽和钟盘大小是估算，S-P02 原照缺失。

[![公使署旧址灰阶](https://raw.githubusercontent.com/chan8898/gzw-1932/f26429def2332326f0b8438612ecb57e93a5a8ff/previews/T2/B01.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/f26429def2332326f0b8438612ecb57e93a5a8ff/previews/T2/B01.jpg)

`previews/T2/B01.jpg` · 93,926 字节

**B01 · 公使署旧址证据图**　E08、V04、S-P02。七开间、屋面收合、塔帽和钟盘大小是估算，S-P02 原照缺失。

🟢 **A 绿** 直接或多源证据　🟡 **B 黄** 间接依据　🟠 **C 橙** 类比估算　🔴 **U 红加线框** 未知或工程占位

[![公使署旧址历史证据着色](https://raw.githubusercontent.com/chan8898/gzw-1932/f26429def2332326f0b8438612ecb57e93a5a8ff/previews/T2/B01_evidence.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/f26429def2332326f0b8438612ecb57e93a5a8ff/previews/T2/B01_evidence.jpg)

`previews/T2/B01_evidence.jpg` · 155,015 字节

**B01 · 公使署旧址同机位对照**　左为 T1 白模，右为 T2 精模。E08、V04、S-P02。七开间、屋面收合、塔帽和钟盘大小是估算，S-P02 原照缺失。

[![公使署旧址白模和精模对照](https://raw.githubusercontent.com/chan8898/gzw-1932/f26429def2332326f0b8438612ecb57e93a5a8ff/previews/T2/B01_compare.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/f26429def2332326f0b8438612ecb57e93a5a8ff/previews/T2/B01_compare.jpg)

`previews/T2/B01_compare.jpg` · 128,694 字节

### B02 · 延安路 1 号

**近景 QA · 灰阶**　E09、V04、S-A01。北侧宽廊向东转折，二层带瓶柱栏杆，院墙保留。原用途和建成年代有不同说法，柱跨、屋面和围墙属工程取值。

[![延安路 1 号灰阶](https://raw.githubusercontent.com/chan8898/gzw-1932/f26429def2332326f0b8438612ecb57e93a5a8ff/previews/T2/B02.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/f26429def2332326f0b8438612ecb57e93a5a8ff/previews/T2/B02.jpg)

`previews/T2/B02.jpg` · 68,623 字节

**B02 · 延安路 1 号证据图**　E09、V04、S-A01。原用途和建成年代有不同说法，柱跨、屋面和围墙属工程取值。

🟢 **A 绿** 直接或多源证据　🟡 **B 黄** 间接依据　🟠 **C 橙** 类比估算　🔴 **U 红加线框** 未知或工程占位

[![延安路 1 号历史证据着色](https://raw.githubusercontent.com/chan8898/gzw-1932/f26429def2332326f0b8438612ecb57e93a5a8ff/previews/T2/B02_evidence.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/f26429def2332326f0b8438612ecb57e93a5a8ff/previews/T2/B02_evidence.jpg)

`previews/T2/B02_evidence.jpg` · 117,279 字节

**B02 · 延安路 1 号同机位对照**　左为 T1 白模，右为 T2 精模。E09、V04、S-A01。原用途和建成年代有不同说法，柱跨、屋面和围墙属工程取值。

[![延安路 1 号白模和精模对照](https://raw.githubusercontent.com/chan8898/gzw-1932/f26429def2332326f0b8438612ecb57e93a5a8ff/previews/T2/B02_compare.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/f26429def2332326f0b8438612ecb57e93a5a8ff/previews/T2/B02_compare.jpg)

`previews/T2/B02_compare.jpg` · 104,898 字节

### B03 · 西营邮政局旧址

**近景 QA · 灰阶**　E10、S-A01。东面连续券廊，侧背为填券方窗，坡顶用筒瓦阵列。层数、台基和 12 跨的划分未由原照核定。

[![西营邮政局旧址灰阶](https://raw.githubusercontent.com/chan8898/gzw-1932/f26429def2332326f0b8438612ecb57e93a5a8ff/previews/T2/B03.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/f26429def2332326f0b8438612ecb57e93a5a8ff/previews/T2/B03.jpg)

`previews/T2/B03.jpg` · 68,175 字节

**B03 · 西营邮政局旧址证据图**　E10、S-A01。层数、台基和 12 跨的划分未由原照核定。

🟢 **A 绿** 直接或多源证据　🟡 **B 黄** 间接依据　🟠 **C 橙** 类比估算　🔴 **U 红加线框** 未知或工程占位

[![西营邮政局旧址历史证据着色](https://raw.githubusercontent.com/chan8898/gzw-1932/f26429def2332326f0b8438612ecb57e93a5a8ff/previews/T2/B03_evidence.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/f26429def2332326f0b8438612ecb57e93a5a8ff/previews/T2/B03_evidence.jpg)

`previews/T2/B03_evidence.jpg` · 99,682 字节

**B03 · 西营邮政局旧址同机位对照**　左为 T1 白模，右为 T2 精模。E10、S-A01。层数、台基和 12 跨的划分未由原照核定。

[![西营邮政局旧址白模和精模对照](https://raw.githubusercontent.com/chan8898/gzw-1932/f26429def2332326f0b8438612ecb57e93a5a8ff/previews/T2/B03_compare.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/f26429def2332326f0b8438612ecb57e93a5a8ff/previews/T2/B03_compare.jpg)

`previews/T2/B03_compare.jpg` · 98,694 字节

### B06 · 东方汇理银行

**近景 QA · 灰阶**　E12、V06、S-P13。五道花岗岩拱券、两根入口圆柱及坡顶雨遮。未加后期弹孔或文字。街角坐标、窗格及采光井位置待核。

[![东方汇理银行灰阶](https://raw.githubusercontent.com/chan8898/gzw-1932/f26429def2332326f0b8438612ecb57e93a5a8ff/previews/T2/B06.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/f26429def2332326f0b8438612ecb57e93a5a8ff/previews/T2/B06.jpg)

`previews/T2/B06.jpg` · 81,978 字节

**B06 · 东方汇理银行证据图**　E12、V06、S-P13。街角坐标、窗格及采光井位置待核。

🟢 **A 绿** 直接或多源证据　🟡 **B 黄** 间接依据　🟠 **C 橙** 类比估算　🔴 **U 红加线框** 未知或工程占位

[![东方汇理银行历史证据着色](https://raw.githubusercontent.com/chan8898/gzw-1932/f26429def2332326f0b8438612ecb57e93a5a8ff/previews/T2/B06_evidence.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/f26429def2332326f0b8438612ecb57e93a5a8ff/previews/T2/B06_evidence.jpg)

`previews/T2/B06_evidence.jpg` · 130,177 字节

**B06 · 东方汇理银行同机位对照**　左为 T1 白模，右为 T2 精模。E12、V06、S-P13。街角坐标、窗格及采光井位置待核。

[![东方汇理银行白模和精模对照](https://raw.githubusercontent.com/chan8898/gzw-1932/f26429def2332326f0b8438612ecb57e93a5a8ff/previews/T2/B06_compare.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/f26429def2332326f0b8438612ecb57e93a5a8ff/previews/T2/B06_compare.jpg)

`previews/T2/B06_compare.jpg` · 111,354 字节

### B05 · 维多尔天主教堂

**近景 QA · 灰阶**　E12、V05、S-P13。朝东双塔、尖券窗、扶壁和方柱铁栅。彩窗在灰阶版中不显色。教堂面积有两说，塔高、朝向、尖饰与窗格属暂定方案。

[![维多尔天主教堂灰阶](https://raw.githubusercontent.com/chan8898/gzw-1932/f26429def2332326f0b8438612ecb57e93a5a8ff/previews/T2/B05.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/f26429def2332326f0b8438612ecb57e93a5a8ff/previews/T2/B05.jpg)

`previews/T2/B05.jpg` · 57,748 字节

**B05 · 维多尔天主教堂证据图**　E12、V05、S-P13。教堂面积有两说，塔高、朝向、尖饰与窗格属暂定方案。

🟢 **A 绿** 直接或多源证据　🟡 **B 黄** 间接依据　🟠 **C 橙** 类比估算　🔴 **U 红加线框** 未知或工程占位

[![维多尔天主教堂历史证据着色](https://raw.githubusercontent.com/chan8898/gzw-1932/f26429def2332326f0b8438612ecb57e93a5a8ff/previews/T2/B05_evidence.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/f26429def2332326f0b8438612ecb57e93a5a8ff/previews/T2/B05_evidence.jpg)

`previews/T2/B05_evidence.jpg` · 89,553 字节

**B05 · 维多尔天主教堂同机位对照**　左为 T1 白模，右为 T2 精模。E12、V05、S-P13。教堂面积有两说，塔高、朝向、尖饰与窗格属暂定方案。

[![维多尔天主教堂白模和精模对照](https://raw.githubusercontent.com/chan8898/gzw-1932/f26429def2332326f0b8438612ecb57e93a5a8ff/previews/T2/B05_compare.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/f26429def2332326f0b8438612ecb57e93a5a8ff/previews/T2/B05_compare.jpg)

`previews/T2/B05_compare.jpg` · 91,768 字节

## 构图验收

以下为原 T2 相对 SPEC 的调整，本次补强未再调整。S02 原定机位的塔尖投影合格，南钟盘下侧的射线却先击中檐口。限定搜索在 §11.0 范围内通过。最终摄影参数写入 `data/shots_1932.yaml` 的 camera 字段，action 和 optics 仍逐字保留规格表。S03b、S03c 均未改动。

| 参数 | 原值 | 新值 | 限制 |
|---|---|---|---|
| S02 定格位置，含相对地高 | (7, −13, 1.6) | (7, −15.6, 2.85) | 总位移约 2.885 m，≤ 3 m |
| 朝向 | 295° | 301° | 变化 6°，≤ 8° |
| 焦距 | 35 mm | 32 mm | 28–40 mm |
| 竖向移轴、俯仰 | 0.08、0° | 0.08、0° | 保持不变 |

使用 Blender 实际投影与求值后的几何，排除未渲染的远景替身。NDC 原点在左下。

| 检查 | 最终实测 | 门槛 |
|---|---|---|
| S02 南立面中心 x | 0.622446 | 0.55–0.80 |
| S02 东北角 x | 0.162414 | 0.03–0.30 |
| S02 钟楼顶点 | (0.758992, 0.738624)，最小留白 24.10% | ≥ 3%，首命中塔帽 |
| S02 南面钟盘 | 中心与四向共 5/5 命中钟面刻线或指针 | 额外遮挡检查 |
| S02 大台阶外部遮挡 | 35/200，17.5% | ≤ 30% |
| S03c 双尖顶 | (0.419710, 0.598123)、(0.580290, 0.598123)，最小留白 40.19% | 各 ≥ 3%，首命中对应尖塔 |

首命中分类和未达标的直接可见性指标见报告开头。盘面仅验证朝南一面，塔身下段仍在坡屋面后。原 S02 向北步行时间不变，调整后水平速度约 1.04 m/s，尚未验收运动及植被遮挡。

## 地标独立测量

以重载后的基座世界坐标包围盒测平面，按对象地面标高复核高度。表中单位为米，檐口、台阶、扶壁等外挑另计。形制有据不等于下表数值均为史料实测。

| 编号 | 东西 × 南北 | 檐高 | 其余检查 | 史料 |
|---|---|---|---|---|
| B01 | 30 × 21 | 11.4 | 钟楼 15.75，塔身 4.2 见方，四钟面，平台宽 6，廊深 2.8 | E08 |
| B02 | 22 × 16 | 9.2 | 屋脊 11，北、东宽廊 3.2 | E09 |
| B03 | 12 × 42 | 5.5 | 屋脊 7，连续券廊、侧背窗与筒瓦阵列 | E10 |
| B06 | 18 × 14 | 13.5 | 屋脊 14，五券、双柱，窗门木构退进 ≥ 0.5 | E12 |
| B05 | 38 × 16 | 10 | 中厅脊高 16，双塔各高 28，方形塔身 5 × 5 | E12 |

院墙高 1.6，B05f 围栏高 1.5，R02 净路宽 9。福音堂保留 LOD1，比利时路填充体的一半带简化外廊。玻璃的两种试色在灰阶模式取相同亮度。未用 1932 年后的建筑改造状态补足未知处。

## 版本、复验与交付边界

- [PR #2](https://github.com/chan8898/gzw-1932/pull/2) 合并前核实 5 次提交、32 个改动文件，远端头为 `744b3d99b16eec83dbf851d067bbdb0bd399a21b`。以指定 SHA 合并至 main 后，合并提交 `0b53c8d4913cc770cc1c7be2d3f3b51e2e887f64` 的树与获批版本一致。
- 实渲源码 [`1c85a6796b007151aca4a7910363be4641b1ffde`](https://github.com/chan8898/gzw-1932/commit/1c85a6796b007151aca4a7910363be4641b1ffde)。试件与回归源码 [`49154819caa89993afceca142aee468eb6acc21b`](https://github.com/chan8898/gzw-1932/commit/49154819caa89993afceca142aee468eb6acc21b)。图集和测试输出提交 [`f26429def2332326f0b8438612ecb57e93a5a8ff`](https://github.com/chan8898/gzw-1932/commit/f26429def2332326f0b8438612ecb57e93a5a8ff)。补充的反例测试未改变渲染代码。
- 实现文件位于 `gzw_bl/buildings/`、`gzw_bl/instancing.py`、`gzw_bl/lod1_block.py`、`gzw_bl/materials.py` 和 `gzw_bl/scene.py`。新增机位搜索、批量静帧和图集校验脚本，扩展 Blender 回归。历史研究、SPEC、所有建筑与道路数据未改。
- Codex Cloud 环境自检通过。Blender CLI / bpy 4.3.2，Cycles CPU 4 线程，960 × 540，16 spp，种子 1932，24 fps 时间基准。多层 EXR 使用外部 OIDN 2.5.1 CPU、法线和反照率降噪，合成 Mist，AgX Medium High Contrast / sRGB。仅限开发和预览。
- 场景和对比共 33 个 preview 原帧，用时 437.050 秒，另有 6 个隔离试件原帧用时 93.373 秒，按单帧渲染、处理与写图计，不含启动。单帧 PNG、相机位置与转角、焦距、曝光、耗时及 JPEG 映射和 SHA-256 见逐帧记录。共 30 张 JPEG，最大 219,605 字节，每张小于 400,000 字节。
- 五组近景对比左栏从获批 T1 源码重建，以同一机位补拍。核对相机、镜头、曝光和两版 manifest。T1 西营摘要 `c86edcfd770645d5d4069400efe36164bb84539640c0998b9be5cae0af0ab837` 与旧档一致。[原始 T1 图集](https://github.com/chan8898/gzw-1932/tree/744b3d99b16eec83dbf851d067bbdb0bd399a21b/previews/T1) 的 11 张 JPEG 哈希全部未变。
- T2 西营包含 546 个对象和 325,142 个三角面，含远近替身和阵列。场景 manifest 哈希为 `31a467d0f06393d3d3a8f1a04bf9b778c20cc774abe4d944529dcf898948d54e`。三区独立进程重建的 JSON 均逐字节相等，保存重载后也复算通过。本次补强相对审核基线没有改动另两区，西营修复前摘要为 `58dc4db293cc0334dc382dfcd920107fa2cb2801ae4a18549abd46918ac51e2c`。
- 数据层 H01–H20 通过，110 条来源、61 条对象或布置组、13 个镜头、17 条字幕、4,524 帧。pytest 共 333 项通过，0 失败、0 跳过。Ruff 检查通过。
- Blender 有 23 组 PASS 记录，另列两组 NDC 数据。反例包括五座建筑各移除依据和制造 2% 基座偏差，以及 23 项构图反例和 4 组非法试件。原有路宽、地形、潮位、P04/P05、相机高度、材质绑定与保存重载断言继续执行。
- 不把数据校验推及未建的树、人物、车船、全片动画及正式渲染。T1 的 S05 尾帧、S07 钟亭构图问题仍保留。缺少 S-P01 至 S-P04 和 S-M05，无法进行原照像素与配准对照。未启动 T3。

## 复验命令

在具备完整 Git 历史及项目依赖的云端检出运行。源码提交号不同会生成新记录。

```bash
source scripts/runtime.sh
bash scripts/doctor.sh
python -m gzw.validate --year 1932
pytest -q --junitxml=out/t2-regression.xml
bash scripts/t2_previews.sh
blender -b build/review/xiying_1932.blend -t 4 --python-exit-code 1 --python-expr 'import bpy,sys;sys.path.insert(0,"tests_blender");import test_joints;test_joints.check(bpy.context.scene,baseline=True)'
blender -b --factory-startup -t 4 --python-exit-code 1 -P tests_blender/run_all.py -- --year 1932
blender -b build/xiying_1932.blend -t 4 --python-exit-code 1 -P scripts/search_s02.py
blender -b build/xiying_1932.blend -t 4 --python-exit-code 1 -P scripts/t2_view_audit.py
blender -b --factory-startup -t 4 --python-exit-code 1 -P scripts/t2_specimens.py
python scripts/t2_test_plates.py
for region in xiying xichi_road chikan; do
    mkdir -p build/repeat
    blender -b --factory-startup -t 4 --python-exit-code 1 -P scripts/build_scene.py -- --region "$region" --year 1932 --out "build/repeat/${region}_1932.blend"
    cmp "build/${region}_manifest.json" "build/repeat/${region}_manifest.json"
done
```
