# T6 工程验收 · 广州湾 1932 云端渲染

**工程流程已实测，原画质 CPU 性能未达标。** 云端 CPU 已完成 S02、S07 的 1080p 实渲，以及连续 120 帧的分块演练。两张定格均超过 SPEC §16 的 120 秒目标。GitHub 实测 33 张三维画面中 30 张超时，最高为 S07 尾帧的 560.616 秒。按原画质规划需要 122 块，超过 60 块和 8 小时预算，默认门禁已拒绝该计划。T5 工程验收不代表最终画质通过。未启用付费 GPU、未渲染正式全片、未发布 Release，也未开始 T7。

[下载 S07 手机 MP4 · 5 秒 · 24 fps](https://raw.githubusercontent.com/chan8898/gzw-1932/8e33e0d8432d617d138fb2772578c8fab2e35283/previews/T6/S07.mp4) · [GitHub Actions 的 delivery 产物](https://github.com/chan8898/gzw-1932/actions/runs/49751029465/artifacts/16977248123) · [完整测试](https://github.com/chan8898/gzw-1932/blob/8e33e0d8432d617d138fb2772578c8fab2e35283/docs/T6_TESTS.txt) · [渲染记录](https://github.com/chan8898/gzw-1932/blob/8e33e0d8432d617d138fb2772578c8fab2e35283/docs/T6_RENDER.json) · [基准与估算](https://github.com/chan8898/gzw-1932/blob/8e33e0d8432d617d138fb2772578c8fab2e35283/docs/T6_PERFORMANCE.json)

[![S07 海边街向商会转身 · 连续 120 帧缩略动图](https://raw.githubusercontent.com/chan8898/gzw-1932/8e33e0d8432d617d138fb2772578c8fab2e35283/previews/T6/S07.gif)](https://raw.githubusercontent.com/chan8898/gzw-1932/8e33e0d8432d617d138fb2772578c8fab2e35283/previews/T6/S07.gif)

直接下载链接为 328,456 字节的 H.264 移动版。受 GitHub 响应类型影响，浏览器可能先下载再播放。动图保留 120 帧，按百分之一秒累计取整。Actions 产物需登录，保留 7 天。未新增 LFS 例外。

## 两张高质量实渲

**S02 · 霞飞大马路与比利时路，源帧 575**

[![S02 西营 1080p 64 spp](https://raw.githubusercontent.com/chan8898/gzw-1932/8e33e0d8432d617d138fb2772578c8fab2e35283/previews/T6/S02_64.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/8e33e0d8432d617d138fb2772578c8fab2e35283/previews/T6/S02_64.jpg)

**S07 · 海边街与广州湾商会，源帧 623**

[![S07 赤坎 1080p 64 spp](https://raw.githubusercontent.com/chan8898/gzw-1932/8e33e0d8432d617d138fb2772578c8fab2e35283/previews/T6/S07_64.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/8e33e0d8432d617d138fb2772578c8fab2e35283/previews/T6/S07_64.jpg)

Cycles CPU，4 vCPU，Blender 4.3.2 开发基线，1920×1080，最高 64 spp，自适应阈值 0.02。最大反弹 4，漫反射和光泽各 2，透射 4。持久数据与运动模糊开启，快门 0.5。使用 HDR、反照率和法线做外部 OIDN 2.5.1 CPU 降噪，AgX/sRGB 输出。上图是保留分辨率的 JPEG，未用合成图替代实渲。

| 镜头 | 单帧耗时 | Blender 峰值 | 子进程峰值 | 120 秒目标 |
|---|---:|---:|---:|---|
| S02 | 343.547 s | 1,059,584 KiB | 1,281,812 KiB | 超 223.547 s |
| S07 | 415.498 s | 1,303,288 KiB | 1,292,268 KiB | 超 295.498 s |

数据来自 Codex Cloud 的独立定格测试。该容器 CPU 配额为 4 核、内存上限 32 GiB，高于 SPEC 的 16 GB 参考机，未据此放宽原 8 GB 场景门槛。单帧计时含相机设置、渲染、降噪及保存，不含场景构建。峰值取进程最大驻留内存，两个峰值不必同时发生。两项之和也低于 8 GB，未据此推断全片所有帧均达标。按 CODEX_TASKS 另用 plan_render.py 测 S02 预览，第 0、288、575 帧耗时为 20.329、17.521、22.609 秒，平均 20.153 秒。

## 全片预算

[Actions 分镜计时](https://github.com/chan8898/gzw-1932/actions/runs/49749526491) 在公开仓库的标准 Ubuntu CPU 运行器上执行。11 个三维镜头各取首、中、尾按原始高质量参数实渲。S00、S99 为程序二维画面，各测三次。所有计时原始值及提交见性能记录，未代入 T5 稀疏帧耗时。

每镜头以三次平均值乘该镜头源帧数，累计 4992 帧，约 **465.695 运行器小时**，即 27941.7 分钟。按 20 路完全均衡并行的理论下限约 23.29 小时。净片为 4812 帧、24 fps、200.5 秒，溶接的两侧均须独立渲染。按原规格公开仓库标准 CPU 免费条件估算，额外计算费为 0，未计潜在存储和传输费用。私有仓库按实际套餐剩余额度和分钟费率另计。

本次基准从创建到结束共 3175 秒，13 个作业合计 11758 运行器秒，末个作业在创建后 1471 秒才开始。启动时差包含并发排队和矩阵调度，不全是绘制耗时。每镜头抽样三次，实际全程可能受视角、运行器负载和重试影响。

以下预算使用每镜头最慢样本，另预留每块 180 秒、每帧编码 0.5 秒。按每批最多 20 块分波估算，5 路列仅为敏感性对照。未包含排队、准备、三帧基准及汇总合成时间。降档按像素数和采样上限同比缩放，实际开销可能更高，低档仅为数学试算。

| 分辨率与最高采样 | 块数 | 最长块分钟 | 运行器小时 | 20 路小时 | 5 路小时 | 8 小时规划 |
|---|---:|---:|---:|---:|---:|---|
| 1920×1080 · 64 | 122 | 268.30 | 508.466 | 25.983 | 102.354 | 超过 60 块 |
| 1920×1080 · 48 | 94 | 268.00 | 381.648 | 21.06 | 78.419 | 超过 60 块 |
| 1920×1080 · 32 | 63 | 269.78 | 254.687 | 15.772 | 53.774 | 超过 60 块 |
| 1280×720 · 32 | 33 | 263.60 | 113.84 | 7.601 | 24.49 | 估算可行 |

| 镜头 | 首帧秒 | 中帧秒 | 尾帧秒 |
|---|---:|---:|---:|
| S00 | 0.137 | 0.104 | 0.103 |
| S01a | 98.586 | 96.905 | 98.604 |
| S01b | 162.269 | 172.183 | 186.112 |
| S02 | 377.308 | 344.377 | 457.003 |
| S03a | 312.334 | 315.140 | 331.124 |
| S03b | 443.494 | 410.656 | 504.075 |
| S03c | 301.739 | 275.818 | 231.202 |
| S04a | 176.542 | 199.966 | 174.177 |
| S04b | 253.968 | 257.359 | 264.185 |
| S05 | 519.156 | 511.912 | 521.398 |
| S06 | 362.574 | 424.590 | 348.846 |
| S07 | 517.605 | 548.880 | 560.616 |
| S99 | 0.105 | 0.092 | 0.086 |

**本轮未对正式画面降档。** 规划器默认拒绝超预算计划。仅在所有者授意勾选 allow_reduce 后才尝试批准的档位，不降低帧率。即使某个低档估算可行，也不能抵消 1080p 性能不达标。建议先审核 [T7 待办清单](https://github.com/chan8898/gzw-1932/blob/8e33e0d8432d617d138fb2772578c8fab2e35283/docs/T7_QUALITY_BACKLOG.md)，再决定生产预算。

## 实际分块和交付复验

- [PR #6](https://github.com/chan8898/gzw-1932/pull/6) 门禁核实审核头 156b85090671f9ab61c39d3b20dfe508c6ab20d3，合并为 [9e3dd94](https://github.com/chan8898/gzw-1932/commit/9e3dd9466dfb75e9e8e46e2c343d4f9fe34e5aab)，树一致。PR #7 独立分支 codex/t6-farm。249 个既有受保护文件与合并基线一致，包括 SPEC、研究、数据、历次证据及 T5 的两个 LFS 指针。
- [GitHub 动态矩阵演练](https://github.com/chan8898/gzw-1932/actions/runs/49751029465) 仅对本 PR 使用一次性触发。prepare、measure、plan、两个并行 render 作业、assemble 通过，Release 跳过。正式工作流只允许手动运行。演练分块为 S07 的 [192,252)、[252,312)，起点计入，终点不计。运行器间交付用 Actions Artifacts。托管产物的直接下载跳转受云端网络限制，另在 [独立校验作业](https://github.com/chan8898/gzw-1932/actions/runs/49758642936) 重下交付包，校验 SHA-256、时间戳和完整解码，确认 120 个不同视频帧。解压后的 MP4 共 1,666,015 字节，与 Codex Cloud 独立合成的原版 SHA-256 一致。演练从创建至完成共 1381 秒，含排队和准备。已移除一次性入口，正式版本增加发布清单复核。
- Codex Cloud 独立运行同区间。采用 smoke 参数 320×180、4 spp，连续 5 秒逐帧实渲，120 张源图总计 242.028 秒。解码 MP4 的 120 帧摘要也各不相同。移动版只作 OIDN 降噪与编码压缩，未删帧、抽帧或补帧。此短片检验时序和交付，不能据此判定最终画质。
- 计划绑定提交、分区 manifest、镜头区间和采样档位。每个任务重建区域再比对，准确读取每个输入。校验中间片的 SHA-256、尺寸、像素格式、解码帧数和每帧 PTS。校验后才删临时 PNG。失败作业内重试一次，缓存有效源帧供单块恢复。运行器硬中断或缓存丢失时可能需要重渲该块。
- 正式合成只消费完整分块，拒绝错误、缺失、重复或乱序源帧。二维地图与标题按时码生成。T5 的抽样持帧入口保持独立。灰阶、试色、字幕及 H.264 另以 48 帧测试输入实编码复验。另用像素标记复核 4992 个输入序号逐一消费，得到 4812 个时码和 13 张测试联系表。离线复验发布包的 4 部影片、13 份联系表、字幕、报告和计划清单，缺失、空文件、篡改和非正式输入均拒绝。未执行正式全片合成和发布，未实测付费 GPU。1941 为后续 T8 独立附录，现阶段请求该输入会终止。
- [CI 实测](https://github.com/chan8898/gzw-1932/actions/runs/49758642754) 运行 1 分 43 秒，未计排队时间。早期 PR 更新曾按并发策略取消被替代的 CI。GitHub 提示部分 v4 动作从 Node 20 切换到 Node 24 执行，本次未因此失败。检查包括环境、pytest、历史校验、三区构建、各镜头 smoke、三维证据图和产物上传。全量回归另在 Cloud 运行。
- Python 580 项通过，原 509 项及 T6 新增 71 项，零失败零跳过。反例包括漏帧、损坏、重复、错序、错误 manifest、伪造单帧信息、残缺断点、过期计划、超时、编码失败、未经批准的 GPU、全片和发布。H01–H20 数据校验、Blender 全量几何、T4 D、S02/S03c/S07 构图和 T5 运动测试通过。未修改原阈值。

| 区域 | 三角面 | 构建秒 | 构建峰值 KiB | 重复构建与重载 |
|---|---:|---:|---:|---|
| 西营 | 6,079,774 | 9.345 | 415,980 | 与 T5 一致 |
| 西赤路 | 1,347,754 | 1.566 | 304,640 | 与 T5 一致 |
| 赤坎 | 1,475,840 | 12.221 | 505,740 | 与 T5 一致 |

## 手机图集

以下为 960×540、16 spp 三帧预览和同机位形制图。左至右为首、中、尾帧。绿色 A 有直接依据，黄色 B 有间接依据，橙色 C 为类比推定，红色线框 U 为待核或工程估算。形制不代表位置已证实。

### S02 · 霞飞大马路与比利时路 · V04，外墙色彩及街景调度仍为估算

[![S02 首中尾](https://raw.githubusercontent.com/chan8898/gzw-1932/8e33e0d8432d617d138fb2772578c8fab2e35283/previews/T6/S02_sheet.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/8e33e0d8432d617d138fb2772578c8fab2e35283/previews/T6/S02_sheet.jpg)

[![S02 形制等级](https://raw.githubusercontent.com/chan8898/gzw-1932/8e33e0d8432d617d138fb2772578c8fab2e35283/previews/T6/S02_evidence.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/8e33e0d8432d617d138fb2772578c8fab2e35283/previews/T6/S02_evidence.jpg)

[![S02 对照位缺图](https://raw.githubusercontent.com/chan8898/gzw-1932/8e33e0d8432d617d138fb2772578c8fab2e35283/previews/T6/ref_S02_vs_SP02.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/8e33e0d8432d617d138fb2772578c8fab2e35283/previews/T6/ref_S02_vs_SP02.jpg)

### S07 · 海边街与商会 · V10，方案 D 坐标及巷道连接保持 U 级

[![S07 首中尾](https://raw.githubusercontent.com/chan8898/gzw-1932/8e33e0d8432d617d138fb2772578c8fab2e35283/previews/T6/S07_sheet.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/8e33e0d8432d617d138fb2772578c8fab2e35283/previews/T6/S07_sheet.jpg)

[![S07 形制等级](https://raw.githubusercontent.com/chan8898/gzw-1932/8e33e0d8432d617d138fb2772578c8fab2e35283/previews/T6/S07_evidence.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/8e33e0d8432d617d138fb2772578c8fab2e35283/previews/T6/S07_evidence.jpg)

[![S07 对照位缺图](https://raw.githubusercontent.com/chan8898/gzw-1932/8e33e0d8432d617d138fb2772578c8fab2e35283/previews/T6/ref_S07_vs_SP04.jpg)](https://raw.githubusercontent.com/chan8898/gzw-1932/8e33e0d8432d617d138fb2772578c8fab2e35283/previews/T6/ref_S07_vs_SP04.jpg)

五份可选参考图缺失，未完成地图配准。S07 钟盘仍属附加指标。所有者批准的 D 仍为推测性复原。原始生产规格和画质标准未改。操作说明见 [README](https://github.com/chan8898/gzw-1932/blob/8e33e0d8432d617d138fb2772578c8fab2e35283/README.md)，工程默认值见 [NOTES](https://github.com/chan8898/gzw-1932/blob/8e33e0d8432d617d138fb2772578c8fab2e35283/NOTES.md)。

**停止点**　PR #7 保持开放，等候所有者复审。未合并，未启动 T7 或正式制作。
