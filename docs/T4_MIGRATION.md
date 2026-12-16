# T4 正式迁移验收 · 赤坎 D

**正式构建和发布门禁通过。S06→S07 的 18 帧溶接有明显重影，提请所有者审片。** 采用已批准的推测性复原 D。原 C、A、D 试验保留原文。未合并、未启动 T5、未进行正式生产渲染。

[所有者裁决及规格修订](T4_OWNER_DECISION.md) · [完整测试记录](T4M_TESTS.txt) · [84 栋实测](T4M_LOTS.csv) · [渲染与逐帧诊断](T4M_RENDER.json) · [全片时码和 17 条字幕](T4D_TIMING.json) · [原始试验图集](T4_ACCEPTANCE.md)

## 先看 S06 → S07

[![四号古码头走向海边街，连续 30 帧](https://raw.githubusercontent.com/chan8898/gzw-1932/7dc9e8c54215a0c5d7603860707d9afd5ed50be8/previews/T4M/M_Dissolve.gif)](https://raw.githubusercontent.com/chan8898/gzw-1932/7dc9e8c54215a0c5d7603860707d9afd5ed50be8/previews/T4M/M_Dissolve.gif)

四号古码头走向海边街，连续 30 帧。

[播放或下载 H.264 原帧率预览 · 320×180，无声](https://raw.githubusercontent.com/chan8898/gzw-1932/7dc9e8c54215a0c5d7603860707d9afd5ed50be8/previews/T4M/M_Dissolve.mp4)

连续 1.25 秒，24 fps。全局帧 3894–3923，前后各 6 帧。中间 3900–3917 共 18 帧，取 S06 第 942–959 帧和 S07 第 0–17 帧逐对溶接。零基帧号。GIF 按百分之一秒分配帧时长，精确节奏看 MP4。循环末尾回到起点的跳切位于样片之外。

[![全局 3908 帧，上为 S06 第 950 帧，中为混合结果，下为 S07 第 8 帧](https://raw.githubusercontent.com/chan8898/gzw-1932/7dc9e8c54215a0c5d7603860707d9afd5ed50be8/previews/T4M/M_Pair.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/7dc9e8c54215a0c5d7603860707d9afd5ed50be8/previews/T4M/M_Pair.jpg)

全局 3908 帧，上为 S06 第 950 帧，中为混合结果，下为 S07 第 8 帧。

**画面判断**　两侧柱廊、左侧檐线及远处路面在溶接中段上下分离。没有漏帧、倒序或单帧硬切，仍能看到取景向上跳变、街面向下移动。两条路径理论端点均为 (−2, 0, 1.6)，但溶接同时取样的机位相距 0.56250–1.135955 m。镜头同朝向、同为 28 mm，垂直移轴由 0 变成 0.20。18 对源图中央区域的最佳垂直匹配均为下移 64 px，约占画高 35.6%。这是主要的重影来源。

S06 图像取 X [96,224)、Y [20,100)，灰度高斯半径 1.5 px，在 S07 搜索向下 0–80 px 的最低平均绝对差。未对齐时为 23.394–26.938，匹配后为 6.512–9.47，范围按 0–255 计。位移仅用于测量。预览从 AgX 输出解码 sRGB 后线性混合，S07 权重依次为 1/19 至 18/19，再编码 sRGB，未配准、补帧或重投影。此为低采样审片，未验证正式合成。建议单独审核是否允许后续渐变移轴，本次保持已批准的时码与相机参数。

[![18 帧溶接全表，从左到右逐行阅读](https://raw.githubusercontent.com/chan8898/gzw-1932/7dc9e8c54215a0c5d7603860707d9afd5ed50be8/previews/T4M/M_Overlap.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/7dc9e8c54215a0c5d7603860707d9afd5ed50be8/previews/T4M/M_Overlap.jpg)

18 帧溶接全表，从左到右逐行阅读。

## 正式入口与放行结果

[构建与复验脚本](../scripts/t4_release.sh) 使用正常 build_scene.py 构建三区，无试验开关。运行提交为 `c912fb41d7dbc018a3fe01de5ed2b7f0d5e82838`。独立几何门禁及全量脚本实际退出码均为 **0**。

|复验项|实测|
|---|---|
|环境、数据|Blender CLI / bpy 4.3.2，Cycles CPU。H01–H20 通过，110 条来源，61 条对象或组。五张可选参考图仍缺失|
|Python|原 435 项及新增 30 项，共 465 项通过，失败、错误、跳过均为 0。原镜头与字幕以未修改副本继续对照 SPEC，现行全表逐项对照批准版本|
|84 栋铺屋|44 西、40 东，进深全为 12.00 m，面宽 4.22500–4.76666 m。实测 CSV 与已审 D 相同。最小楼间距约 0.20 m，檐至道路或明渠最小 0.15 m，东侧后檐离坎至少 2.47161 m|
|200 m 大通街|401 个断面，宽 3.39344–4.59961 m。无越段、跨坎、缺栋或隐藏，三段红墙共 8.895 m|
|巷道和古码头|六直四支共 14 段连续铺面，每段 891 个落地探针，另有 42,588 次上方净空检查。十处干阶逐处 1,331 条踏面射线，通至 R06，2.10 m 范围无受阻样本。P04、P05 均为 20.5 × 2.35 m、落差 5 m、36 级|
|旧投影|原 C 复测 84 行一致，旧命令拒绝 40 栋，含 14 处投影冲突。对正式 D 独立执行旧命令仍精确拒绝 4 栋，两次负测均核对退出码 1 和错误原因|
|新门禁|只接受 SH.1.02→pier_U0、SH.1.09→pier_U2、SH.1.12→pier_U3、SH.1.37→pier_U6。实体连通、尺寸、净空另行强制通过|
|反例|实测拒绝删支巷、断接、抽空地面、井堵通道、同栋跨坎与越段、假评级、C 或隔离试件冒充正式 D。另测缩深、面宽越限、隐藏、删码头、5 mm 楼缝、换号、附加冲突、字幕错位及溶接缺帧等|
|镜头和字幕|13 镜头、17 条字幕逐条核对文本、相对时间、全局帧及重叠。S06 两条全局 137.25–147.25、149.25–161.25 秒。净 200.5 秒，共 4,812 帧|
|动态|S05、S06、S07 分别检查 576、960、624 帧，均零穿墙。相机近裁剪包围球静态最小余量约 1.397、0.888、0.665 m。S05 八人、S07 十二人，逐帧避让，黄包车 1,248 个轮速区间|
|早期成果|S02 外部遮挡 19%，钟盘 5/5，S03c 双尖塔同时命中。西营地标、角色、舟车、植被、潮位、材质和原反例全量复跑。旧 34 份 docs 文件及 133 项预览、史料索引和历史禁项文件逐字节相同|

### 三区复建与保存重载

|区域|对象|三角面|标准入口耗时|峰值 RSS，KiB|
|---|---:|---:|---:|---:|
|西营|1,685|6,044,982|9.843 s|398,932|
|西赤路|20|7,646|0.777 s|261,788|
|赤坎|2,520|1,475,840|19.157 s|506,488|

各区标准构建、独立复建、保存重载及再次生成的 manifest 完全相同。西营与西赤路的对象记录同迁移前一致，整区哈希随镜头表更新。赤坎与 D 试件的 ID、几何、动画、阵列、材质、三角面及骨架逐项一致。试件与正式文件保存姿态不同，476 处矩阵差异仅涉及按镜头布置的对象和摄影机。正式摘要按表格顺序排列。

```text
cc8feaa9eed1566945d1b4fbcfcce68e5005f2ae8b1b702136e0bd69fbe818e6
066cf3a161391bf1e7d7bfc30059a0612566ab9545879158196a4bdfc7cc2ee1
37c2a6e4ba18779498e0cf97829dc11f8cefc4b2a8941c97550ba963626f2217
```

## 手机审片 · 由正式赤坎文件渲染

每组上图为灰度材质，下图为形制证据图，随后为首、中、尾帧。**绿 A** 有直接依据，**黄 B** 间接支持，**橙 C** 类比推定，**红色线框 U** 未知或工程估算。色彩仅表示形制，位置等级单列。回归中发现 178 个人物部件共享网格导致串色，已隔离跨级材质并重渲全部源帧。修复前后仅 S05 证据帧的 PNG 哈希发生变化。另修正旧上阶地采样点及世界坐标射线转换，道路标高独立核验。

### S05 · 大通街

R05、E17、B09、V09。铺屋精确位置、人物走位与六巷分配为 U。第 575 帧 P04 中心 X 约 0.50，25/25 视线畅通，末 18 帧与 S06 起始 18 帧同位置，采用直切。

[![S05 第 192 帧，街心、铺屋和明渠](https://raw.githubusercontent.com/chan8898/gzw-1932/7dc9e8c54215a0c5d7603860707d9afd5ed50be8/previews/T4M/M_S05.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/7dc9e8c54215a0c5d7603860707d9afd5ed50be8/previews/T4M/M_S05.jpg)

S05 第 192 帧，街心、铺屋和明渠。

[![S05 第 0、288、575 帧](https://raw.githubusercontent.com/chan8898/gzw-1932/7dc9e8c54215a0c5d7603860707d9afd5ed50be8/previews/T4M/M_S05_keys.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/7dc9e8c54215a0c5d7603860707d9afd5ed50be8/previews/T4M/M_S05_keys.jpg)

S05 第 0、288、575 帧。

### S06 · 四号古码头

V08、E14。P04 尺度参考 P05，踏面磨损及沿线墙体细节属估算。镜长 40 秒，零基全局区间 [2958,3918)。

[![S06 第 624 帧，下阶与古榕](https://raw.githubusercontent.com/chan8898/gzw-1932/7dc9e8c54215a0c5d7603860707d9afd5ed50be8/previews/T4M/M_S06.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/7dc9e8c54215a0c5d7603860707d9afd5ed50be8/previews/T4M/M_S06.jpg)

S06 第 624 帧，下阶与古榕。

[![S06 第 0、480、959 帧](https://raw.githubusercontent.com/chan8898/gzw-1932/7dc9e8c54215a0c5d7603860707d9afd5ed50be8/previews/T4M/M_S06_keys.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/7dc9e8c54215a0c5d7603860707d9afd5ed50be8/previews/T4M/M_S06_keys.jpg)

S06 第 0、480、959 帧。

### S07 · 海边街与商会会馆

V10、E13–E15。沿用此前审定的实际机位 (10.2, −2.65) 和 28 mm，保留原文字中的 (9, −1) 和 32 mm 作对照。会馆中心 X 0.66735，钟亭顶最小留白 14.63%，巷口中心 X 0.22566。312 帧定格最少 139/200 畅通，末帧 198/200。**钟盘不可读**，四面各 0/5 命中。此附加指标独立记录。建筑定位和街景人群仍有不确定性。

[![S07 第 623 帧，商会与巷口](https://raw.githubusercontent.com/chan8898/gzw-1932/7dc9e8c54215a0c5d7603860707d9afd5ed50be8/previews/T4M/M_S07.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/7dc9e8c54215a0c5d7603860707d9afd5ed50be8/previews/T4M/M_S07.jpg)

S07 第 623 帧，商会与巷口。

[![S07 第 0、312、623 帧](https://raw.githubusercontent.com/chan8898/gzw-1932/7dc9e8c54215a0c5d7603860707d9afd5ed50be8/previews/T4M/M_S07_keys.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/7dc9e8c54215a0c5d7603860707d9afd5ed50be8/previews/T4M/M_S07_keys.jpg)

S07 第 0、312、623 帧。

## 复验方式与停止点

Codex Cloud 中执行下列命令。渲染源提交 `99679a09a1f534948bcfd04d51ef26eaaa2db440`，与发布复验使用相同构建代码和赤坎 manifest。55 张 320×180、4 spp 的 smoke 和 6 张 960×540、16 spp、OIDN 的 preview。种子 1932，原帧耗时合计 384.285 秒，渲染进程峰值 1260596 KiB。所有图版和短片单文件均不超过 400,000 字节。未使用概念图。

```bash
set -eo pipefail
source scripts/runtime.sh
bash scripts/t4_release.sh
blender -b build/chikan_1932.blend -t 4 --python-exit-code 1 -P scripts/t4_migration_frames.py | tee out/T4M/render.log
python scripts/t4_migration_gallery.py
```

历史定位缺乏可靠控制点，保留 U 级估算。正式生产性能、溶接视觉取舍与最终合并仍待审。工作停在 PR #5。
