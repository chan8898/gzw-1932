# T0 估算、证据限制与待审事项

本次首次从 SPEC 和研究报告录入数据。未修改既有 A 级位置或尺寸。所有坐标为局部米制示意，位置级别限 C 或 U。今名、来源元数据只用于检索。影片中不得从这些字段生成路牌、船名或门牌。

## 待所有者裁决

- **版本**　SPEC §3 及原安装器要求 4.2 LTS，安装保持暂停。所有者已批准 4.3.2 作为开发和 CPU 预览基线，原生 OIDN 缺失，详见[版本证据与切换条件](docs/BLENDER_REVIEW.md)。未核准生产变更，未启用工作流。
- **时长**　§11 逐镜共 196 秒，按入点扣除 180 帧后为 188.5 秒。S06 直切，S99 的 12 秒内淡出，不再和前镜重叠。按 24 fps 从第 0 帧开始，终点不含在内。未擅自补帧或调整单镜时长。如需净片长 196 秒，须另审剪辑表。
- **片尾**　§11.1 S99 原文中的《湛江市城建志》和“湛江市文保资料”与 §14 地名规则冲突。原文逐字保存在 `credit_original`，S-D02 保留正式书名。展示候选稿改用“今湛江地方城建志”和“今湛江文保资料”，待确认署名方式，不可直接定稿。S02 的“左：延安路 1 号”按原脚本仅作字幕里的现址说明。S07 保留“克兰满索路，今民主路”。均无场内文字。
- **机位**　S01b 朝 265°，帆船 x 为 260 和 320，位于相机 x 为 150 至 135 的东侧，按此方向难以入画。保留原数据，待查相机或船位。S02 起点 x 为 5，略在所述人行带 6–14 之外，14 秒位移约 17.12 m。B03 按 §11 只要求在前段出现，定格时无法保证 V04 的右缘微露。S06 在 x 为 −5 处已到低地的描述与台阶末端 −4 相差 1 m，须按实际踏步复核眼高与落脚点。
- **S07**　相机在大众路内侧 (9, −1)，B08 暂放巷北，按 §11 取 300°，意在把钟亭与巷口同时纳入构图。报告 V10 约 290° 的视点不等于这个取景点。两角相差 10°，没有执行自动搜索，未声称满足投影阈值。后续搜索只允许在 §11 基准的 ±3 m、±8° 和 28–40 mm 内进行，失败即停。

## 证据边界

以报告的考证、查阅状态与警示为依据。索引行号从 1 起算，表内并列等级、禁用条件与待查项保留在 assessment 和 status。E、V 的来源链接按原表中出现的 S 类编号登记，编号取字母加两位数字，紧随的引文脚注不并入编号。未补写原表没有给出的 S 引用。对象与史料分开编号，场景 P04/P05 指古码头，不等于报告同号的地理控制点。区间 [1932, 1932] 仅表示用于本片的切片，不推断始建或拆除年份。

- B01 的传统 1903 年说与 1913 年旅馆说、B02 的传统 1900/1905 年说与 1921 年官邸说并存。对象起年按较晚的考证，称谓沿用规格。E09 要求隔街相对，B01 朝南、B02 朝北，双院墙与门位须复核。B06 区分 1917 年建、1925 年设代理及 1926 年开业，排除 1949 年弹孔。B04 未列入镜头，仅测试原貌约束。1941 附录未录入主片。
- B05 面积约 600 和 985 平方米的口径有异，平面按规格 38×16 暂估。双塔形制有据，高 28 m 为 U。B01、B02、B06、B08 的檐高分别取 11.4、9.2、13.5、9.6 m，B01 和 B08 的钟楼或钟亭顶取 15.75 和 13.8 m，均为估值。B02 等对象的总尺寸按较弱的分项保守判级。层高之和与檐高之差留待确定台基和檐口做法。
- R01、R02 路宽按 §6 取 C 级方案 12 和 9 m。报告认为精确值未知，估算误差分别约 ±3 和 ±2 m，保留 U 参数。校验区间遵循 SPEC，误差不放宽阈值。R06 总宽 14 m 和骑楼廊深 3 m 也待测，默认无行道树。R05 三个锚点暂在 x = −29，向西北至东南的缓曲和宽度变化留给后续生成。R08 只登记网格范围及街块规则。
- 轮船距示意岸线 730 − 16 = 714 m，500 m 为工程下限。小贩舢板参照 1942 年回忆，数量位置待核。V01 仅保留虚化岸线，不推演深水码头。西赤路全长 12 km，代表段 600 m，暂以南北直线锚定，缓弯及田、村、窑、塘、树的具体布局为 U，不建桥，不启用木麻黄。S04a 暂在路东向西看北行汽车，S04b 同速北行，初始相距 12 m，同速条件下不能同时实现明显远离效果。
- 赤坎 P05 的 5 m 高差、36 级、长 20.5 m、宽 2.35 m 按 A 录入，P04 借用为 C。踢高 0.139 m 是四舍五入，实际均分应取 5/36。其余八处仅作分布组，不编造逐处位置。坎高套用 P05，坎线待配准。填海后十处均离水。
- 未作 QGIS 配准，GeoJSON 输入须先投影、配准并采用本区米制坐标。未取得五份可选对照图，也未独立目视核实原报告中待查的原件。B01、B08 的开间与屋顶收头分别待 S-P02、S-P04 复核。报告中的待核资料、跨期类比和未立项视点不据此升级。

## 共用工程默认值

- 全局种子 1932。对全局种子的十进制文本、空字节和对象编号的 UTF-8 编码取 SHA-256，前八字节按大端无符号数使用。局部 +Y 为正面，罗盘角换为负向弧度。分布组锚点不代表逐栋建筑、树木、演员和车船的最终位置。非定向对象缺省朝北。镜头 z 相对地形，未指定时取 1.6 m。未指定俯仰、移轴暂为零。
- 1932 年 11 月 15 日、21.2°N、110.4°E 为创作设定。采用当地真太阳时，不重复作经度时差校正。09:00 至 10:40 相差 100 分钟，“约一小时车程”不据此精确计时。
- 颜色 U 默认按 §9 灰阶材质，不以试色断言原色。瓦类 A/B 共用模板保守取 B。雨渍、潮痕、青苔和明暗是程序化表现参数。庭院棕榈品种未知，羽状叶、树高、缺株率和红叶比例按规格试用。外观未知用素面、无字、简化或景深处理。
- 人物身高、步频、服饰搭配、巡警和行人数量、轮径、车速、船长及摆放沿用 §6、§8、§11 的示意参数。具体人物、个体轨迹、车辆外形、骑楼开间、店面开合与挂幌分配均未实证。组和模板只规定范围及行为，尚未生成实例或运动。
- H01–H20 目前检查结构、词表、数值与数据关系。自由描述仍需人工复核。尚不能据此排除生成后可见的文字、物件、遮挡、穿插或跨帧问题。AGENTS 的预览和构图要求保留至有项目几何的阶段，T0 不建模。

## 逐对象 U 清单

按初始 YAML 记录。location 为 U 的行列出坐标和罗盘角，其余位置参数见各区文件。未列明的 U 颜色和形制遵循上面的中性处理。数值单位为米、度、秒或无量纲比例，区间和数量以字段含义为准。

### xiying

|对象或组|U 维度|待核参数与当前默认值|
|---|---|---|
|land_xy|dims、color、location|`street_z=3`，`west_profile=[[-600, 4], [0, 3]]`，`walk_tree_x=[6, 14]`，`loc=[0, 0, 0]`，`heading_deg=0`|
|shore|dims、location|`top_z=3`，`mud_z=[0.5, 0]`，`slope="缓"`，`loc=[16, 0, 0]`，`heading_deg=0`|
|sea|dims、location|`tide=0`，`loc=[16, 0, 0]`，`heading_deg=0`|
|steamer_1|form、dims、color、location|`length=70`，`stacks=1`，`loc=[730, -60, 0]`，`heading_deg=200`|
|vendors|dims、color、location|`count=[3, 5]`，`radius=[10, 40]`，`loc=[730, -60, 0]`，`heading_deg=0`|
|junk_1|dims、color、location|`length=16`，`batten_sails=[1, 2]`，`loc=[260, -40, 0]`，`heading_deg=0`|
|junk_2|dims、color、location|`length=16`，`batten_sails=[1, 2]`，`loc=[320, -180, 0]`，`heading_deg=0`|
|skiffs|dims、color、location|`count=[4, 6]`，`x_range=[40, 400]`，`loc=[220, 0, 0]`，`heading_deg=0`|
|R01|color|`width=12`，`drain_width=0.4`|
|R02|color|`width=9`，`drain_width=0.4`，`sidewalk=[2, 3]`|
|R02x|dims、color、location|`width=8`，`centerline=[[-250, -80], [-250, 80]]`，`drain_width=0.4`，`loc=[-250, -80, 0]`，`heading_deg=0`|
|R02y|dims、color、location|`width=8`，`centerline=[[-545, -60], [-545, 60]]`，`drain_width=0.4`，`loc=[-545, -60, 0]`，`heading_deg=0`|
|B01|color|`bays_front=7`，`center_bays=3`，`roof_form="四坡顶加檐口"`，`slope=18`，`tower=[4.2, 4.2]`，`tower_cap="四坡顶与尖饰"`，`platform=6`，`veranda=2.8`|
|B01c|dims、color|`depth=8`|
|B01w|form、dims、color、location|`south_y=7`，`east_x=-12`，`height=1.6`，`gate="南墙正中素墙门柱"`，`loc=[-31, 7, 0]`，`heading_deg=180`|
|T_B01|color、location|`loc=[-9, 10, 0]`，`heading_deg=0`|
|B03|dims、color|`size=[42, 12]`，`floors=1`，`eaves=5.5`，`height=7`|
|B02|dims、color|`size=[22, 16]`，`floors=[4.6, 4.4]`，`height=11`，`veranda=3.2`，`roof="四坡顶灰瓦"`|
|B02w|form、dims、color、location|`height=1.6`，`loc=[-24, -7, 0]`，`heading_deg=0`|
|B06|dims、color、location|`size=[18, 14]`，`floors=[4.5, 4, 4]`，`height=14`，`loc=[-262, 15, 0]`，`heading_deg=180`|
|B06n|form、dims、color、location|`size=[16, 12]`，`height=8`，`loc=[-290, 18, 0]`，`heading_deg=180`|
|B05|color、location|`spire_top=28`，`tower_size=[5, 5]`，`eaves=10`，`ridge=16`，`loc=[-580, 0, 0]`，`heading_deg=90`|
|B05f|dims、location|`height=1.5`，`loc=[-557, 0, 0]`，`heading_deg=90`|
|L_xy|form、dims、color、location|`x_range=[-520, -60]`，`floors=[1, 2]`，`setback=[6, 15]`，`veranda_fraction=0.5`，`wall_height=1.6`，`height=10`，`loc=[-290, 0, 0]`，`heading_deg=90`|
|T_xy|dims、color、location|`spacing=9`，`jitter=2`，`gap=0.15`，`height_range=[10, 14]`，`loc=[0, 0, 0]`，`heading_deg=0`|
|palm_B01|dims、color、location|`count=[1, 2]`，`height_range=[6, 9]`，`loc=[-31, 11, 0]`，`heading_deg=0`|
|palm_B02|dims、color、location|`count=[1, 2]`，`height_range=[6, 9]`，`loc=[-24, -9, 0]`，`heading_deg=0`|
|pole_xy|dims、color、location|`spacing=38`，`jitter=4`，`height=7.5`，`wires=[2, 4]`，`loc=[-6, 0, 0]`，`heading_deg=0`|
|rick_xy|dims、color、location|`loc=[0, 0, 0]`，`heading_deg=0`|
|people_xy|dims、color、location|`density={"S02": [4, 6], "S03a": [2, 4], "S03b": [2, 4], "S03c": [2, 4]}`，`patrol={"S02": 1}`，`loc=[0, 0, 0]`，`heading_deg=0`|

### xichi_road

|对象或组|U 维度|待核参数与当前默认值|
|---|---|---|
|R09|dims、location|`width=6`，`centerline=[[0, -300], [0, 0], [0, 300]]`，`bend="直线接缓弯"`，`loc=[0, -300, 0]`，`heading_deg=0`|
|fields|form、dims、color、location|`ridges="同向"`，`horizon="低平无山峰"`，`loc=[-50, 0, 0]`，`heading_deg=0`|
|village|form、dims、color、location|`roof="低矮瓦屋群"`，`height=5`，`loc=[70, 100, 0]`，`heading_deg=0`|
|kiln|form、dims、color、location|`height=8`，`chimney=true`，`loc=[-60, 120, 0]`，`heading_deg=0`|
|pond|form、dims、color、location|`loc=[45, -100, 0]`，`heading_deg=0`|
|rural_banyan|form、dims、color、location|`height=12`，`loc=[-9, 0, 0]`，`heading_deg=0`|
|rural_shrub|form、dims、color、location|`height=1`，`loc=[8, 0, 0]`，`heading_deg=0`|
|bus|form、dims、color、location|`dust="淡尘"`，`loc=[0, 0, 0]`，`heading_deg=0`|
|ox|dims、color、location|`speed=0.9`，`loc=[0, 0, 0]`，`heading_deg=0`|

### chikan

|对象或组|U 维度|待核参数与当前默认值|
|---|---|---|
|land_ck|color、location|`edge_x=-24.5`，`loc=[-24.5, 0, 0]`，`heading_deg=0`|
|R06|color|`arcade_depth=3`，`street_trees=false`，`total_width=14`|
|R_dz|dims、color、location|`width=7`，`loc=[4, 0, 0]`，`heading_deg=90`|
|R05|color|`centerline=[[-29, -120], [-29, 0], [-29, 80]]`|
|R08|dims、color、location|`width=8`，`block=[40, 60]`，`centerline=[[7, 0], [220, 0]]`，`loc=[7, 0, 0]`，`heading_deg=90`|
|P04|color|`landings=[1, 2]`|
|P05|color|`landings=[1, 2]`|
|P_others|dims、color、location|`y_range=[-110, 70]`，`loc=[-4, 0, 0]`，`heading_deg=270`|
|B08|color、location|`bounds=[-24, -4, 1.2, 19.2]`，`floors=[4.8, 4.6]`，`tower=[3.6, 3.6]`，`tower_cap="小穹顶"`，`bays_front=5`，`side="北"`，`loc=[-14, 10.2, 0]`，`heading_deg=90`|
|B_sqa|form、dims、color、location|`bounds=[-24, -7, -14, -1.2]`，`roof="瓦坡顶"`，`height=7`，`loc=[-15.5, -7.6, 0]`，`heading_deg=90`|
|T_ck|dims、color、location|`height_range=[10, 16]`，`loc=[-24.5, -1.2, 0]`，`heading_deg=0`|
|Q_w|dims、color、location|`floors=[4.2, 3.6]`，`parapet=1.2`，`height=9`，`bay=4`，`bay_range=[3.6, 4.5]`，`depth=3`，`arch_fraction=0.5`，`loc=[-7, 0, 0]`，`heading_deg=90`|
|Q_e|dims、color、location|`floors=[4.2, 3.6]`，`parapet=1.2`，`height=9`，`bay=4`，`bay_range=[3.6, 4.5]`，`depth=3`，`arch_fraction=0.5`，`loc=[7, 0, 0]`，`heading_deg=270`|
|SH|color|`height=8`，`gable_fraction=0.1`，`high_wall_fraction=0.05`|
|L_sm|dims、color、location|`height=9`，`loc=[7, 0, 0]`，`heading_deg=0`|
|pole_ck|dims、color、location|`spacing=40`，`loc=[-4, 0, 0]`，`heading_deg=0`|
|ck_rickshaw|dims、color、location|`loc=[0, 0, 0]`，`heading_deg=0`|
|ck_handcart|dims、color、location|`loc=[4, 0, 0]`，`heading_deg=0`|
|ck_shoulder_pole|dims、color、location|`loc=[-4, 0, 0]`，`heading_deg=0`|
|ck_signboard_blank|dims、color、location|`loc=[7, 0, 0]`，`heading_deg=0`|
|people_ck|dims、color、location|`density={"S05": [8, 12], "S07": [12, 18]}`，`loc=[0, 0, 0]`，`heading_deg=0`|

## T0 补强复验（基于 e8ef8d2）

- **B01**　按报告 B01、E08 和 SPEC §7.1 补录半地下基座与分缝、中央开间微凸、完整东立面、主梯与双侧小梯的通向、石材与扶手、二三层通长外廊、钟楼位置及四面钟。外廊支承形态为 B 级，默认用券，仍允许方柱。报告写“双侧各两小弧梯”，规格写“两侧各有一组”，保留两侧分组，不在 T0 推定每组的构造。开间、屋顶、钟楼收头等 U 项仍待原照复核。未改尺寸、位置和证据等级。
- **P04 与 P05**　共享宽长、高差、级数、标称踢高、平台数量、端点范围的声明检查。未将 P05 实测证据转为 P04 的实测证据。标称踢高以 5/36 米按毫米取整，高差验收保留 4.95–5.05 米含端点。其余八处只校验分组及离水约束。
- **数量**　区间上下限可以相等，顺序倒置必须报错，不自动交换。模板巡警数、帆数、导线、平台及填充建筑层数也检查。只有 L_xy 的 floors 表示层数区间，其他建筑的逐层层高允许递减。
- **字幕**　只扫描展示字段，保留 S99 归档原文。规范化全半角和空白后检查禁用词、门牌及错年。S02、S07 现址说明限定于 §11.1 的对应文字和时间段。变更字幕时段或措辞应复核对应规则。数字年份检查面向本片 19xx、20xx 形式，S00 的片头年份须为 1932，其他字幕不得出现晚于 1932 的此类年份。码头编号仍可出现。词表与格式检查无法判定所有自由文本的史实和语义，仍需人工审片。
- **基线**　批准范围限 Blender 4.3.2 开发和 CPU 预览。沿用原文件名 scripts/install_cpu_trial.sh 方便云端复用。未批准正式生产，未启动 T1。本次无新预览、模型或视频。

## T1 白模与验收视图

本阶段以合并提交 `f224e4e389c033ef5bd7db5dc312ff9db8a29389` 为起点。所有 T0 史料、分级、尺寸、镜头、字幕和待裁决事项继续有效。未改动 data 或研究报告。尚无地图配准或新增原图核验。工程取值可在相应模块或构建参数中替换，不作为实测证据。

### 地形与白模边界

- **西营**　以 x 为 −600 和 0 的两个锚点线性插值，地面标高 4 至 3 m。人行带仍从 x 为 6 起算，其中先留出 0.4 m 明沟。岸堤以 x 为 16 的直线示意。泥滩暂向外延展 68 m 后降至零，再延伸 37 m 入水，底面降到 −0.8 m。默认潮位 0 m，可用 `--tide` 另建试验场景。海面为不透明的浅水代理，岸形和泥滩宽度 U。船只和实际锚泊距离检查留到有船体的阶段。
- **西营建筑**　只看位置和外包体量。B01 门前 6 m 宽的方块占位表示上层入口所需空间，未表现弧梯、拱券、栏杆、钟面或窗洞。临时中央凸出 0.58 m，檐板厚 0.14 m，钟楼与钟亭收头用 0.8 m 高的简化坡顶，B01 和 B08 屋面最高处暂取 13.5 和 10.4 m。坡顶、院墙转折和庭院退让是可替换的轮廓。B05 只保留双尖体块，尖塔各以自身底面中心的地面取高。初测以主体中心取地面产生 0.0275 m 偏差，已修正几何。L_xy 仅在规格规定的填充带放置占位组，按编号独立抽取退让和高度，给横街与银行留空。既有道路轴线在教堂处与地块相交，终点待配准，白模路面在地块下方延续。
- **西赤路**　R09 只表示 12 km 路线上一段 600 m 的样段。先沿正北 360 m，再用 240 个 1 m 线段渐转约 15°。宽 6 m 和弯道走向均为 U。双辙偏移 ±0.8 m、垄距 1.5 m、荒坡最高约 2.65 m、鱼塘占位 30×20 m 和水位 −0.18 m 均为工程值。四个小体块共同表示原有 village 组，不主张存在四栋可考建筑。砖窑与烟囱是合计 8 m 的轮廓。无桥、额外地标、车辆或树种推断。
- **赤坎**　上坎与填海区标高分别为 5 和 0 m。R05 围绕 x 为 −29 的基线形成缓曲，横向偏移由 0.42 m 和 0.23 m 两个系数控制。两项宽度扰动幅度 0.39 和 0.22 m，仍须满足 3–5 m。青石条以半米纵向分行、错缝、毫米级倒边示意。单侧明渠暂宽 0.36 m，局部盖板只作瓦通管位置示意。R06 西沟暂宽 0.4 m，石与碎石混合范围为试值。明沟深约 0.22 m，路面相对地面做毫米级抬升以避免重面。P04、P05 只检查标称宽长、36 级与 5 m 高差，中部暂加宽一级作平台。另八处仍是数据组，未编造个体坐标。
- **铺屋进深冲突**　R05 东侧至 x 为 −24.5 的坎边仅约 2 m，放不下 SH 的 12 m 进深。西侧保留 12 m，东侧临时截至 x 为 −24.6 的薄体块并按 U 标红加线框，给石阶留空。原始进深未改，东侧进深没有通过实测验收。铺屋分隔节距 4.5 m、退让 0.06–0.31 m、分层高度 3.32 m 均为白模参数。骑楼只留挑出体积，三民街块内 L_sm 只是一组 U 级占位，不代表实际建筑数量或地籍。
- **证据视图**　按来源对象的形制维度着色。无依据的临时几何降为 U 显示，包括临时人行带、部分屋面、体量占位、截短铺屋和明渠盖板。U 附加三角线框，线框并非真实构件。颜色不代表具体尺寸、坐标、原始涂色或每栋房屋的存在均已核实。判读时须同时看 YAML 的五个分级维度。未将工程取值回填为历史依据。

### 摄影与显示

- S02 仅验收视图向东 2 m、向南 2 m，平移总量约 2.83 m，朝向增加 2°，取 29 mm。末帧 (9, −15)、297°，眼高 1.6 m。粗屋面仍挡住部分钟楼。S05 沿原关键点，28 mm，眼高 1.6 m，主图选中帧便于看路宽和铺屋。尾帧转向 P04，原终点 y 为 3，与巷口 y 为 0 不完全正对。白模不代替 §11.0 成片构图、遮挡、人物和运动验收。临时机位按关键点线性采样，没有写回镜头 YAML。
- QA 俯瞰均为单独正交测视图，覆盖各区建模范围，不加入主片、时间轴或透视相机限高测试。T1 手机图全部从同次构建场景的真实帧转存。五份参考图仍缺失，S02 和 S07 对照页左栏使用实际白模末帧，右栏在场景画面外标明缺少 S-P02、S-P04。没有进行原照像素对照。S07 核验帧可见石阶与邻近体块，钟亭未完整入画，不计为成片构图通过。
- 西赤路光照暂用 09:50 当地太阳时。太阳能量 4.5，天空强度 0.10，少量程序化云。按线性 HDR 合成 Mist，普通机位强度 0.22，S01 预留 0.58，正交视图关闭距离泛白。白模按材质区分浅深以显露边界，白模及灰阶帧转 Rec.709 亮度。试色 RGB 仅按 common 的文字描述近似。墙根潮痕按 0–0.6 m，老化遮罩强度和雨纹均为工程选择。仅开发及 CPU 预览使用 4.3.2，外部 OIDN 限不透明画面，未验证正式生产。
