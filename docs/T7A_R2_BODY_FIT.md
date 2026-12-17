# S05 第 288 帧前置检查 · 人体输入与驱动

2026-12-17，续点 [966a04f](https://github.com/chan8898/gzw-1932/commit/966a04f37b2a9dd20bc5e74d11494a7b7a970505)，本次代码 [e21c84b](https://github.com/chan8898/gzw-1932/commit/e21c84bfc8ce0d128782ada353ac8e4f374010bf)。仅限 P1 人体技术适配。**街景仍为 BLOCKED_INPUT。第 288 帧只求值、未渲染。** 没有新画面可供人工审片。

[逐文件许可和摘要](T7A_R2_BODY_LOCK.json) · [逐人逐姿态记录](T7A_R2_BODY_POSES.json) · [实测日志](T7A_R2_BODY_TESTS.txt) · [独立 GitHub 运行器](https://github.com/chan8898/gzw-1932/actions/runs/50001558778) · [原 CI](https://github.com/chan8898/gzw-1932/actions/runs/50001558514)

## 输入与网络核查

云端实例网络为 restricted，package_managers 预设生效，当前自定义域名为 0。环境设置草稿第 5 版保留九个域名，当前运行版本与最近发布版本相同，均没有应用这九项。两次复核三家许可页、五个 Commons 原图入口、Poly Haven 与 ambientCG 材质目录及 Poly Haven 下载主机，代理 CONNECT 403，未抵达原站。没有改写域名、使用镜像或转发下载。五图与 S-P08 沿用[原缺口记录](T7A_R2_ASSET_PROVENANCE.md)，不提升证据等级。

在现行网络策略允许的 GitHub 上找到 MakeHuman 团队**直接发布**的[固定源版本](https://github.com/makehumancommunity/makehuman/tree/a8bc2d54ff0ac92e78ff71431b1023eda42bf482)。只读取五个数据或文本文件，不运行外部程序或插件。原件大小、Git blob ID 和 SHA-256 都已核实。另对两份许可、三份输入及派生缓存逐个翻转一位，六次均拒绝。空缓存离线复建也已拒绝。

- [OBJ 文件头](https://github.com/makehumancommunity/makehuman/blob/a8bc2d54ff0ac92e78ff71431b1023eda42bf482/makehuman/data/3dobjs/base.obj)注明 2020 年 9 月以 CC0 发布。随附骨架和权重 JSON 的 license 字段均为 CC0，版本均为 110。
- [项目许可 C 节](https://github.com/makehumancommunity/makehuman/blob/a8bc2d54ff0ac92e78ff71431b1023eda42bf482/LICENSE.md)和[完整 CC0 1.0 声明](https://github.com/makehumancommunity/makehuman/blob/a8bc2d54ff0ac92e78ff71431b1023eda42bf482/LICENSE.ASSETS.md)允许使用、修改和再分发这些数据。记录 Data Collection AB、Joel Palmius、Jonas Hauquier 的作者信息。未引入应用源码、第三方服装、肖像或商标。不得将此结论延伸到其他内容。
- 人体输入锁 SHA-256 为 `fda589bde8ecd01bb400eee1eec13bcdcbfc91df04f5fd6c5c3a8ff47568b290`。它只覆盖本轮隔离件。整街原申请锁及原失败记录保持冻结。整街没有外部资产绑定，原准入脚本仍退出 2。不能借人体输入已取得把整街锁标记为通过。

## 真实几何测试

从 OBJ 的 body 组取出 13,380 个顶点、13,378 个面，保留逐面角 UV，剔除辅助笼和关节标记。根据原骨架关节中心映射至 StreetRig 的 13 个控制通道，依据实际权重归一化。源空间按 Y 向上、正 Z 为前，转换到米制、Z 向上、正 Y 为前。按 1.665 m 参考身高归一化，复用八人的获批比例和动作控制器，身高约 1.577–1.645 m。微观体型、前臂旋转 0.55 rad 与髋部 0.195 m 过渡带均为可回滚的 U 级工程适配。

将原赤坎文件重载、重算 manifest 后，清空临时内存场景，只复制 S05.actor0 至 S05.actor7 控制器。没有替换或遮盖街景旧人物，没有保存回原文件。逐人绑定真实网格，取 0–79 帧和 288 帧共 648 个姿态。检查权重总和、求值变形、三维顶点哈希、局部支撑平面和不共享顶点的面之间的 BVH 自交。另去掉一人的变形修改器，确认求值恢复到静止网格，能区分实际变形与仅挂名。

|版本|静止自交面对数|有自交的姿态|单姿态最多面对|第 288 帧受影响人数|
|---|---:|---:|---:|---:|
|初次关节映射|80|526 / 648|116|6 / 8|
|前臂旋转及腕部适配|0|412 / 648|6|6 / 8|
|髋部权重平滑复验|0|0 / 648|0|0 / 8|

前两轮为诊断探针，虽脚本完成，几何结果判失败。原始记录保留在逐姿态文件的 initial、forearm 两组。第三轮加入非零退出断言。最终网格的派生 SHA-256 为 `3915c13a01e304e0a09f12f5b32f90aa99b30d24018187f460061d00cc5dbf53`。最终第 288 帧保存重载后八人顶点摘要逐一相同。姿态最低点相对骨架局部零面的最大绝对偏差 0.14 mm。此值没有测量鞋底与石板之间的距离。

**未覆盖**　同顶点邻接面翻折、亚帧自交、衣物和鞋帽、人与人或街景相交、动作自然度均需后续验证。八人使用同一技术母体，此阶段没有完成独立外观、轮廓、衣着与受力差异。网格未用于整街，不产生 G1 投影覆盖率、G2 着色贡献或 G3 实渲结论。历史身份未设定，未修改原运动路径、原相机或 D 坐标。

## 独立复建与范围

在云端单独导出 e21c84b，以全空资产目录取得固定文件，并从原 D 入口重建。两份 .blend 文件的二进制哈希不同，原赤坎 manifest 都为 `91d87e552bcd909fa8f20dbc275dda811eff5d76773a02955bc9ea6c3939da65`。本机两次重建的全部 648 个姿态、顶点摘要及适配结果逐项一致。另在公开仓库的标准 ubuntu-latest CPU 运行器进行一次清洁复建，GitHub API 确认获取、重建、姿态、重载检查及上传步骤成功。

[临时指标包](https://github.com/chan8898/gzw-1932/actions/runs/50001558778/artifacts/17091461975)需登录。GitHub 报告 26,655 字节，2026-12-24 07:33:48 UTC 到期，摘要 `ca847e31b6bcd9bd3a2bf23fd7f0dabefe3bba86ae2abcbec0a742884cff3a62`。云端两次下载被拒绝，未独立比对远端指标包。本报告链接的逐姿态文件来自 Codex Cloud 测试，包含两次失败与两次成功记录。没有 MP4 或实机播放结论。

复建命令在受准许的云端 setup 环境执行，要求工程预装的 Blender 4.3.2、Python 与 NumPy。无网络时去掉首行的 --fetch，仅接受同一锁的已核缓存。

```bash
python scripts/t7a_r2_body_setup.py --fetch
blender -b --factory-startup --disable-autoexec -t 4 --python-exit-code 1 -P scripts/build_scene.py -- --region chikan --year 1932 --out build/chikan_1932.blend
blender -b --factory-startup --disable-autoexec -t 4 --python-exit-code 1 -P scripts/t7a_r2_body_probe.py
```

## 剩余阻断

1. 环境设置需要审核、保存并发布受限网络草稿，应用到当前会话后重测。草稿中已有 polyhaven.com、api.polyhaven.com、dl.polyhaven.org、ambientcg.com、docs.ambientcg.com、static.makehumancommunity.org、www.makehumancommunity.org、commons.wikimedia.org、upload.wikimedia.org。未改动软件包预设，不需要付费 GPU 或访问凭据。
2. 也可直接上传合法免费、允许修改与公开再分发的青石、青砖、红砖、灰泥、木、织物和灰瓦实拍或扫描 PBR 原包。请附官方单品页、作者、版本、许可原文、覆盖的实物尺寸与法线方向。需要颜色、粗糙度和法线，按需高度。无需重复上传人体。五份历史对照图仅供核对，不可替代 PBR。
3. 恢复后逐件审查、锁定并制作试件。全部满足后再按原 1920×1080、Cycles CPU、64 spp、自适应、OIDN、运动模糊和固定光学条件交第 288 帧，先静帧人工确认。未取得该确认不进入其他验收帧或动态渲染。
