# S05 来源、权限与缺口

## 2026-12-17 新核验

所有者已开放本云环境网络。官方 Commons 文件页及经 Special:FilePath 到达的五份原件全部返回 HTTP 200，实际解码并目视核对。文件页列公有领域声明，沿用研究中的日期、评级与使用边界，保留原查询记录。仅在云端查阅，未拷入仓库、材质或画面。

|编号|像素与目视所见|原文件 SHA-256|
|---|---|---|
|S-M05|983×956，湾岸、主干道和聚落点，不能用作逐户配准|`943a6794efe3357fd6820109f90251206e63a1539dfdea7c61be53fd55e50907`|
|S-P01|803×292，栈道、帆桅和对岸低层天际线，地点为西营|`f77a66097f278e3ae67c9ef7aed8d39d41104c60edd7247a87840d52ba8ab16c`|
|S-P02|473×342，门前台阶与二层柱廊，西营，不能移植|`8213c9f873b7b5089fdea380b74d1d90bc9feaa2b7fd5fd3bff5419c19b12b0a`|
|S-P03|765×465，连续拱廊及街角人物，西营，不能移植到大通街|`1980d55f5c7a217d31425f75edec6aa6d676e8837708619bb47a05dd0e9d215c`|
|S-P04|391×634，商会钟亭、底层券廊及街前人力车，不含本镜铺屋测绘|`dbb94077c895b01fa8344226c3c4f0e0aee0a44c84af90dca3982ffcfa3b549b`|

受限资料 S-P08 仍只有题注，未下载。历史色、具体磨耗、面孔、店名与当日活动均无新增证据。下方五图表保留的是初次查询时的评级。

## 制作输入及权利

[P1 空申请锁](T7A_R2_ASSET_LOCK.json)原样留档。实际施工由[已取得数据锁](T7A_R2_SURFACE_LOCK.json)与[人体逐项凭证](T7A_R2_BODY_LOCK.json)联合约束。用官方单品页的 CC0 标记、[发布方许可](https://polyhaven.com/license)、[完整条款](https://creativecommons.org/publicdomain/zero/1.0/legalcode.txt)交叉检查，准许修改、分发及派生，无强制署名。作者仍逐项登记。素材以外的网站内容、商标、人物肖像或他人背书均不在授权中。下载 API 的文件 URL 逐张与上游 MD5 和字节数匹配，JPEG 只做解码，无压缩包及外来脚本。保留 sRGB 底色与 Non-Color 粗糙度、OpenGL 切线法线，未重采样，图像派生哈希等同原件。实际 UV 与几何派生摘要见求值表。摄影证据采用作者明列的 Photography 分工。两项 All 的依据为官方[材质目录](https://polyhaven.com/textures)对该类产品的 Photoscanned 声明与单品页，未取得拍摄原始底片。

|用途|官方单品|作者与分工|实物毫米|取舍|
|---|---|---|---|---|
|stone|[rock_face_03](https://polyhaven.com/a/rock_face_03)|Dario Barresi · Photography / Rico Cilliers · Processing|2700.00×2700.00|仅用岩面颗粒，降低法线幅度，保留青石分块，拒绝拍入二次板缝|
|blue_brick|[dark_brick_wall](https://polyhaven.com/a/dark_brick_wall)|Dario Barresi · Processing / Dimitrios Savva · Photography|1050.00×1050.00|单独对青灰砖去色并压低灰缝反差|
|red_brick|[brick_wall_005](https://polyhaven.com/a/brick_wall_005)|Dario Barresi · Processing / Dimitrios Savva · Photography|1440.00×1440.00|比 001 的深色块收敛，保留烧成差异|
|lime|[white_plaster_02](https://polyhaven.com/a/white_plaster_02)|Rob Tuytel · All|1000.00×1000.00|保留抹面细孔，避免破损废墟处理|
|wood|[wood_cabinet_worn_long](https://polyhaven.com/a/wood_cabinet_worn_long)|Dimitrios Savva · Photography / Rico Cilliers · Processing|1000.00×500.00|优于漆面桌板，顺构件切向，非本地树种鉴定|
|cloth|[rough_linen](https://polyhaven.com/a/rough_linen)|colormass · Photography / Rico Cilliers · Processing|270.71×271.30|取织纹重染，历史衣物按短打另裁，不据此断言纤维成分|
|tile|[clay_roof_tiles_02](https://polyhaven.com/a/clay_roof_tiles_02)|Amal Kumar · All|2500.00×2500.00|只取陶瓦表面，去橙色，保留原排瓦几何|
|soil|[raked_dirt](https://polyhaven.com/a/raked_dirt)|Dario Barresi · Processing / Dimitrios Savva · Photography|2000.00×2000.00|路肩细粒，不改变路面标高|

各项替代 R1 对应的程序底色及噪点，保留辅助明暗差和实物构造。贴图只作物性参照。八名居民以 CC0 MakeHuman 中性拓扑替换原分件壳，裸露区只保留头颈、手臂和脚部等着装外可见部分，根据信源截面派生衣裤，继承 13 通道骨架、路径、草鞋及原有斗笠。身形细差、头部偏转、袖口及衣摆长度均为 U。无免费以外的服务，无可识别身份设定。

## 历史资料

沿用[原报告](research/广州湾城市风貌复原研究.md)及[110 条来源的原索引](T7A_ASSET_PROVENANCE.json)。下表状态和评级均为报告原话，未因资产选型升格。P1 时 /opt/gzw_refs 缺失，脚本所列五个 Commons 文件入口两轮 HEAD 均在代理阶段 CONNECT 403，原站状态未知，未目视原图。待补原件、图版号、题注、拍摄与出版年及使用许可，仅人工查对。五图均不直接提供大通街米级控制点。

|索引与原链接|年代|原查阅状态与评级|用途|报告所载权利|
|---|---|---|---|---|
|[S-P01 白雅特城（西营）码头全景](https://zh.wikipedia.org/zh-hans/File:Kwangchowan_Wharf_at_Ft_Bayard.jpg)|约 1930（1931 或更早；1931 书出版）|仅有可访问链接（已核实元数据，未目视像素） · 真实原照，已切分拍摄与出版年；A（核图后）|西营码头岸线、船只、岸路与屋顶关系（原书 PDF 可望更高清）|公有领域（CC-PD-Mark）|
|[S-P02 广州湾高级驻扎官公署（公使署）](https://commons.wikimedia.org/wiki/File:Kwangchowan_Government_House.jpg)|约 1931 或更早（1931 书出版）|仅有可访问链接（已核实元数据，未目视像素） · 真实原照；A（核图后）|公使署立面、台阶、檐廊、庭院与钟楼原貌对照|公有领域（CC-PD-Mark）|
|[S-P03 西营（白雅特城）华人街区明信片](https://commons.wikimedia.org/wiki/File:Kwangchowan._Chinese_area.jpg)|1930 年代（CPA des années 1930）|仅有可访问链接（已核实元数据，未目视像素） · 三站同源已合并；B（核图定位后升 A）|西营华人街区建筑密度、骑楼/铺屋、街道尺度与行人|公有领域（CC-PD-Mark）|
|[S-P04 广州湾商会大楼明信片](https://commons.wikimedia.org/wiki/File:Kwangchowan._Chamber_of_Commerce_building.jpg)|1920s–1930s（1925 落成后）|仅有可访问链接（已核实元数据，未目视像素） · 真实明信片，像素偏低宜寻原件；A（主体形制）|商会会馆二层混凝土法国钟楼外立面、钟亭与入口原貌|公有领域（CC-PD-Mark）|
|[S-M05 1931 年广州湾工务局全图](https://commons.wikimedia.org/wiki/File:Kwangchowan_drawing_1931.png)|1931 出版|仅有可访问链接（已核实元数据） · 权威同期略图；A（宏观路网）|1931 年全境公路、行政点与城镇宏观布局|公有领域（CC-PD-Mark）|

**另列 S-P08**　1932 年赤坎街角摊贩等。仅见[报道题注](https://static.nfnews.com/content/202404/07/c8762536.html)与[馆藏入口](https://uwm.edu/lib-collections/ags-asia-middle-east/)，原单条直链未取得。威斯康星大学董事局持有版权，未经许可不下载或公开。街口定位 U，不能据此加摊、定商号或复原具体面孔。

R05、B09、E17、V08、V09 支持青石板、明渠、下层砖石带通风孔、上层木构类型。类型按原 A，开间、进深及檐高沿用 C，分户、巷道配对、色泽、微磨损与匿名步态 U。S-P03 为西营，S-M05 只证宏观路网。S-P08 及 E24、E29 不赋予具体人物历史身份。没有作地图配准。缺图仅阻断依赖新资料的历史判断。

## P1 初始记录，后续状态见上文

[目视参照](T7A_R2_REALISM_TARGET.md)与制作资产分开。三张照片没有用作着色输入。两个材质库和人体导出说明均未取得单品与许可。申请位 requested/* 无实际资产 ID，所有空字段待核，approved_for_import 数为零。无费用、无外部场景依赖。

- [Poly Haven](https://polyhaven.com/en/license) 和 [ambientCG](https://docs.ambientcg.com/license/) 仅作扫描候选入口。核对实际来源、作者、单品页、拍摄或扫描方法、版本、米制范围、法线方向、色彩与逐项许可。禁止将平台名当作权利凭据。
- [MakeHuman 官方导出说明](https://static.makehumancommunity.org/makehuman/faq/can_i_sell_models_created_with_makehuman.html) 待查。区分导出网格、原始基础文件、插件和社区附加包。导出权不能推及程序、服装和原始网格。暂不接受可辨认肖像、含商标或只允许个人使用的来源。
- 恢复方式为获准云端 setup 单项核验，或所有者上传有权使用、修改、公开再分发的免费数据及逐项凭据。需要青石、青砖、红砖、灰泥、木、织物、灰瓦的颜色/粗糙度/法线/可选高度与尺寸说明，以及匿名人体中性姿态 OBJ、单位和轴向。请随附作者、固定版本、官方单品链接、原包和许可原文。严禁上传未授权版权图或凭据。
- 隔离核对容器、实际类型、路径、尺寸、解包预算和哈希，不运行外来脚本。按 SHA-256 保存至 cache/T7A_R2/sha256/，原件、许可、规范化派生物分别留摘要和处理日志。复建需另一干净环境，不能依赖本机缓存。当前仅有准入预检，无实际解包或导入。不得走非正规镜像、借其他服务转发受限请求或沿用 T5 LFS 例外。
