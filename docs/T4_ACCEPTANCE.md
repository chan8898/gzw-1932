# T4 最终专项复验 · 六条窄巷怎样连接十处古码头

**方案 D 是待批准的推测性历史复原布局。** 84 栋铺屋均在原 200 m 街段，全部达到规定尺寸。六巷加四条支接的实体通达检查通过，S05 全程零穿墙。原十道直巷投影仍有 4 项 HOLD。没有可靠历史控制点，正式布局仍为 C，T4 暂不合并。

[逐栋尺寸和坐标](https://github.com/chan8898/gzw-1932/blob/6db837075b51121aef30b5025ffba68c78d4516e/docs/T4D_LOTS.csv) · [1,184 组筛选记录](https://github.com/chan8898/gzw-1932/blob/6db837075b51121aef30b5025ffba68c78d4516e/docs/T4D_SCREEN.csv) · [候选参数](https://github.com/chan8898/gzw-1932/blob/6db837075b51121aef30b5025ffba68c78d4516e/docs/T4D_SOLUTION.json) · [新旧机位与字幕时码](https://github.com/chan8898/gzw-1932/blob/6db837075b51121aef30b5025ffba68c78d4516e/docs/T4D_TIMING.json)

[完整回归和失败栈](https://github.com/chan8898/gzw-1932/blob/6db837075b51121aef30b5025ffba68c78d4516e/docs/T4D_TESTS.txt) · [逐帧渲染与哈希](https://github.com/chan8898/gzw-1932/blob/6db837075b51121aef30b5025ffba68c78d4516e/docs/T4D_RENDER.json) · [史料与配准限制](https://github.com/chan8898/gzw-1932/blob/6db837075b51121aef30b5025ffba68c78d4516e/docs/T4A_EVIDENCE.md) · [假设与修订](https://github.com/chan8898/gzw-1932/blob/6db837075b51121aef30b5025ffba68c78d4516e/NOTES.md)

## 1　布局裁决

**同一正交机位，自上而下 C、A、D。** C 和 A 直接复用上一轮已核验的原始渲染帧，D 来自本轮重载场景。拼接前比对相机、旋转、正交宽度、移轴、模式和帧号。画外标题仅供验收。

[![大通街三案同机位对照](https://raw.githubusercontent.com/chan8898/gzw-1932/6db837075b51121aef30b5025ffba68c78d4516e/previews/T4D/D_Compare.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/6db837075b51121aef30b5025ffba68c78d4516e/previews/T4D/D_Compare.jpg)

|检查|C 正式冻结|A 已搁置|D 隔离候选|
|---|---|---|---|
|街心西移|0|11 m|13.25 m|
|原段容纳|84 处，其中 40 处不足深|78 栋，另 6 栋越段|84 栋，无越段|
|墙身进深|东排仅 1.42057–2.39926 m|12 m|12 m|
|面宽|4.48 m|4.48 m|4.225–4.767 m|
|十道直达投影冲突|14|0，含两处转出原街段|4，均有实建支接|
|S05 入墙帧|上一轮副本 0|上一轮副本 396|本轮替代路径 0|

**D 赤坎全景**　R05、V08–V10。西侧为两排大通街铺屋，东接坎边石阶、海边街与三民街区。未增设端场。

[![赤坎 D 城区俯瞰](https://raw.githubusercontent.com/chan8898/gzw-1932/6db837075b51121aef30b5025ffba68c78d4516e/previews/T4D/D_District.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/6db837075b51121aef30b5025ffba68c78d4516e/previews/T4D/D_District.jpg)

**D 巷道连通图**　北向上。底图为实际正射渲染，叠加 XY 通达关系。青色直巷、黄色支巷和白色海边街线均为工程标记。图边数值是本地 Y 坐标，匿名阶口没有新编历史编号。

[![六道直巷、四处支接和十座石阶](https://raw.githubusercontent.com/chan8898/gzw-1932/6db837075b51121aef30b5025ffba68c78d4516e/previews/T4D/D_Network.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/6db837075b51121aef30b5025ffba68c78d4516e/previews/T4D/D_Network.jpg)

|阶顶 Y，米|连接方式|
|---|---|
|−89、−46（P05）、−24.5、0（P04）、29、65|六条巷道直接连 R05|
|−107、−71|分别向北、向南接 −89|
|−59|向北接 P05，避开井口|
|47|向南接 29|

原研究 R05、P08 支持六条窄巷，B09、E14 与 §6.3 保留十处码头。共用关系、具体巷位、沿坎支巷及其 1.60 m 宽度均为 U。十处均下接 R06。古老渡街、福建街属于邻路研究线索，未凭推断延伸历史街界。宏观地图不能确定 13.25 m 偏移。沿用上轮零有效配准点的结论。

**旧检查为什么仍报错。** 原测试把十个阶口的 Y 区间一直投影到铺屋前沿。D 中 SH.1.02、09、12、37 分别与 pier_U0、U2、U3、U6 的投影重合。实建支巷均从屋后沿坎转入相邻直巷，未穿过铺屋。保留旧检查退出码 1，未直接改写验收规则。

**最小冲突及边界。** 固定十道全宽投影和 200 m 边界、东排 40 栋、单栋面宽至少 4 m、栋间正净距，这四项不能同时成立。即使两端不扣边距，对每段净长 L、间距 g 取 ⌊(L+g)/(4+g)⌋。按 0.20 m，十一段各能放 2、3、3、2、2、4、5、6、3、3、3 栋，合计 36 栋。正间距趋近零时上界仍为 36。强行零缝才可达 41，未采用。缩窄、减户或越段均不建议。D 改用六个直达投影和四处支接。

**筛选过程。** 固定 P04、P05，另从 8 处选 4 处。70 种选择 × 4 档净距 × 19 档横移共 5,320 组。逐段动态规划排户，优先接近原面宽，并综合支巷长度、偏移量和间距评分。红墙中心在三个局部区间内避让阶口。37 种拓扑共 1,184 组满足二维限制。入选西移量 13.25–15 m，步长 0.25 m。该范围只适用于上述搜索参数。只建排名第一的布局，校正红墙与人群后重建同一候选。

## 2　足尺和净空

**俯视与剖面**　Y = 8.24 m 横穿西 28、东 29。标尺按实际墙身前沿和进深绘在图外。北向剖切保留后侧墙面，黑色为背光轮廓。图版裁切没有参与几何验收。

[![D 两排铺屋正射尺寸图](https://raw.githubusercontent.com/chan8898/gzw-1932/6db837075b51121aef30b5025ffba68c78d4516e/previews/T4D/D_Plan.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/6db837075b51121aef30b5025ffba68c78d4516e/previews/T4D/D_Plan.jpg)

[![D 同断面向北剖视](https://raw.githubusercontent.com/chan8898/gzw-1932/6db837075b51121aef30b5025ffba68c78d4516e/previews/T4D/D_Cut.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/6db837075b51121aef30b5025ffba68c78d4516e/previews/T4D/D_Cut.jpg)

- 重载逐栋测量西 44、东 40 栋。全部可见，底标高 5 m、檐高 6.0–6.8 m，最小栋间距约 0.20 m。含实际瓦垄阵列的外包范围未越段、跨坎或堵巷。前檐至道路或明渠最小 0.15 m，后檐至坎最小 2.47161 m。
- R05 全长 200 m。401 断面宽 3.39344–4.59961 m，另有 0.36 m 明渠。三段红砖墙共 8.895 m，占东排 177.90 m 总面宽的 5%。井、盖板、墙与通道分别检查。
- P04、P05 干燥，20.5 × 2.35 m，36 级、落差 5 m。P04 尺寸仍为 C 级类推。其他八处保留原 LOD1，不能据简模推断实际踏步数或适步性。
- 14 块连接地面各 891 条承托射线。上层 42,588 个点、石阶 13,310 个点测至地面上方 2.10 m，未发现净空阻挡。两座主要石阶另各测 243 处踏面。三株榕树低位根枝在建筑间引导生长，平面锚点不动。9 个树体网格对 1,185 个相关网格未检出相交。结果限于所列实体与采样范围。

## 3　S05 至 S07

各段 GIF 取连续 3 秒，每 3 个工程帧采 1 帧，24 帧、8 fps。证据图按形制着色。🟢 A 直接或多源　🟡 B 间接　🟠 C 类比　🔴 U 未知或工程试件。位置与尺寸另行判定。

**S05 大通街 · 第 192 帧与同帧证据图**　E17、V09。青石条、明渠与砖木铺屋。重排后试件统一以 U 显示。

[![S05 大通街街面](https://raw.githubusercontent.com/chan8898/gzw-1932/6db837075b51121aef30b5025ffba68c78d4516e/previews/T4D/D_Street.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/6db837075b51121aef30b5025ffba68c78d4516e/previews/T4D/D_Street.jpg)

[![S05 形制等级](https://raw.githubusercontent.com/chan8898/gzw-1932/6db837075b51121aef30b5025ffba68c78d4516e/previews/T4D/D_StreetGrade.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/6db837075b51121aef30b5025ffba68c78d4516e/previews/T4D/D_StreetGrade.jpg)

**S05 转向 · 480–549 帧**　连续转向节选。为满足原 6 m 跟镜距离，8 人整体南移 1 m，速度不变。实测最近 6.56 m。

[![S05 步行转向](https://raw.githubusercontent.com/chan8898/gzw-1932/6db837075b51121aef30b5025ffba68c78d4516e/previews/T4D/D_S05.gif)](https://raw.githubusercontent.com/chan8898/gzw-1932/6db837075b51121aef30b5025ffba68c78d4516e/previews/T4D/D_S05.gif)

**S05 末帧 · 第 575 帧**　P04 上口中心 x = 0.500，25/25 射线通畅。末帧和 S06 首帧眼点、朝向相同。

[![S05 末帧对准 P04](https://raw.githubusercontent.com/chan8898/gzw-1932/6db837075b51121aef30b5025ffba68c78d4516e/previews/T4D/D_Entry.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/6db837075b51121aef30b5025ffba68c78d4516e/previews/T4D/D_Entry.jpg)

**S06 四号古码头 · 第 624 帧与同帧证据图**　E14、V08。对应原第 336 帧。下口中心 x = 0.500。

[![S06 下行四号古码头](https://raw.githubusercontent.com/chan8898/gzw-1932/6db837075b51121aef30b5025ffba68c78d4516e/previews/T4D/D_Down.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/6db837075b51121aef30b5025ffba68c78d4516e/previews/T4D/D_Down.jpg)

[![S06 形制等级](https://raw.githubusercontent.com/chan8898/gzw-1932/6db837075b51121aef30b5025ffba68c78d4516e/previews/T4D/D_DownGrade.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/6db837075b51121aef30b5025ffba68c78d4516e/previews/T4D/D_DownGrade.jpg)

**S06 下阶 · 672–741 帧**

[![S06 下阶段动态](https://raw.githubusercontent.com/chan8898/gzw-1932/6db837075b51121aef30b5025ffba68c78d4516e/previews/T4D/D_S06.gif)](https://raw.githubusercontent.com/chan8898/gzw-1932/6db837075b51121aef30b5025ffba68c78d4516e/previews/T4D/D_S06.gif)

**S07 海边街回望 · 第 623 帧与同帧证据图**　E13、V10。B08 立面中心 x = 0.66735，钟亭留白 14.63%，P04 下口 x = 0.22566。定格 312 帧最少 139/200 即 69.5%，末帧 198/200。满足 §11.0。附加指标中四面钟盘各 0/5，拱廊及檐部遮挡，画面只见钟亭顶部。

[![S07 定格商会与巷口](https://raw.githubusercontent.com/chan8898/gzw-1932/6db837075b51121aef30b5025ffba68c78d4516e/previews/T4D/D_Hold.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/6db837075b51121aef30b5025ffba68c78d4516e/previews/T4D/D_Hold.jpg)

[![S07 形制等级](https://raw.githubusercontent.com/chan8898/gzw-1932/6db837075b51121aef30b5025ffba68c78d4516e/previews/T4D/D_Grade.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/6db837075b51121aef30b5025ffba68c78d4516e/previews/T4D/D_Grade.jpg)

**S07 转身 · 240–309 帧**

[![S07 转身动态](https://raw.githubusercontent.com/chan8898/gzw-1932/6db837075b51121aef30b5025ffba68c78d4516e/previews/T4D/D_S07.gif)](https://raw.githubusercontent.com/chan8898/gzw-1932/6db837075b51121aef30b5025ffba68c78d4516e/previews/T4D/D_S07.gif)

## 4　镜头与时码裁决

|镜头|正式 C|隔离 D|
|---|---|---|
|S05|X = −29，Y 从 30 到 3，22–24 s 左转|X = −42.25，Y 从 30 到 0，22–23.25 s 转至 90°，锁定 0.75 s。总长 24 s|
|S06|从 (−26, 0) 起，28 s|从 (−42.25, 0) 起，先停 0.75 s，11.25 s 东行 16.25 m，随后接原路径，共 40 s|
|S07|末位 (10.2, −2.65)，300°，28 mm，移轴 0.20|机位不动，全局顺延 12 s|

- 超出原 ±3 m 的试验仅限 S05 和 S06。保持 28 mm 和眼高 1.6 m。按项目入镜重叠计，S05 接 S06 为直切，两端各停 0.75 s。两镜光圈和焦距设置沿用原值，对焦距离不同，未合成转场。S06 与 S07 端点键相同，但 18 帧溶接的同步眼点相距 0.5625–1.1360 m，仍需目视评审重影。
- 17 条字幕原文不改。S06 两条本地时码由 2–12、14–26 s 变为 14–24、26–38 s。S07 本地时码不变，S07、S99 全局延后 288 帧。毛时长 196 → 208 s，净时长 188.5 → 200.5 s（4,524 → 4,812 帧）。仅为提案。
- 逐帧验证 S05/S06/S07 共 576/960/624 帧，眼点入墙均为 0。按四角包围球和相邻帧最大位移保守扣除后，静态近裁剪余量至少 1.397/0.888/0.665 m。S06 阶面逐级取高，最大帧间位移 0.144 m。此处检查空间连续净空，未实现 T5 的平滑步态。
- 8 名及 12 名行人分别复测。53 次人车包围盒接近后继续网格求交，未检出非法交叠。车夫与车把预期接触单列。黄包车轮速复核 1,248 个区间。动态物体按整帧检查。

## 5　回归与复现

|项目|结果|
|---|---|
|环境、静态检查、历史数据|doctor、Ruff、H01–H20 通过。110 条来源，61 个对象或组|
|Python|原 420 项，新增 15 项，合计 435 项通过，零跳过|
|Blender 反例|12/12 拒绝。含缩深、面宽双侧越界、越段、越坎、隐藏墙与屋顶、两种伪造等级、5 mm 栋缝、井堵通道、删除码头|
|原始发布检查|C 全量末项退出 1，东侧 40 处。A 原试验退出 1。D 原十道投影退出 1，保留 4 项|
|D 实体网络|独立几何、通达性、行人与车辆、动态机位及原 S07 构图检查通过|
|确定性|三区、A 与 D 重建及保存重载一致。282 个原文件字节不变，另两份文档保留原文|

D 共 2,520 个对象、1,475,840 个三角面。场景 manifest 为 `14c4dbf56b7d22ed07ef4670fc19c902b797da2c2d3e5ca174154661bdff423e`。主构建和渲染提交 `e2c6dcc22e2c43269bc15a47b688ef57d28a88be`，补充证据及剖切帧分别来自 `0c401a3`、`9ed5135`，逐帧记录包含完整 SHA。各批均核对此 manifest。

本轮图版使用 Blender 4.3.2、Cycles CPU、种子 1932。D 的 12 张 preview 为 960 × 540、16 spp、OIDN，逐帧累计 392.355 s。72 张 smoke 为 320 × 180、4 spp，累计 210.817 s。GIF 等比缩至 256 × 144。另复用 C、A 各 1 帧。上述时间只计交付源帧，不含诊断试片。记录的渲染单进程峰值 RSS 1,275,788 KiB。15 张新增图版最大 397,732 字节。没有生产性能结论。

复现时使用审核头 C、A 的已验证原始对照帧。D 构建与测试只读取正式输入，生成物隔离在 build/T4D 与 out/T4D。下列命令复现 D 专项，原有发布命令及非零退出记录见完整日志。

```bash
source scripts/runtime.sh
python scripts/t4d_screen.py
blender -b --factory-startup --python-exit-code 1 -P scripts/t4d_build.py
for check in test_d_layout test_d_access test_d_motion chikan_paths
do
  blender -b build/T4D/isolated.blend --python-exit-code 1 -P "tests_blender/$check.py"
done
for batch in main evidence section
do
  blender -b build/T4D/isolated.blend --python-exit-code 1 -P scripts/t4d_frames.py -- "$batch" > "out/T4D/$batch.log"
done
cp out/T4D/main.log out/T4D/render.log
cp out/T4D/section.log out/T4D/cut.log
python scripts/t4d_gallery.py
```

**建议所有者分开裁决两件事。** 一是是否允许保留十道直巷旧检查作对照，并对推测性布局采用六巷实际通达的独立验收。二是是否批准 D 的坐标表、树形、人群调整及增加 12 秒的镜头方案。控制点不足之前维持 U。未经批准继续保留 C，不合并 PR #5，不进入 T5 或生产。

---

## 既有验收证据 · 审核头 2d23a173733a

以下为上一轮原文和 41 张图版。有关暂停 A、发布失败与镜头调整的叙述对应各自审核时点。

# T4 专项复验 · 大通街能否同时容纳铺屋和巷道

**建议继续冻结方案 C，不采纳本轮方案 A。两套场景均未通过验收。** C 保留原坐标，东侧 40 处仍不足 12 m。A 西移街心 11 m 并重排铺屋，84 栋墙身都能做足尺寸，但原街段只能容纳其中 78 栋，S05 还有 396 帧穿墙。没有新的测绘支持改动历史坐标。

[84 栋原位与候选位对照](https://github.com/chan8898/gzw-1932/blob/23b86cac22e5cc2aebefb6504c00c88b1546ad1b/docs/T4A_LOTS.csv) · [九档敏感性](https://github.com/chan8898/gzw-1932/blob/23b86cac22e5cc2aebefb6504c00c88b1546ad1b/docs/T4A_SWEEP.csv) · [史料核查与控制点](https://github.com/chan8898/gzw-1932/blob/23b86cac22e5cc2aebefb6504c00c88b1546ad1b/docs/T4A_EVIDENCE.md)

[完整测试及失败栈](https://github.com/chan8898/gzw-1932/blob/23b86cac22e5cc2aebefb6504c00c88b1546ad1b/docs/T4A_TESTS.txt) · [逐帧耗时、参数、哈希](https://github.com/chan8898/gzw-1932/blob/23b86cac22e5cc2aebefb6504c00c88b1546ad1b/docs/T4A_RENDER.json) · [工程估算与限制](https://github.com/chan8898/gzw-1932/blob/23b86cac22e5cc2aebefb6504c00c88b1546ad1b/NOTES.md)

## 1　需要所有者裁决的事项

**先确认巷道和建设边界，再决定是否重排。** 研究中有六条窄巷的记载，无法推出十处码头各有一条等宽直巷。此次按十道全宽投影保留通道，仅作工程试验。不建议直接延长街道、减少铺户、挤窄巷口或改写 12 m 标准。

|独立检查|正式 C|隔离 A，西移 11 m|
|---|---|---|
|逐栋实测|西 44 栋深 12 m，东 40 处仅 1.42057–2.39926 m|西 44、东 40，均为 4.48 × 12 m，原编号全部重载可见|
|原 200 m 范围|84 处，其中 40 处未合格|仅 44 西 + 34 东，另 6 栋越段，**未通过**|
|上端通道投影|14 处与铺屋冲突|0 处，原冲突中的 2 栋已移出街段|
|R05 明渠另计|401 个断面宽 3.39344–4.59961 m|同宽，明渠 0.36 m，路长不变|
|檐、坎和通道|强放 12 m 墙身全部越坎|后檐距坎最小 0.31161 m，前檐距路、渠外缘或端场最小 0.06 m|
|红砖瞭望墙|5.20 m，约 2.9%|三段共 8.96 m，占 40 栋合计面宽 5%，含越段户|
|P04、P05|均干燥，36 级，长 20.5 m、宽 2.35 m、落差 5 m|未移动，尺寸复测相同，P04 仍按 P05 类推|
|净空附加检查|P04 有 16 个树叶接触点|P04 同样受阻，P05 两案均无接触|
|S05 调整副本|末帧对中，沿途 0 帧入铺墙|末帧对中，沿途 396/576 帧入铺墙|
|S07 定格|原构图通过，四面钟盘均被挡|同左，钟盘专项未通过|

**越段核对。** SH.1.00、01、02 南移约 13.50 m，SH.1.41、42、43 北移约 15.52 m。两端各增 13.55 m 试验用地，逐栋表标为 OUTSIDE。没有把它们计入 R05。屋间最小仅 5 mm，井旁约 7.5 mm。即使网格未相交，也不能推定这两个间隙在历史上真实存在。

**证据边界。** 本轮重查研究原件和资料索引。1931 工务局全图 S-M05 只能约束宏观路网。约 1940 年的赤坎详图 S-M06、会馆明信片 S-P04、地方志及文保资料缺少本次可复核的测绘控制。云端缺五份参考图，七个外部入口请求经代理返回 403，未读到原图或正文。有效配准点为 0，无变换矩阵、残差或米级定位。优先取得 P05 阶顶阶脚、井口、P04 对街关系与会馆原墙角的分期测量，再检查街段端点及巷道。所有候选位置均为 U。

## 2　原位与候选布局

以下每张图可点开。双图均为上 C、下 A，树高试件另注。同一对画面核对相机位置、旋转、焦距、移轴、帧号和正交宽度。A 是方案名称，与证据等级无关。

**赤坎城区 · 同机位俯瞰**　E13–E17。对照上下阶地和西侧街段。坎线和石阶不动。

[![赤坎城区俯瞰对照](https://raw.githubusercontent.com/chan8898/gzw-1932/23b86cac22e5cc2aebefb6504c00c88b1546ad1b/previews/T4A/Trial_City.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/23b86cac22e5cc2aebefb6504c00c88b1546ad1b/previews/T4A/Trial_City.jpg)

**大通街与坎边 · 同机位斜视**　R05、E17。下图保留实足进深、两端外移和十道试验通道，均未获历史定位。

[![原布局与试验布局同机位比较](https://raw.githubusercontent.com/chan8898/gzw-1932/23b86cac22e5cc2aebefb6504c00c88b1546ad1b/previews/T4A/Trial_Pair.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/23b86cac22e5cc2aebefb6504c00c88b1546ad1b/previews/T4A/Trial_Pair.jpg)

**大通街全段及两个端场 · A**　原街段 Y 从 −120 到 80 m。端场没有纳入道路宽度统计。

[![大通街和越段试验用地](https://raw.githubusercontent.com/chan8898/gzw-1932/23b86cac22e5cc2aebefb6504c00c88b1546ad1b/previews/T4A/Trial_Panorama.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/23b86cac22e5cc2aebefb6504c00c88b1546ad1b/previews/T4A/Trial_Panorama.jpg)

**大通街中段 · A**　明渠、青石路、两排铺屋与通道的关系。街道位移量与各栋前沿的位移量有差别。

[![足尺铺屋与明渠](https://raw.githubusercontent.com/chan8898/gzw-1932/23b86cac22e5cc2aebefb6504c00c88b1546ad1b/previews/T4A/Trial_Street.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/23b86cac22e5cc2aebefb6504c00c88b1546ad1b/previews/T4A/Trial_Street.jpg)

**进深正射俯视 · A**　SH.−1.28 与 SH.1.28，西在左。按 30 px/m 标注墙身，不含挑檐。图外尺寸线取自重载网格。俯视图为统一方向旋转 180°。

[![28 号样段东西侧墙身进深](https://raw.githubusercontent.com/chan8898/gzw-1932/23b86cac22e5cc2aebefb6504c00c88b1546ad1b/previews/T4A/Trial_Plan.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/23b86cac22e5cc2aebefb6504c00c88b1546ad1b/previews/T4A/Trial_Plan.jpg)

**同断面向北切片 · A**　Y = 8.24 m。相机裁切深度 3 m，黑色为剖切轮廓。完整场景用于测试。下方原审核存档保留 C 的同段图。

[![28 号双侧 12 米剖面](https://raw.githubusercontent.com/chan8898/gzw-1932/23b86cac22e5cc2aebefb6504c00c88b1546ad1b/previews/T4A/Trial_Section.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/23b86cac22e5cc2aebefb6504c00c88b1546ad1b/previews/T4A/Trial_Section.jpg)

**西移量如何影响结果。** 九档均采用相同重排规则，0 m 档也不能替代原始 C。10.50 m 档的 40 栋墙身都不越坎，仍有 9 处后檐越坎。10.75 m 档最小檐距 0.06161 m，仅 37 栋满足额外 0.10 m 工程余量。11 m 档均满足。11、11.25、11.5 m 在 Blender 实建并保存重载，完整逐栋复验针对 11 m。平移本身不能消除原 14 处纵向重叠。

## 3　古码头、红墙和通达性

**P04 · A**　E14、V08。十道连接地面各测 504 条竖向射线，全部有承托。对每座主要石阶沿中线和两侧各 0.35 m 取 81 个断面，检查实际踏面上方 0.02–1.95 m。两案固定建筑接触均为 0/243，P04 树叶接触 16/243。不能凭入口居中认定全程可走。

[![四号古码头与连通巷道](https://raw.githubusercontent.com/chan8898/gzw-1932/23b86cac22e5cc2aebefb6504c00c88b1546ad1b/previews/T4A/Trial_Pier4.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/23b86cac22e5cc2aebefb6504c00c88b1546ad1b/previews/T4A/Trial_Pier4.jpg)

**P05 · A**　B09、E14。井口及阶顶、阶脚保留。固定建筑及树冠分别为 0/243 接触。检查覆盖三条行走线，未证明全宽任意姿态净空。

[![五号古码头与井口](https://raw.githubusercontent.com/chan8898/gzw-1932/23b86cac22e5cc2aebefb6504c00c88b1546ad1b/previews/T4A/Trial_Pier5.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/23b86cac22e5cc2aebefb6504c00c88b1546ad1b/previews/T4A/Trial_Pier5.jpg)

**推定巷道和坎边红砖墙 · A**　Y 约 29 m，匿名巷口为 U。三段墙长 2.88、3.04、3.04 m，高 2.10 m。检查墙与井、铺屋、巷道、坎线无重叠。正式 C 的约 5% 要求继续待核。

[![坎边红砖墙与推定巷口](https://raw.githubusercontent.com/chan8898/gzw-1932/23b86cac22e5cc2aebefb6504c00c88b1546ad1b/previews/T4A/Trial_Lane.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/23b86cac22e5cc2aebefb6504c00c88b1546ad1b/previews/T4A/Trial_Lane.jpg)

## 4　镜头衔接与动作

**S05 第 575 帧 · 同机位试调副本**　原 C 的 P04 上口中心 x = 0.98253，网格 15/25。原参数放到 A 为 0/25。仅将 22 s 和 24 s 键从 (−29, 3) 调至 (−29.6, 0.1)，位移约 2.96 m，眼高 1.6 m，末向 90°、28 mm 不变。两案中心 x = 0.48980，中心射线通过，网格 24/25，余下一条命中 T_ck.0 树叶。正式 YAML 未改。

[![S05 对准入口的 C 与 A 末帧](https://raw.githubusercontent.com/chan8898/gzw-1932/23b86cac22e5cc2aebefb6504c00c88b1546ad1b/previews/T4A/Trial_Align.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/23b86cac22e5cc2aebefb6504c00c88b1546ad1b/previews/T4A/Trial_Align.jpg)

**S05 第 575 帧 · 上 CH、下 AH**　独立试件把同一整株树纵向放大 1.39 倍，高约 11.30 → 15.707 m，保留平面位置。两案均为 25/25，P04、P05 各 243 点净空无接触。只重验树高、局部通达和关键构图。该变化不解决 A 的沿途穿墙，树高仍为 U。

[![独立树高试件末帧](https://raw.githubusercontent.com/chan8898/gzw-1932/23b86cac22e5cc2aebefb6504c00c88b1546ad1b/previews/T4A/Trial_Tree.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/23b86cac22e5cc2aebefb6504c00c88b1546ad1b/previews/T4A/Trial_Tree.jpg)

**S05 形制分级 · A**　🟢 A 直接或多源证据　🟡 B 间接依据　🟠 C 类比估算　🔴 U 红色线框表示未知或工程占位。形制等级不自动适用于坐标、颜色和尺寸。

[![S05 候选入口证据图](https://raw.githubusercontent.com/chan8898/gzw-1932/23b86cac22e5cc2aebefb6504c00c88b1546ad1b/previews/T4A/Trial_Entry.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/23b86cac22e5cc2aebefb6504c00c88b1546ad1b/previews/T4A/Trial_Entry.jpg)

**S05 全程未通过。** 对试调路径逐帧检查，A 的眼点进入 SH.1.25、28、29、30、31 的实心砌体，共 396 帧。Y 从 0 到 30 m，候选路面最东仅到 X = −37.645 m。原机位在 ±3 m 内最西到 −32 m，仍相隔至少 5.645 m。试调末帧与 S06 首帧相距 3.601 m，不能将末帧对中算作连续漫游通过。

**仅供审批的纸面备选。** 若先批准重排，可再试 S05 沿 X = −40 m 从 Y = 30 走到 0，眼高 1.6 m，28 mm，末向 90°。S06 从 (−40, 0) 向东补 14 m，按步速估计增加约 10–12 s，需联审转场、时长与字幕。未执行或渲染这组超范围机位。

**S06 第 336 帧 · A**　28 mm，巷口 x = 0.5、y = 0.11568。首中尾复核见测试记录。S06 终点键与 S07 起点键重合。

[![S06 下行石阶中帧](https://raw.githubusercontent.com/chan8898/gzw-1932/23b86cac22e5cc2aebefb6504c00c88b1546ad1b/previews/T4A/Trial_Down.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/23b86cac22e5cc2aebefb6504c00c88b1546ad1b/previews/T4A/Trial_Down.jpg)

**S07 第 623 帧 · A**　沿用审核头 (10.2, −2.65, 1.6)、300°、28 mm、移轴 0.20。两案会馆立面 x = 0.66735，钟亭最小留白 14.63%，P04 下口 x = 0.22566。末帧无遮挡 198/200，312 帧定格最低 139/200 即 69.5%，出现在第 477 帧。满足原 §11.0。

[![S07 商会和 P04 构图](https://raw.githubusercontent.com/chan8898/gzw-1932/23b86cac22e5cc2aebefb6504c00c88b1546ad1b/previews/T4A/Trial_Hold.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/23b86cac22e5cc2aebefb6504c00c88b1546ad1b/previews/T4A/Trial_Hold.jpg)

**钟盘专项未通过。** 四面分别取中心及上下左右五点，当前机位各 0/5，首个遮挡包括拱廊、墙体及线脚。另对两案分别以原定 (9, −1) 为圆心，在 3 m 半径内按 0.25 m 网格取 441 个 1.6 m 眼高点，只测会馆自身网格，仍全部 0/5。面法线方向的近距离校准均为 5/5。改变焦距或朝向不能消除这些点的实体遮挡。网格抽样不代表连续域穷举。建议保留原定格与独立钟亭核查图，不以特写代替地面可见性。

**S07 形制证据图 · A**　🟢 A 直接或多源　🟡 B 间接　🟠 C 类比　🔴 U 未知。会馆与巷道的相对落位仍待核准。

[![S07 证据等级](https://raw.githubusercontent.com/chan8898/gzw-1932/23b86cac22e5cc2aebefb6504c00c88b1546ad1b/previews/T4A/Trial_Grade.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/23b86cac22e5cc2aebefb6504c00c88b1546ad1b/previews/T4A/Trial_Grade.jpg)

**S07 连续 3 秒 · A**　432–501 帧，每 3 帧取 1 张，共 24 张不同画面，8 fps。检查定格时段行人与交通，未以此代替 S05 沿途验收。

[![S07 三秒人车动态](https://raw.githubusercontent.com/chan8898/gzw-1932/23b86cac22e5cc2aebefb6504c00c88b1546ad1b/previews/T4A/Trial_Motion.gif)](https://raw.githubusercontent.com/chan8898/gzw-1932/23b86cac22e5cc2aebefb6504c00c88b1546ad1b/previews/T4A/Trial_Motion.gif)

两案分别检查 S05 的 8 人 × 576 帧和 S07 的 12 人 × 624 帧。路径最小侧向或上方余量约 0.3304、0.4090 m。每案 53 次人车包围盒重合均继续做三角网格求交，未发现相交。车夫与车把的预期接触另计。轮速检查 1,248 个区间。人物通过不能代替相机通过。

## 5　复验、复现与隔离

|项目|实际结果|
|---|---|
|环境、静态检查|Codex Cloud，Blender 4.3.2，Cycles CPU。doctor、Ruff 通过|
|历史数据与 Python|H01–H20、110 条来源、61 个对象或组、13 镜头、17 字幕。原 401/401，含新增 19 项共 420/420，零跳过|
|原 Blender 全量回归|运行至最终 T4_REQUIRED 失败，退出 1，保留原 40 处断言。三区重复构建和保存重载一致|
|A 专项发布检查|退出 1。越段 6 栋、396 帧穿墙、钟盘不可见，C 与 A 各 16 处树叶接触。未将失败改为预期通过|
|Blender 破坏性反例|临时试件拒绝 9/9，含缩深、跨坎、后檐越界、隐藏墙和屋顶、伪造 A 级、堵 P04、错移道路及整栋错移。另核原始 S07 错误构图|
|文件保护|除追加 NOTES 和验收报告外，审核头原有 250 个文件逐字节比对一致。保留既有研究、SPEC、数据、源码、测试和全部旧图|

**正式 C**　2,422 对象，1,429,880 三角面，manifest `526b1027e6f6e1b12096ed14798920581602c7a0ca0dfe7b120f628c035f5dd1`。

**隔离 A**　2,520 对象，1,475,572 三角面，manifest `585858ad41d7ed41feaae273067721168799459209815fc9f0f49a706fb8d2e9`。重复生成及重载一致。CH、AH 也分别重复生成及重载，独立哈希列在渲染记录。

**渲染记录**　场景构建代码 `d3b5d3d1b2a32905d0740e6174b1a54c72c34cf4`。逐帧 commit 记录渲染时 HEAD，树高试件、剖切脚本修订和图版脚本随证据提交 `23b86cac22e5cc2aebefb6504c00c88b1546ad1b` 一并归档。19 张 preview 为 960 × 540、16 spp、OIDN，逐帧累计 549.355 s。24 张 smoke 为 320 × 180、4 spp，累计 118.937 s。记录的 Blender 单进程峰值 RSS 1,244,652 KiB。图版最大 391,791 字节。仅用工程渲染、拼版和图外标尺。生产性能未测。

**复现路径**　先按测试记录生成正式三区，再运行以下独立步骤。两项发布门禁应单独检查退出码。普通构建完全不读取 `build/T4A/`。停止调用试验脚本即可回到 C。

```bash
source scripts/runtime.sh
blender -b --factory-startup --python-exit-code 1 -P scripts/t4a_build.py -- 11
blender -b --factory-startup --python-exit-code 1 -P tests_blender/test_trial.py -- --release
blender -b --factory-startup --python-exit-code 1 -P tests_blender/trial_limits.py
bash scripts/t4a_render.sh
bash scripts/t4a_canopy.sh
python scripts/t4a_gallery.py
```

**本次只更新原 PR #5，保留草稿。** 正式坐标、试验用地、树高与超范围镜头均待所有者裁决。T4 未通过，不合并，不启动 T5 或正式生产。

---

## 原审核头 39d1863237b5 的原始验收存档

以下为补强前记录，含原始 25 张图版及原镜头首中尾联系表。其中“未实施”描述的是当时进度，最新隔离试验见上文。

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
