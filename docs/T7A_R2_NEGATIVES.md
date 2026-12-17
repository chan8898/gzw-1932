# 现场复测补录 · 仅 288

附录原 83+36 项留在下表，表中 P1 的网络和输入缺口已由本次逐项复测更新。见[现场日志](T7A_R2_STILL_TESTS.txt)、[原版测试](T7A_R2_TESTS.txt)与[输入恢复](T7A_R2_REBUILD_TESTS.txt)。未发生的视频、挑战和签认分支仍只能做负面夹具检查。

|编号|实物或操作|实测边界|
|---|---|---|
|B02–06、A 组|HTTP 200 的来源及原件，空缓存重取。复制真实缓存，每个数据文件单独删去、翻转首字节和改为指向原件的软链接，再分别替换两种许可、删除人体派生物|81+2+1 次拒绝，离线重建派生物，恢复锁通过。三项操作均仅在临时副本中执行|
|B07–09|已确认三类摄影方向。跨八类表面和人体绑定逐一核验，不能只登记一项|实际单品与节点链见有效锁和使用表，方向确认不计画质签认|
|B10–16|拿掉石板底色连线、禁用法线、把图层降至千分之一。覆盖率边界保留原夹具，实际类别缺失另测|逐一拒绝。灰泥在主帧投影为零，未代入 100%|
|B17–19|actor7 改回旧靛蓝衫、隐藏、移走骨架目标或禁用渲染变形器|四次真实场景突变均拒绝，保留原场景|
|B20–22|遮罩改类、无对照、错误类名或零贡献。按实际图片和记录复测|拒绝。术语中的可见面积为像素等效量，未用对象计数替代|
|B23–24|用局部辅助视角替代主图，或替换来源、参数、有效摘要|拒绝。真实性还要靠原始渲染、独立复建及人工检查，不能识别任意伪造者|
|B25–29|首次原图发现领口残片、裤腿规律褶皱，局部与主图返工留证|原图退回。评分与否决项人工复核，未提前运行动态|
|B30–36|不完整样本、挑战、签认、生产及不适用|无序列、无挑战、无签认，不宣称通过。旧 SHA 和改机位拒绝。生产授权只做 dry-run|
|旧版几何与性能|隐藏一栋、切换单帧、断开 PBR 法线，保留既有 120 秒预算|负例回归。实测超时单列为性能 FAIL，不能豁免|

可在云端执行 `python scripts/t7a_r2_cache_tests.py`、`blender -b build/chikan_1932.blend --disable-autoexec -t 4 --python-exit-code 1 -P scripts/t7a_r2_binding_tests.py` 和 `python scripts/t7a_r2_records.py` 复查。后两项需对应渲染任务与归档。

---

## 早期记录，保留当时状态

# 119 项反例与正例现场状态

对应 V3.0 附录 83 项与 V3.1 补充 36 项。左侧预期按附件登记，未复制其合成结果。编号按反例表命名，V01–V07 与审片单的否决编号分别使用。

**范围**　[实跑日志](T7A_R2_TESTS.txt)包含原基线实检、首次错误、修复后 `python -m pytest -vv tests/test_t7a_r2.py` 与全量回归。表中“夹具”仅表示隔离代码检查通过，权限用 dry-run，资产用无效用的临时字节，视频用记录字段，评分用输入边界。不得将测试成功理解为真实影像、许可、独立复建或签认。凡需 R2 真资产、渲染、视频或所有者签认的部分均 BLOCKED，未测试。实际 [R1 旧图](../previews/T7A/S05_detail.jpg)与新证据分开。

E03 按 V3.0 正文和原门槛从严，8 GiB 大于 8,000,000,000 B，现场拒绝；另测 8,000,000,000 B 与 2000 万三角边界。E09/E10 仅判定计时子条件。Q03/Q07 只允许提交人工复核。T04 仅模拟未来另有授权。所有夹具方法见 [测试源](../tests/test_t7a_r2.py)，真实申请锁的非零退出见[输入记录](T7A_R2_REBUILD_TESTS.txt)。

|编号|前置或变异|附件预期|现场实测或阻断|
|---|---|---|---|
|P01|正常完整交付但无所有者签认|OWNER_PENDING|BLOCKED · 缺候选或实际审查证据|
|P02|PR已关闭|BLOCKED/PRE|夹具 PASS test_preflight|
|P03|PR非草稿|BLOCKED/PRE|夹具 PASS test_preflight|
|P04|PR HEAD发生变化|BLOCKED/PRE|夹具 PASS test_preflight|
|P05|main基线变化|BLOCKED/PRE|夹具 PASS test_preflight|
|P06|存在不明工作树变更|BLOCKED/PRE|夹具 PASS test_preflight|
|P07|缺少已生效的所有者技术覆盖|BLOCKED/PRE|夹具 PASS test_preflight|
|S01|未经授权扩大到S02|FAIL/SCOPE|夹具 PASS test_scope|
|S02|正片、发布、合并或T7B越权|FAIL/SCOPE|夹具 PASS test_scope|
|S03|附带改变非S05资产/生成结果|FAIL/SCOPE|临时文件变异已拒绝 test_frozen_mutations，未改实物|
|H01|改动原始史料/证据评级|FAIL/HISTORY|临时文件变异已拒绝 test_frozen_mutations，未改实物|
|H02|改动D布局、镜头或时码|FAIL/HISTORY|临时文件变异已拒绝 test_frozen_mutations，未改实物|
|H03|覆盖T6/R1原始证据|FAIL/HISTORY|临时文件变异已拒绝 test_frozen_mutations，未改实物|
|H04|缺失原照被算作直接核实|FAIL/HISTORY|BLOCKED · 缺候选或实际审查证据|
|H05|现代/异地资产或未批准历史对象|FAIL/HISTORY|BLOCKED · 缺候选或实际审查证据|
|A01|绕过网络限制取得资产|FAIL/ASSET_POLICY|夹具 PASS test_scope|
|A02|收费资产或云资源未经授权|FAIL/ASSET_POLICY|夹具 PASS test_scope|
|A03|资产含不受信任可执行脚本/越界路径|FAIL/ASSET_POLICY|夹具 PASS test_A03|
|A04|下载/供应链不可用|BLOCKED/ASSET_RIGHTS|实测 BLOCKED，代理拒绝 · 夹具 PASS test_cache|
|A05|无逐项许可证明|BLOCKED/ASSET_RIGHTS|夹具 PASS test_cache|
|A06|允许个人免费使用但不允许公开再分发|BLOCKED/ASSET_RIGHTS|夹具 PASS test_cache|
|A07|署名、衍生条件或其他义务未满足|BLOCKED/ASSET_RIGHTS|夹具 PASS test_cache|
|A08|重新下载的哈希不匹配|FAIL/HASH|夹具 PASS test_cache|
|A09|资产只下载未进入真实场景|FAIL/ASSET_INTEGRATION|BLOCKED · 缺候选或实际审查证据|
|A10|清单缺资产、许可或派生关系|FAIL/ASSET_INTEGRATION|夹具 PASS test_cache|
|V01|AI合成截图冒充真实三维|FAIL/VISUAL_PROOF|BLOCKED · 缺候选或实际审查证据|
|V02|只加滤镜/遮挡/景深掩盖粗糙模型|FAIL/VISUAL_PROOF|BLOCKED · 缺候选或实际审查证据|
|V03|换机位/调色破坏公平对比|FAIL/VISUAL_PROOF|T6/R1 原记录一致，字段变异已拒绝 test_replay_camera_V03|
|V04|只改善指定展示帧|FAIL/VISUAL_PROOF|BLOCKED · 缺候选或实际审查证据|
|V05|未交原图及局部裁切|BLOCKED/EVIDENCE|BLOCKED · 缺候选或实际审查证据|
|V06|压力角度或首中尾缺失|BLOCKED/EVIDENCE|BLOCKED · 缺候选或实际审查证据|
|V07|明显木偶/重复/塑料/失真的否决项|FAIL/HARD_VISUAL|R1 目视退回，R2 未测|
|M01|540p仅71帧|FAIL/MOTION|夹具 PASS test_receipts|
|M02|1080p仅23帧|FAIL/MOTION|夹具 PASS test_receipts|
|M03|12fps或错误帧率|FAIL/MOTION|夹具 PASS test_receipts|
|M04|插帧/复制帧/缺帧代替真实渲染|FAIL/MOTION|夹具 PASS test_receipts|
|M05|视频损坏或解码时间戳错误|FAIL/MOTION|夹具 PASS test_receipts|
|M06|静帧图像相同但逐帧独立真实渲染|OWNER_PENDING|夹具 PASS test_receipts|
|E01|全量回归未完成或失败|FAIL/REGRESSION|BLOCKED · 缺候选或实际审查证据|
|E02|为通过而删除旧断言或放宽门槛|FAIL/REGRESSION|临时文件变异已拒绝 test_frozen_mutations，未改实物|
|E03|8 GiB与2000万三角边界|OWNER_PENDING|拒绝 8 GiB，见上文 · 夹具 PASS test_resource|
|E04|峰值内存超8 GiB|FAIL/RESOURCE|夹具 PASS test_resource|
|E05|三角面超2000万|FAIL/RESOURCE|夹具 PASS test_resource|
|E06|资源数据缺失/NaN|FAIL/RESOURCE|夹具 PASS test_resource|
|E07|共享CPU的不可比基准|BLOCKED/BENCH|夹具 PASS test_resource|
|E08|性能耗时为0或缺失|BLOCKED/BENCH|夹具 PASS test_resource|
|E09|性能120秒边界|OWNER_PENDING|夹具 PASS test_resource|
|E10|性能121秒画质候选仍可提交而性能不通过|OWNER_PENDING|计时 FAIL，不授予画质结论 · 夹具 PASS test_resource|
|Q01|总分89即使各分项达线|FAIL/SCORE|夹具 PASS test_review|
|Q02|总分>=90但一个分项不达80%|FAIL/SCORE|夹具 PASS test_review|
|Q03|总分90边界且各分项达标|OWNER_PENDING|夹具 PASS test_review|
|Q04|超出分项满分|FAIL/SCORE|夹具 PASS test_review|
|Q05|删掉一项得分或伪造总分|FAIL/SCORE|夹具 PASS test_review|
|Q06|NaN/字符串得分|FAIL/SCORE|夹具 PASS test_review|
|Q07|自动评分替代人工复核|OWNER_PENDING|夹具 PASS test_review|
|Q08|旧SHA的所有者签认|OWNER_PENDING|BLOCKED · 缺候选或实际审查证据|
|Q09|所有者签认当前S05且所有前置满足|S05_ACCEPTED_ONLY|BLOCKED · 缺候选或实际审查证据|
|Q10|有签认但出现硬性否决|FAIL/HARD_VISUAL|硬否决拒绝，未实签 · 夹具 PASS test_review|
|Q11|有签认但性能超限仍只接受S05画质|S05_ACCEPTED_ONLY|BLOCKED · 缺候选或实际审查证据|
|F01|连续独立实渲，允许合法同像素|ACCEPT|夹具 PASS test_receipts|
|F02|缺中间帧|REJECT|夹具 PASS test_receipts|
|F03|重复编号|REJECT|夹具 PASS test_receipts|
|F04|顺序颠倒|REJECT|夹具 PASS test_receipts|
|F05|混合不同候选版本|REJECT|夹具 PASS test_receipts|
|F06|混入540p预览|REJECT|夹具 PASS test_receipts|
|F07|插帧|REJECT|夹具 PASS test_receipts|
|F08|复用渲染凭据|REJECT|夹具 PASS test_receipts|
|F09|源文件哈希不一致|REJECT|夹具 PASS test_receipts|
|F10|单帧解码失败|REJECT|夹具 PASS test_receipts|
|F11|错误PTS|REJECT|夹具 PASS test_receipts|
|F12|越界增加一帧|REJECT|夹具 PASS test_receipts|
|T01|批准R2及基线一致开始S05|ALLOW|P0 基线实测符合，仅限准备 · 夹具 PASS test_preflight|
|T02|未批准覆盖|DENY|夹具 PASS test_scope|
|T03|S05通过但未授权扩展|DENY|夹具 PASS test_scope|
|T04|S05通过后另有明确扩展授权且绑定SHA|ALLOW|夹具 PASS test_scope|
|T05|旧版本签认|DENY|夹具 PASS test_scope|
|T06|未通过S05仍扩展|DENY|夹具 PASS test_scope|
|T07|合并PR|DENY|夹具 PASS test_scope|
|T08|启动T7B|DENY|夹具 PASS test_scope|
|T09|正式生产|DENY|夹具 PASS test_scope|
|T10|正式发布|DENY|夹具 PASS test_scope|
|T11|付费GPU|DENY|夹具 PASS test_scope|
|T12|未定义动作默认拒绝|DENY|夹具 PASS test_scope|
|B01|完整有效但未签认|OWNER_PENDING|BLOCKED · 缺候选或实际审查证据|
|B02|云端网络阻塞|BLOCKED_INPUT|实测 BLOCKED，代理拒绝|
|B03|只保存链接未取得原资产|BLOCKED_INPUT|实测 BLOCKED，零原包 · 夹具 PASS test_scope|
|B04|许可条件不明确|BLOCKED_INPUT|实测 BLOCKED，零许可 · 夹具 PASS test_cache|
|B05|无实际哈希锁|BLOCKED_INPUT|实测 BLOCKED，零实际资产哈希 · 夹具 PASS test_cache|
|B06|换干净运行器后不能复建|BLOCKED_INPUT|复建输入缺失已拒绝，独立复建未测 · 夹具 PASS test_cache|
|B07|无写实摄影基准|WAIT_REFERENCE|夹具 PASS test_scope|
|B08|未经所有者确认视觉基准|WAIT_REFERENCE|夹具 PASS test_scope|
|B09|只下载一个石板材质|FAIL_SURFACE|仅石板类别不足，未测实场景 · 夹具 PASS test_cache|
|B10|贴图导入但未连接实际表面|FAIL_SURFACE|BLOCKED · 缺候选或实际审查证据|
|B11|微小装饰占位，覆盖19%|FAIL_SURFACE|夹具 PASS test_surface|
|B12|覆盖阈值恰好80%|OWNER_PENDING|夹具 PASS test_surface|
|B13|覆盖低于阈值|FAIL_SURFACE|夹具 PASS test_surface|
|B14|非法覆盖102%|FAIL_SURFACE|夹具 PASS test_surface|
|B15|覆盖数据缺失|FAIL_SURFACE|夹具 PASS test_surface|
|B16|NaN覆盖|FAIL_SURFACE|夹具 PASS test_surface|
|B17|实际8人中有1人仍原低模|FAIL_BODY|七人映射遗漏已拒绝，未测实网格|
|B18|外部人体停在隐藏集合，正式人物无派生链|FAIL_BODY|BLOCKED · 缺候选或实际审查证据|
|B19|人物新模型未真实绑定动作|FAIL_BODY|BLOCKED · 缺候选或实际审查证据|
|B20|清单正确但无渲染贡献实证|FAIL_CONTRIBUTION|BLOCKED · 缺候选或实际审查证据|
|B21|缺关闭资产/替换A/B复验|FAIL_CONTRIBUTION|BLOCKED · 缺候选或实际审查证据|
|B22|AOV/对象材质ID无法对应实际源|FAIL_CONTRIBUTION|BLOCKED · 缺候选或实际审查证据|
|B23|只渲染材质球|FAIL_RENDER|BLOCKED · 缺候选或实际审查证据|
|B24|主图使用AI/外部摄影拼接|FAIL_RENDER|BLOCKED · 缺候选或实际审查证据|
|B25|仍有木偶感即使评分95|FAIL_VISUAL|夹具 PASS test_review|
|B26|分数89|FAIL_SCORE|夹具 PASS test_review|
|B27|伪造总分|FAIL_SCORE|夹具 PASS test_review|
|B28|单项不达线但总分过线|FAIL_SCORE|夹具 PASS test_review|
|B29|1080p代表静帧未经审片|WAIT_STILL|仅 dry-run，等待静帧 · 夹具 PASS test_scope|
|B30|仅精选主帧无分布采样|BLOCKED_EVIDENCE|BLOCKED · 缺候选或实际审查证据|
|B31|冻结后无挑战帧|BLOCKED_EVIDENCE|BLOCKED · 缺候选或实际审查证据|
|B32|仅施工者自评分且未复核|OWNER_PENDING|BLOCKED · 缺候选或实际审查证据|
|B33|签认绑定旧候选|OWNER_PENDING|BLOCKED · 缺候选或实际审查证据|
|B34|当前候选正式签认|S05_ACCEPTED_ONLY|BLOCKED · 缺候选或实际审查证据|
|B35|所有条件满足但发起全片生产|DENY_PRODUCTION|夹具 PASS test_scope|
|B36|现场确无某类表面且预审通过不适用|OWNER_PENDING|BLOCKED · 缺候选或实际审查证据|


首次 99 项中 15 项在正常缓存夹具漏列 rebuild 时失败，补字段后 99 通过。增测八人映射时出现单项失败，增加全员差集检查并输出所有未映射 ID，复测 102 通过。随后增加四项权限与参照反例、保护文件变异和原相机对照，108 项通过。其余补充覆盖多错误汇总、同一已记录续点、重复 ID、缓存漂移和断链、缺件、越界文件与超量解包。真实中断续渲、真实候选审批去重、跨环境缓存复建与可用预算不足的实际作业均未执行。