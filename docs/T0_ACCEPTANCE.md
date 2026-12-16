# T0 补强版验收报告

以 main 的 `5ddc1084b4337dc7f7230d7eec8f32fa756dd371` 为基线。仅在 Codex Cloud 运行。T0 数据层自动验收通过，待所有者审核。未进入 T1。

## 交付范围

- 建立目录、README、忽略规则、云端自检和开发与 CPU 预览环境入口。原安装器、研究原件、AGENTS、SPEC 和执行手册保持原样。[版本修订案](BLENDER_REVIEW.md)含此前独立兼容性验证记录、测试差异、安装和 Actions 切换条件。
- 八份 YAML 与 JSON Schema 2020-12。西营 30、西赤路 9、赤坎 22 条对象或布置组，包含十处古码头的两处单列与八处成组。另有公共材质、人物、交通、植被、禁用表、镜头与字幕。索引与报告表格对照得到 E 30、S 41、B 12、R 9、V 18，共 110 条。引用可回查行号，未把每个编号计作独立原件。
- 纯 Python 的结构校验、模型读取、历史规则和报告、坐标与 GeoJSON、时间轴、太阳位置与独立随机流。未执行城市场景生成、Blender 几何、构图、渲染、视频编码或 GitHub Actions。预览目录只有占位文件，无联系表或证据图。
- [NOTES](../NOTES.md) 列明 U 参数及待审事项。需裁决 S99 地名与正式书名、净片长口径和机位矛盾。还需配准地图、人工核对原图、验证外部降噪对真实场景的适用性。所有者已批准 4.3.2 作为开发和 CPU 预览基线，正式生产尚未获批。

## 本轮修复与对照复验

与 PR #1 初版 `e8ef8d2` 比较，原 173 项测试保留，新增 138 项。将同一份新增用例复制到该提交的独立导出目录，仅执行 `pytest tests/test_t0_review.py -q --tb=no`，得到 104 项失败、34 项通过。失败项包括对新增字段的要求。补强后全部 311 项通过，两轮 pytest 均无跳过。原版的 173 项结果仍可在该提交历史中查阅。

|审核项|补强内容|保留的边界|
|---|---|---|
|B01 必要形态|按 §7.1、E08 和 B01 补录 11 个参数，Schema 强制基座、三层、南、东两立面要求、双侧小弧梯、平台、外廊、栏杆、屋面和钟楼等。检查钟楼平面为正方形，错误携带对象 ID|支承允许券或方柱，开间数、屋顶和钟楼收头继续列 U。檐高与总高区间不变|
|P04 尺寸|与 P05 共用宽 2.35 m、长 20.5 m、36 级、标称踢高、端点范围、平台数量与高差检查|保留 5±0.05 m 及两端点。P04 尺寸 C，P05 尺寸 A，八处占位组不套用实测|
|数量顺序|检查 count、导线数、帆数、平台数、巡警数、填充楼层区间。正常值、倒置、等端点与错误类型均有用例|允许单个合法 count 或有序闭区间，保留人群上下界和 H20 同框限制|
|字幕史实|对展示文本应用禁用表，检查错年、今名、门牌、错时段例外与夹带内容。空格、全角数字不能掩盖禁项|17 条字幕及原文归档未改动。仅允许既定 S02、S07 现址注释，保留“今广东湛江”、古码头编号与历史日期|

### 命令行对照

分别复制初版与补强版的 data 目录，每次只改一个字段，运行 `python -m gzw.validate --year 1932 --data <副本> --out <独立目录>`。四组原版均误放行，补强版均退出 1 并写出诊断。另有自动测试验证失败会清除旧时间轴。可用 `pytest -q tests/test_t0_review.py -k review_cli` 重跑四项。

```text
B01 stairs 删除
  原版 exit 0 timeline.json 有
  补强版 exit 1 timeline.json 无 DATA xiying_1932/B01$.objects[12].params: 'stairs' is a required property
P04 width 2.36
  原版 exit 0 timeline.json 有
  补强版 exit 1 timeline.json 无 DIM chikan/P04 石阶宽须为 2.35 m、长须为 20.5 m
vendors count [5, 3]
  原版 exit 0 timeline.json 有
  补强版 exit 1 timeline.json 无 RANGE vendors count 数量区间倒置
S07 text 南华大酒店
  原版 exit 0 timeline.json 有
  补强版 exit 1 timeline.json 无 H02 S07 禁用项 南华大酒店
```

## 复验结果

在仓库根目录运行 `source scripts/runtime.sh`。已运行 `bash scripts/install_cpu_trial.sh` 复用预装 Blender 和缓存的工具包，退出码 0。以下三项均退出 0，自检中五份可选对照图缺失，按 SPEC §3 登记，不阻断 T0。

```text
$ bash scripts/doctor.sh
开发和 CPU 预览基线 Blender 4.3.2 已获批准，正式生产基线未获批准
Blender 4.3.2
blender 4.3.2+dfsg-2
blender-data 4.3.2+dfsg-2
/usr/bin/blender: OK
/workspace/gzw-1932/cache/oidn-2.5.1.x86_64.linux/bin/oidnDenoise: OK
No broken requirements found.
bpy 4.3.2
Cycles CPU /usr/bin/blender 4.3.2 3.13.5 (main, Aug 10 2026, 12:06:59) [GCC 14.2.0]
Blender 4.3.2

Blender quit
External OIDN 2.5.1
  Type: CPU
 ... ass               V->V       Render ASS subtitles onto input video using the libass library.
 ... subtitles         V->V       Render text subtitles onto input video using the libass library.
 V....D libx264              libx264 H.264 / AVC / MPEG-4 AVC / MPEG-4 part 10 (codec h264)
 V....D libx264rgb           libx264 H.264 / AVC / MPEG-4 AVC / MPEG-4 part 10 RGB (codec h264)
Noto Sans CJK SC
Noto Serif CJK SC
可选对照图缺失 S-P01_wharf.jpg
可选对照图缺失 S-P02_government_house.jpg
可选对照图缺失 S-P03_chinese_area.jpg
可选对照图缺失 S-P04_chamber.jpg
可选对照图缺失 S-M05_map_1931.png
```

```text
$ pytest -q
........................................................................ [ 23%]
........................................................................ [ 46%]
........................................................................ [ 69%]
........................................................................ [ 92%]
.......................                                                  [100%]
311 passed in 7.46s
```

```text
$ python -m gzw.validate --year 1932
1932 数据校验通过 · H01–H20 · 110 条来源 · 61 条对象/组 · 13 镜头 · 17 字幕 · 4524 帧 / 188.5 s
几何、构图与渲染未执行。
```

错误年代独立复验按预期退出 1，未生成时间轴。

```text
$ python -m gzw.validate --year 1941 --out out/invalid
H01 仅允许主片 1932
exit 1
```

两次 1932 校验输出的 SHA-256 完全一致，仅覆盖数据层产物。尚无场景 manifest。

```text
e9fcb427f1dacc39bebcaf006f8b28f5f22a7b8f2230e58cbcc095eef3639a33  out/timeline.json
ff4baad83a3811920ebb02bbcdc7b70dc6a7afdeb1bf5e196e9d7b00af8ecd51  out/validation_report.md
```

## 测试范围

|测试模块|通过|失败|错误|跳过|
|---|---:|---:|---:|---:|
|tests.test_dataset|26|0|0|0|
|tests.test_history|123|0|0|0|
|tests.test_math|24|0|0|0|
|tests.test_t0_review|138|0|0|0|
|总计|311|0|0|0|

原始数据逐条核对镜头、字幕与史料表编号。覆盖命令行、空缺或损坏文件、重复 YAML 键、引用循环、无效等级、未知来源、跨区重号、非有限坐标、异常 GeoJSON、越界与边界值、字幕重叠、转场、跨进程种子。Ruff 检查也通过。

## H01–H20 数据层正反例

每行先验证完整正常数据，再只改变所列字段并要求返回对应的错误编号。后续还须核查生成物与画面。“—”表示此行未单列几何断言。所有几何和可见性检查均未执行。

|规则|正常数据|反例注入|反例结果|后续实测|
|---|---|---|---|---|
|H01 年代|通过|`B01.year_range = [1933, 1945]`|检出 H01|—|
|H02 晚建对象|通过|`B01.id = NANHUA`|检出 H02|—|
|H03 未建港工|通过|`shore.kind = structure.T_PIER`|检出 H03|—|
|H04 外海锚泊|通过|`steamer_1.transform.loc = [116, 0, 0]`|检出 H04|岸线多边形最近距离|
|H05 古码头离水|通过|`P04.params.dry = False`|检出 H05|水体、船只与石阶包围盒|
|H06 西营限高|通过|`B06.params.height = 16.51`|检出 H06|相对地形顶高、尖塔及檐高|
|H07 赤坎限高|通过|`Q_e.params.height = 13.01`|检出 H07|相对地形顶高、钟亭及檐高|
|H08 历史铺装|通过|`R02.params.surface = asphalt`|检出 H08|—|
|H09 无字无门牌|通过|`B02.params.house_number = 1`|检出 H09|—|
|H10 年代标识|通过|`B02.tags = ['japanese_army']`|检出 H10|—|
|H11 现代物件|通过|`rick_xy.kind = vehicle.motorcycle`|检出 H11|—|
|H12 植被|通过|`T_xy.kind = tree.casuarina`|检出 H12|—|
|H13 改建状态|通过|`B06.params.bullet_holes = True`|检出 H13|—|
|H14 跨区交通|通过|`S04a.region = xiying`|检出 H14|—|
|H15 眼高|通过|`S06.camera.keys.1.loc = [-5, 0, 3.01]`|检出 H15|相机全路径对地高度|
|H16 白昼|通过|`S02.daylight = False`|检出 H16|—|
|H17 海边街|通过|`R06.name_today = 东堤路`|检出 H17|—|
|H18 地方装饰|通过|`Q_e.params.style = 满洲窗`|检出 H18|—|
|H19 隔街对望|通过|`R02.params.width = 12`|检出 H19|实际院墙和退界|
|H20 汽车|通过|`bus.params.count = 2`|检出 H20|逐帧可见性|

H04 采用示意直岸线与船锚点的横向距离，H05 核查离水声明与水体、船只类别。H06、H07 和尺寸边界只检查声明值。H15 读取相对地面的关键帧眼高。H19 核对道路、朝向、院墙和位置关系。H20 按镜头汇总车辆声明。关键词与白名单无法证明渲染后的画面无文字或穿帮。

## 分区证据统计

每条对象或组在每个维度只计一次，单元格按 A / B / C / U 排列。U 参数与默认值见 [NOTES](../NOTES.md)。

|区域|存在|形制|尺寸|位置|颜色|
|---|---|---|---|---|---|
|xiying|25 / 5 / 0 / 0|8 / 16 / 1 / 5|0 / 0 / 5 / 25|0 / 0 / 6 / 24|0 / 1 / 2 / 27|
|xichi_road|3 / 6 / 0 / 0|1 / 1 / 0 / 7|0 / 0 / 0 / 9|0 / 0 / 0 / 9|1 / 0 / 0 / 8|
|chikan|22 / 0 / 0 / 0|13 / 8 / 0 / 1|3 / 0 / 5 / 14|0 / 0 / 6 / 16|1 / 0 / 0 / 21|

## 太阳与时间轴

当地太阳时，单位为度。高度角、方位角均在原定 ±1.5° 容差内。

|时刻|高度角|方位角|规格目标|
|---|---:|---:|---|
|09:00|30.819|128.582|30.3 / 129|
|10:40|45.890|152.195|45 / 153|

总长 4704 帧，扣除入点溶接 180 帧后共 4524 帧，按 24 fps 为 188.5 秒。

|镜头|起帧|结束帧（不含）|重叠帧|
|---|---:|---:|---:|
|S00|0|240|0|
|S01a|228|468|12|
|S01b|450|690|18|
|S02|672|1248|18|
|S03a|1230|1518|18|
|S03b|1500|1788|18|
|S03c|1764|2052|24|
|S04a|2040|2232|12|
|S04b|2208|2400|24|
|S05|2382|2958|18|
|S06|2958|3630|0|
|S07|3612|4236|18|
|S99|4236|4524|0|

## 全部用例

按第二次 `pytest -q --junitxml=out/test-results.xml` 的实际记录逐项列出。

<details>
<summary>tests.test_dataset · 26 项通过</summary>

```text
PASS test_index
PASS test_spec_rows
PASS test_inventory
PASS test_every_document
PASS test_coordinates[coords0]
PASS test_coordinates[coords1]
PASS test_coordinates[coords2]
PASS test_coordinates[coords3]
PASS test_coordinates[coords4]
PASS test_coordinates[coords5]
PASS test_coordinates[coords6]
PASS test_invalid_record[sources-bad0]
PASS test_invalid_record[year_range-bad1]
PASS test_invalid_record[year_range-bad2]
PASS test_invalid_record[evidence-bad3]
PASS test_invalid_record[transform-bad4]
PASS test_invalid_record[id-]
PASS test_invalid_record[tags-bad6]
PASS test_bad_file
PASS test_cyclic_yaml
PASS test_cli[valid-\u6570\u636e\u6821\u9a8c\u901a\u8fc7]
PASS test_cli[year-H01]
PASS test_cli[forbidden-H02]
PASS test_cli[invalid-DATA]
PASS test_cli[missing-DATA]
PASS test_cli[unknown-REF]
```

</details>

<details>
<summary>tests.test_history · 123 项通过</summary>

```text
PASS test_rule_pair[H01]
PASS test_rule_pair[H02]
PASS test_rule_pair[H03]
PASS test_rule_pair[H04]
PASS test_rule_pair[H05]
PASS test_rule_pair[H06]
PASS test_rule_pair[H07]
PASS test_rule_pair[H08]
PASS test_rule_pair[H09]
PASS test_rule_pair[H10]
PASS test_rule_pair[H11]
PASS test_rule_pair[H12]
PASS test_rule_pair[H13]
PASS test_rule_pair[H14]
PASS test_rule_pair[H15]
PASS test_rule_pair[H16]
PASS test_rule_pair[H17]
PASS test_rule_pair[H18]
PASS test_rule_pair[H19]
PASS test_rule_pair[H20]
PASS test_id_kind_tag[id-H02-NANHUA]
PASS test_id_kind_tag[id-H02-JINGHUA]
PASS test_id_kind_tag[id-H02-NANTIAN]
PASS test_id_kind_tag[id-H02-CHANGQIAO_PIER]
PASS test_id_kind_tag[id-H03-T_PIER]
PASS test_id_kind_tag[id-H03-MILITARY_PIER_1902]
PASS test_id_kind_tag[id-H03-ARSENAL_PIER]
PASS test_id_kind_tag[id-H03-DRY_DOCK]
PASS test_id_kind_tag[kind-H02-NANHUA]
PASS test_id_kind_tag[kind-H02-JINGHUA]
PASS test_id_kind_tag[kind-H02-NANTIAN]
PASS test_id_kind_tag[kind-H02-CHANGQIAO_PIER]
PASS test_id_kind_tag[kind-H03-T_PIER]
PASS test_id_kind_tag[kind-H03-MILITARY_PIER_1902]
PASS test_id_kind_tag[kind-H03-ARSENAL_PIER]
PASS test_id_kind_tag[kind-H03-DRY_DOCK]
PASS test_id_kind_tag[tags-H02-NANHUA]
PASS test_id_kind_tag[tags-H02-JINGHUA]
PASS test_id_kind_tag[tags-H02-NANTIAN]
PASS test_id_kind_tag[tags-H02-CHANGQIAO_PIER]
PASS test_id_kind_tag[tags-H03-T_PIER]
PASS test_id_kind_tag[tags-H03-MILITARY_PIER_1902]
PASS test_id_kind_tag[tags-H03-ARSENAL_PIER]
PASS test_id_kind_tag[tags-H03-DRY_DOCK]
PASS test_inclusive_limits[B01-height-15]
PASS test_inclusive_limits[B01-height-16.5]
PASS test_inclusive_limits[B01-eaves-11]
PASS test_inclusive_limits[B01-eaves-12]
PASS test_inclusive_limits[B02-eaves-8.5]
PASS test_inclusive_limits[B02-eaves-10]
PASS test_inclusive_limits[B08-height-13]
PASS test_inclusive_limits[B08-height-14.5]
PASS test_inclusive_limits[B08-eaves-9]
PASS test_inclusive_limits[B08-eaves-10]
PASS test_inclusive_limits[T_B01-height-16]
PASS test_inclusive_limits[Q_e-height-13]
PASS test_inclusive_limits[R02-width-8]
PASS test_inclusive_limits[R02-width-10]
PASS test_inclusive_limits[R05-width-3]
PASS test_inclusive_limits[R05-width-5]
PASS test_inclusive_limits[P04-drop-4.95]
PASS test_inclusive_limits[P04-drop-5.05]
PASS test_boundary
PASS test_counterexamples[P05-steps-35-DIM]
PASS test_counterexamples[P04-drop-4.94-DIM]
PASS test_counterexamples[R05-width-5.01-DIM]
PASS test_counterexamples[B01-eaves-10.9-H06]
PASS test_counterexamples[B08-height-14.51-H07]
PASS test_counterexamples[T_ck-height_range-wrong5-H07]
PASS test_counterexamples[T_xy-height_range-wrong6-H06]
PASS test_counterexamples[P04-docked-True-H05]
PASS test_counterexamples[steamer_1-anchored-False-H04]
PASS test_counterexamples[B06-sign-wrong9-H09]
PASS test_counterexamples[B06-windows-\u540e\u88c5\u73bb\u7483\u7a97-H13]
PASS test_counterexamples[B02-decor-\u65e5\u672c\u65d7-H10]
PASS test_counterexamples[B01-material-PVC-H11]
PASS test_counterexamples[R01-marking-\u73b0\u4ee3\u8def\u7f18\u77f3-H08]
PASS test_counterexamples[R05-equipment-\u6d88\u9632\u6813-H08]
PASS test_counterexamples[Q_e-decoration-\u5f00\u5e73\u7889\u697c-H18]
PASS test_counterexamples[R02-plaza-True-H19]
PASS test_counterexamples[bus-shots-wrong17-H20]
PASS test_duplicate_object_across_regions
PASS test_source[E99]
PASS test_source[S-P99]
PASS test_source[V99]
PASS test_source[R99]
PASS test_source[B99]
PASS test_second_motor_vehicle
PASS test_no_boats_or_water
PASS test_prison
PASS test_text
PASS test_anachronism[\u6e5b\u6c5f\u5e02]
PASS test_anachronism[\u6e5b\u6c5f]
PASS test_anachronism[\u4eca\u6e5b\u6c5f\u5e02]
PASS test_anachronism[\u4eca\u6e5b\u6c5f\u4e0e\u6e5b\u6c5f]
PASS test_wrong_year
PASS test_night
PASS test_banned_tags[\u73b0\u4ee3\u8def\u7f18\u77f3]
PASS test_banned_tags[\u73b0\u4ee3\u516c\u4ea4\u8f66]
PASS test_banned_tags[LED]
PASS test_banned_tags[\u5851\u6599]
PASS test_banned_tags[\u5927\u738b\u6930\u5b50]
PASS test_banned_tags[\u6728\u9ebb\u9ec4]
PASS test_banned_tags[\u5f00\u5e73\u7889\u697c]
PASS test_banned_tags[\u591c\u666f]
PASS test_banned_tags[\u65e5\u672c\u65d7]
PASS test_banned_tags[\u6a58\u7ea2\u6f06]
PASS test_banned_tags[\u540e\u88c5\u73bb\u7483\u7a97]
PASS test_vehicle_whitelist
PASS test_missing_walls
PASS test_region_vehicle
PASS test_modern_caption
PASS test_height_and_width_ranges
PASS test_layout_errors[B05-towers-1-H06]
PASS test_layout_errors[steamer_1-docked-True-H04]
PASS test_layout_errors[steamer_1-flag-True-H04]
PASS test_layout_errors[P_others-water-True-H05]
PASS test_layout_errors[ox-shots-bad4-H14]
PASS test_layout_errors[R02-centerline-bad5-RANGE]
PASS test_layout_errors[B08-bounds-bad6-RANGE]
PASS test_nested_shot_text
PASS test_wrong_street_in_s02
PASS test_no_georeferenced_positions
```

</details>

<details>
<summary>tests.test_math · 24 项通过</summary>

```text
PASS test_total
PASS test_bad_transition[0-1]
PASS test_bad_transition[1--1]
PASS test_bad_transition[1-240]
PASS test_bad_transition[2-239]
PASS test_bad_cue
PASS test_sun[time0-expected0]
PASS test_sun[time1-expected1]
PASS test_compass[0-xy0]
PASS test_compass[90-xy1]
PASS test_compass[180-xy2]
PASS test_compass[270-xy3]
PASS test_seed_cross_process
PASS test_override[LineString-coords0-True]
PASS test_override[Point-coords1-True]
PASS test_override[Polygon-coords2-True]
PASS test_override[Point-coords3-False]
PASS test_override[Point-coords4-False]
PASS test_override[Point-coords5-False]
PASS test_override[LineString-coords6-False]
PASS test_override[Polygon-coords7-False]
PASS test_invalid_solar_input
PASS test_invalid_angles
PASS test_subtitles_cannot_overlap
```

</details>

<details>
<summary>tests.test_t0_review · 138 项通过</summary>

```text
PASS test_b01_missing[size]
PASS test_b01_missing[floors]
PASS test_b01_missing[base]
PASS test_b01_missing[bays_front]
PASS test_b01_missing[center_bays]
PASS test_b01_missing[center_projecting]
PASS test_b01_missing[east_facade]
PASS test_b01_missing[stairs]
PASS test_b01_missing[stair_access]
PASS test_b01_missing[stair_material]
PASS test_b01_missing[stair_rail]
PASS test_b01_missing[platform]
PASS test_b01_missing[veranda]
PASS test_b01_missing[veranda_floors]
PASS test_b01_missing[veranda_full_length]
PASS test_b01_missing[veranda_support]
PASS test_b01_missing[rail]
PASS test_b01_missing[roof_form]
PASS test_b01_missing[slope]
PASS test_b01_missing[tower]
PASS test_b01_missing[tower_position]
PASS test_b01_missing[clock_faces]
PASS test_b01_missing[tower_cap]
PASS test_b01_shape[stairs-\u76f4\u68af]
PASS test_b01_shape[rail-]
PASS test_b01_shape[clock_faces-1]
PASS test_b01_shape[floors-bad3]
PASS test_b01_shape[veranda_floors-bad4]
PASS test_b01_shape[veranda_full_length-False]
PASS test_b01_shape[veranda_support-\u73bb\u7483]
PASS test_b01_shape[tower-bad7]
PASS test_b01_shape[tower-bad8]
PASS test_b01_shape[tower_cap- ]
PASS test_b01_shape[bays_front-2]
PASS test_b01_shape[center_bays-0]
PASS test_b01_shape[platform-0]
PASS test_b01_shape[veranda--1]
PASS test_b01_shape[east_facade-False]
PASS test_b01_alternative
PASS test_pier_dimensions[length-20.51-P04]
PASS test_pier_dimensions[length-20.51-P05]
PASS test_pier_dimensions[width-2.34-P04]
PASS test_pier_dimensions[width-2.34-P05]
PASS test_pier_dimensions[drop-5.051-P04]
PASS test_pier_dimensions[drop-5.051-P05]
PASS test_pier_dimensions[steps-37-P04]
PASS test_pier_dimensions[steps-37-P05]
PASS test_pier_dimensions[riser-0.2-P04]
PASS test_pier_dimensions[riser-0.2-P05]
PASS test_pier_dimensions[x_range-bad5-P04]
PASS test_pier_dimensions[x_range-bad5-P05]
PASS test_pier_dimensions[landings-bad6-P04]
PASS test_pier_dimensions[landings-bad6-P05]
PASS test_pier_dimensions[length-None-P04]
PASS test_pier_dimensions[length-None-P05]
PASS test_pier_dimensions[width-None-P04]
PASS test_pier_dimensions[width-None-P05]
PASS test_pier_dimensions[riser-None-P04]
PASS test_pier_dimensions[riser-None-P05]
PASS test_quantity_order[vendors-count-bad0]
PASS test_quantity_order[skiffs-count-bad1]
PASS test_quantity_order[palm_B01-count-bad2]
PASS test_quantity_order[bus-count-bad3]
PASS test_quantity_order[junk_1-batten_sails-bad4]
PASS test_quantity_order[pole_xy-wires-bad5]
PASS test_quantity_order[P04-landings-bad6]
PASS test_quantity_order[L_xy-floors-bad7]
PASS test_count_valid[3]
PASS test_count_valid[value1]
PASS test_count_valid[value2]
PASS test_count_type[value0]
PASS test_count_type[value1]
PASS test_count_type[value2]
PASS test_count_type[value3]
PASS test_count_type[value4]
PASS test_common_quantities
PASS test_caption_bans[H01-1941 \u5e74\u7684\u8d64\u574e]
PASS test_caption_bans[H02-\u5357\u534e\u5927\u9152\u5e97]
PASS test_caption_bans[H02-\u4eac\u534e\u9152\u5e97]
PASS test_caption_bans[H02-\u5357\u5929\u9152\u5e97]
PASS test_caption_bans[H02-\u957f\u6865\u7801\u5934]
PASS test_caption_bans[H02-NANHUA]
PASS test_caption_bans[H03-T \u5f62\u6df1\u6c34\u7801\u5934]
PASS test_caption_bans[H03-\u519b\u6e2f\u6808\u6865]
PASS test_caption_bans[H08-\u6ca5\u9752\u8def\u9762]
PASS test_caption_bans[H09-\u95e8\u724c \uff11\uff12 \u53f7]
PASS test_caption_bans[H09-\u971e\u98de\u5927\u9a6c\u8def\u4e09\u53f7]
PASS test_caption_bans[H10-\uff08\u4e2d\u5c71\u4e8c\u8def\uff0c\u4eca\u6c11\u4e3b\u8def\uff09]
PASS test_caption_bans[H10-\uff08\u4eca\u6c11\u4e3b\u8def\u548c\u5ef6\u5b89\u8def\uff09]
PASS test_caption_bans[H10-\u65e5\u672c\u56fd\u65d7]
PASS test_caption_bans[H10-\u65e5 \u519b]
PASS test_caption_bans[H10-\u4eca\u6e5b\u6c5f \u5e02]
PASS test_caption_bans[H10-japanese_army]
PASS test_caption_bans[H10-\u6e5b\u6c5f\u5e02\u57ce\u5efa\u5fd7]
PASS test_caption_bans[H10-\u6c11\u4e3b\u8def]
PASS test_caption_bans[H11-\u73b0\u4ee3\u516c\u4ea4]
PASS test_caption_bans[H12-\u5927\u738b\u6930\u5b50]
PASS test_caption_bans[H13-\u94f6\u884c\u5f39\u5b54]
PASS test_caption_bans[H16-\u591c\u666f]
PASS test_caption_bans[H17-\u897f\u8425\u6d77\u8fb9\u8857]
PASS test_caption_bans[H18-\u6ee1\u6d32\u7a97]
PASS test_caption_bans[H19-\u5e7f\u573a]
PASS test_caption_exceptions_are_local[0- \uff0f \u73b0\u5728\u7684\u6e5b\u6c5f-H10]
PASS test_caption_exceptions_are_local[3- \uff0f \u6939\u5ddd\u5927\u9053-H10]
PASS test_caption_exceptions_are_local[4- \uff0f \u95e8\u724c 2 \u53f7-H09]
PASS test_caption_exceptions_are_local[14- \uff0f \u4e1c\u5824\u8def-H17]
PASS test_caption_exceptions_are_local[-1- \uff0f \u957f\u6865\u7801\u5934-H02]
PASS test_credit_metadata_only
PASS test_review_cli[xiying_1932-B01-stairs-None-stairs]
PASS test_review_cli[chikan_1932-P04-width-2.36-P04]
PASS test_review_cli[xiying_1932-vendors-count-bad2-RANGE]
PASS test_review_cli[subtitles_zh-S07-text-\u5357\u534e\u5927\u9152\u5e97-H02]
PASS test_gov_house_unknowns_remain_declared[bays_front]
PASS test_gov_house_unknowns_remain_declared[roof_form]
PASS test_gov_house_unknowns_remain_declared[tower_cap]
PASS test_pier_boundary[4.95-P04]
PASS test_pier_boundary[4.95-P05]
PASS test_pier_boundary[5-P04]
PASS test_pier_boundary[5-P05]
PASS test_pier_boundary[5.05-P04]
PASS test_pier_boundary[5.05-P05]
PASS test_fill_storey_count[floors-bad0]
PASS test_fill_storey_count[floors-bad1]
PASS test_fill_storey_count[floors-bad2]
PASS test_specific_cues[0-H01-1931 \u5e74\u5e7f\u5dde\u6e7e]
PASS test_specific_cues[1-H01-\uff11\uff19\uff13\uff19 \u5e74\u9152\u5e97\u5f00\u4e1a]
PASS test_specific_cues[3-H10-\u53f3\uff1a\u516c\u4f7f\u7f72\u65e7\u5740\u3000\u5de6\uff1a\u5ef6\u5b89\u8def 1 \u53f7 \uff0f \u9519\u7528\u5176\u4ed6\u5b57\u5e55\u7684\u4f8b\u5916]
PASS test_specific_cues[14-H10-\u6d77\u8fb9\u8857\uff08\u4e2d\u5c71\u4e8c\u8def\uff0c\u4eca\u6c11\u4e3b\u8def\uff09]
PASS test_specific_cues[15-H10-\u6d77\u8fb9\u8857\uff08\u514b\u5170\u6ee1\u7d22\u8def\uff0c\u4eca\u6c11\u4e3b\u8def\uff09]
PASS test_specific_cues[16-H10-\u4eca\u5e7f\u4e1c\u6e5b\u6c5f\u5e02\u6587\u4fdd\u8d44\u6599]
PASS test_specific_cues[14-H02-\u6d77\u8fb9\u8857\uff08\u4eca\u6c11\u4e3b\u8def\uff0c\u5357\u534e\u9152\u5e97\uff09]
PASS test_specific_cues[1-H09-\u95e8\u724c\u53f7\uff1a\u4e00\u767e\u4e8c\u5341\u53f7]
PASS test_specific_cues[16-DATA-\u3000 ]
PASS test_allowed_caption[\u56db\u53f7\u53e4\u7801\u5934]
PASS test_allowed_caption[\u53c2\u7167\u4e94\u53f7\u7801\u5934\u5b9e\u6d4b]
PASS test_allowed_caption[\u4eca\u5e7f\u4e1c\u6e5b\u6c5f]
PASS test_allowed_caption[\u4eca\u6e5b\u6c5f\u5730\u65b9\u57ce\u5efa\u5fd7]
PASS test_allowed_caption[\u5e7f\u5dde\u6e7e\u5546\u4f1a\u4f1a\u9986\uff081925 \u5e74\u843d\u6210\uff09]
```

</details>
