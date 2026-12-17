# S05 来源、权限与缺口

## 历史资料

沿用[原报告](research/广州湾城市风貌复原研究.md)及[110 条来源的原索引](T7A_ASSET_PROVENANCE.json)。下表状态和评级均为报告原话，未因资产选型升格。现场 /opt/gzw_refs 缺失，脚本所列五个 Commons 文件入口两轮 HEAD 均在代理阶段 CONNECT 403，原站状态未知，未目视原图。待补原件、图版号、题注、拍摄与出版年及使用许可，仅人工查对。五图均不直接提供大通街米级控制点。

|索引与原链接|年代|原查阅状态与评级|用途|报告所载权利|
|---|---|---|---|---|
|[S-P01 白雅特城（西营）码头全景](https://zh.wikipedia.org/zh-hans/File:Kwangchowan_Wharf_at_Ft_Bayard.jpg)|约 1930（1931 或更早；1931 书出版）|仅有可访问链接（已核实元数据，未目视像素） · 真实原照，已切分拍摄与出版年；A（核图后）|西营码头岸线、船只、岸路与屋顶关系（原书 PDF 可望更高清）|公有领域（CC-PD-Mark）|
|[S-P02 广州湾高级驻扎官公署（公使署）](https://commons.wikimedia.org/wiki/File:Kwangchowan_Government_House.jpg)|约 1931 或更早（1931 书出版）|仅有可访问链接（已核实元数据，未目视像素） · 真实原照；A（核图后）|公使署立面、台阶、檐廊、庭院与钟楼原貌对照|公有领域（CC-PD-Mark）|
|[S-P03 西营（白雅特城）华人街区明信片](https://commons.wikimedia.org/wiki/File:Kwangchowan._Chinese_area.jpg)|1930 年代（CPA des années 1930）|仅有可访问链接（已核实元数据，未目视像素） · 三站同源已合并；B（核图定位后升 A）|西营华人街区建筑密度、骑楼/铺屋、街道尺度与行人|公有领域（CC-PD-Mark）|
|[S-P04 广州湾商会大楼明信片](https://commons.wikimedia.org/wiki/File:Kwangchowan._Chamber_of_Commerce_building.jpg)|1920s–1930s（1925 落成后）|仅有可访问链接（已核实元数据，未目视像素） · 真实明信片，像素偏低宜寻原件；A（主体形制）|商会会馆二层混凝土法国钟楼外立面、钟亭与入口原貌|公有领域（CC-PD-Mark）|
|[S-M05 1931 年广州湾工务局全图](https://commons.wikimedia.org/wiki/File:Kwangchowan_drawing_1931.png)|1931 出版|仅有可访问链接（已核实元数据） · 权威同期略图；A（宏观路网）|1931 年全境公路、行政点与城镇宏观布局|公有领域（CC-PD-Mark）|

**另列 S-P08**　1932 年赤坎街角摊贩等。仅见[报道题注](https://static.nfnews.com/content/202404/07/c8762536.html)与[馆藏入口](https://uwm.edu/lib-collections/ags-asia-middle-east/)，原单条直链未取得。威斯康星大学董事局持有版权，未经许可不下载或公开。街口定位 U，不能据此加摊、定商号或复原具体面孔。

R05、B09、E17、V08、V09 支持青石板、明渠、下层砖石带通风孔、上层木构类型。类型按原 A，开间、进深及檐高沿用 C，分户、巷道配对、色泽、微磨损与匿名步态 U。S-P03 为西营，S-M05 只证宏观路网。S-P08 及 E24、E29 不赋予具体人物历史身份。没有作地图配准。缺图仅阻断依赖新资料的历史判断。

## 写实资产

[目视参照](T7A_R2_REALISM_TARGET.md)与制作资产分开。三张照片没有用作着色输入。两个材质库和人体导出说明均未取得单品与许可。申请位 requested/* 无实际资产 ID，所有空字段待核，approved_for_import 数为零。无费用、无外部场景依赖。

- [Poly Haven](https://polyhaven.com/en/license) 和 [ambientCG](https://docs.ambientcg.com/license/) 仅作扫描候选入口。核对实际来源、作者、单品页、拍摄或扫描方法、版本、米制范围、法线方向、色彩与逐项许可。禁止将平台名当作权利凭据。
- [MakeHuman 官方导出说明](https://static.makehumancommunity.org/makehuman/faq/can_i_sell_models_created_with_makehuman.html) 待查。区分导出网格、原始基础文件、插件和社区附加包。导出权不能推及程序、服装和原始网格。暂不接受可辨认肖像、含商标或只允许个人使用的来源。
- 恢复方式为获准云端 setup 单项核验，或所有者上传有权使用、修改、公开再分发的免费数据及逐项凭据。需要青石、青砖、红砖、灰泥、木、织物、灰瓦的颜色/粗糙度/法线/可选高度与尺寸说明，以及匿名人体中性姿态 OBJ、单位和轴向。请随附作者、固定版本、官方单品链接、原包和许可原文。严禁上传未授权版权图或凭据。
- 隔离核对容器、实际类型、路径、尺寸、解包预算和哈希，不运行外来脚本。按 SHA-256 保存至 cache/T7A_R2/sha256/，原件、许可、规范化派生物分别留摘要和处理日志。复建需另一干净环境，不能依赖本机缓存。当前仅有准入预检，无实际解包或导入。不得走非正规镜像、借其他服务转发受限请求或沿用 T5 LFS 例外。
