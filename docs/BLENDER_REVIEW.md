# Blender 开发与 CPU 预览基线及生产修订案

**所有者已批准 Blender 4.3.2 作为开发与 CPU 预览基线。正式生产基线尚未获批。** 此授权不包括正式视频、GPU 渲染或生产工作流。4.2 LTS 安装保持暂停。 SPEC §3、CODEX_TASKS 准备段与原 scripts/install_deps.sh 指向 4.2 LTS。云端没有 sudo，预装版是 Debian 13 amd64 的 4.3.2+dfsg-2。4.3.2 不属于 LTS。T0 没有运行 4.2 安装器，也没有更改生产规格、原安装器或研究报告。

## 验证证据

T0 自检使用 /usr/bin/blender 的命令行与后台进程，两者均报 4.3.2。Blender 内部使用 Python 3.13.5，可导入 yaml、jsonschema、numpy。外部 Python 3.12 的依赖在 tools/requirements-linux-py312.lock 按包及 SHA-256 锁定。tools/toolchain.env 登记了构建、镜像与摘要。自检核对实际二进制和 CPU 设备。

以下为本次 T0 之前在同一云端保存的独立校准场景复验结果。T0 仅复核既有证据，没有创建城市场景或渲染视频。测试包含程序化实体拱段、材质、关键帧插值、两次构建及新进程重载。每份清单为 15 个网格的 3 帧数据。校准不代表史实、项目场景或最终画质通过。

~~~text
Codex Cloud
VERIFIED build 45 6b81cabb2d768ad29dea0d7b66b8177ae8cf453f28ba14bb5384914bf8a80683
VERIFIED repeat 45 6b81cabb2d768ad29dea0d7b66b8177ae8cf453f28ba14bb5384914bf8a80683
VERIFIED reload 45 6b81cabb2d768ad29dea0d7b66b8177ae8cf453f28ba14bb5384914bf8a80683
VERIFIED export 45 6b81cabb2d768ad29dea0d7b66b8177ae8cf453f28ba14bb5384914bf8a80683
  device=CPU, version=2.5.1, msec=7.16609
清单 SHA-256 6b81cabb2d768ad29dea0d7b66b8177ae8cf453f28ba14bb5384914bf8a80683
Codex Cloud 内的 Debian CI 容器
VERIFIED build 45 6b81cabb2d768ad29dea0d7b66b8177ae8cf453f28ba14bb5384914bf8a80683
VERIFIED repeat 45 6b81cabb2d768ad29dea0d7b66b8177ae8cf453f28ba14bb5384914bf8a80683
VERIFIED reload 45 6b81cabb2d768ad29dea0d7b66b8177ae8cf453f28ba14bb5384914bf8a80683
VERIFIED export 45 6b81cabb2d768ad29dea0d7b66b8177ae8cf453f28ba14bb5384914bf8a80683
  device=CPU, version=2.5.1, msec=3.78518
清单 SHA-256 6b81cabb2d768ad29dea0d7b66b8177ae8cf453f28ba14bb5384914bf8a80683
同机重载首帧最大 RGB 差 0.0
上述两次指定运行最大 RGB 差 after.png 0.0
上述两次指定运行最大 RGB 差 preview.png 0.0
Failed to denoise, build has no OpenImageDenoise support
~~~

另两次独立预览曾有 32 个通道值相差 1/255。确定性仍要求同提交的项目 manifest 完全一致。原生 OIDN 明确失败。外部 Intel OIDN 2.5.1 用 960×540、16 spp 的线性 EXR、反照率及法线，在 CPU 上按 RT high 降噪，再由 Blender 以 AgX/sRGB 输出 PNG。仅验证了不透明测试场景，没有证明与内建降噪等价。

## 生产切换建议（未获批准）

1. SPEC §3 与执行手册统一为精确版本 4.3.2、已登记的 CPU 构建、独立 OIDN 2.5.1。先查预装包和实际 bpy，拒绝自动漂移到未知补丁版本。新构建及安全更新须重新核准摘要、兼容性与质量。
2. 本 PR 提供平行入口 scripts/install_cpu_trial.sh、runtime.sh 和 doctor.sh。批准正式切换后再整合原安装器。云端免 sudo，CI 使用固定镜像与签名软件包，所有下载保留 TLS、签名及摘要校验。可选参考图限人工比对。
3. SPEC §12 维持原分辨率、帧率、采样数、降噪和编码要求。preview 和 final 在色彩转换前必须完成线性 HDR 降噪。通道缺失、输出无效或降噪失败即停止。真实场景还须验证透明度、预乘、雾效合成、运动模糊、高光与相邻帧闪烁。
4. SPEC §13、§18 及 T6 的 ci.yml、render.yml 共享同一工具链清单。PR 检查保留原 30 分钟上限。plan、render、assemble 记录并比对提交、镜像、构建、设备、依赖、参数、种子和场景哈希。缓存按上述身份隔离，计入 EXR、降噪和合成成本，拒绝跨版本续传。GPU 版本仍须单独验证 OptiX 与 CUDA。此次没有部署或触发生产工作流。
5. 在真实 S02、S03c、S07、项目全套测试及托管 Actions 通过并获所有者批准前不切换生产。回退时恢复原获批工具链，从源数据重建，拒绝让旧版直接复用新版 .blend 或分块。H01–H20、证据分级、构图、性能和画质阈值不变。
