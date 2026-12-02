# 张飞退场05纠错 v2 交接

项目 `E:\work\lingfu-duiyi-art`。本次只有一次真正内置image_gen三参考纠错，生成05-v2；其余1/2/3/4/6使用原成功源。没有覆盖原05-v1、原六帧计划、v1包或旧helpers。原idle/hurt/exit的owned文件哈希全部只读复核未变，actor注册计划冻结。没有Git、Push、全局库存/契约、其他动作、API/密钥/CLI生成、GUI/CUA操作。

## 新包和版本选择

入口：`E:\work\lingfu-duiyi-art\delivery\animations\classic-sanguo-zhangfei\front3q\exit-v2\previews\index.html`。
Manifest：`E:\work\lingfu-duiyi-art\delivery\animations\classic-sanguo-zhangfei\front3q\exit-v2\animation.json`。
选用计划：`E:\work\lingfu-duiyi-art\records\continuation-20261127\zhangfei-exit-v2-selected-plan.json`。
待审登记：`E:\work\lingfu-duiyi-art\records\continuation-20261127\review-zhangfei-exit-v2-items.json`。

actionId仍exit，contractActionId仍anim-classic-sanguo-zhangfei-portrait-exit，六帧80/80/80/80/80/160ms共560ms、loop:false、leave400ms不变。图集4080×2720、全幅帧1344、时序/事件/坐标映射、exit命名的512/128明暗原速GIF、单次HTML、联系表/nativegrid、QA/逐图参考均已保存。

新review包含 `supersededReviewItems:[{item:{animation:'delivery/animations/classic-sanguo-zhangfei/front3q/exit/animation.json'}}]`，由现有发现逻辑保留v1历史、只挑v2候选，不再把明确阻塞的v1作为动作送审项。历史状态另记于 `zhangfei-exit-v2-version-history.json`，旧包字节不改。

## 真正纠错与剩余审核

新原图：`E:\work\lingfu-duiyi-art\animations\classic-sanguo-zhangfei\front3q\exit\source\frame-05-v2.png`，SHA256 `00671f8ac4506c1f712c2bae1659dba30f570dc432d6a1d997fb1934cad645ae`。1254RGBA，真正透明。工具返回同exec保存native+generation+receipt后才generatedImage。只做一次纠错，没有重试或无限重生。

实际view新native联系表/1:1bootgrid以及导出512/128明暗联系表确认：右靴不再突然收到身体下方。旧05右支撑代理706、母图858，向内152px；新05为880，母图差22px向外，相邻06为861.5、差18.5px。新左靴465.5，近母图464。新双靴底1191/1188，相邻06为1189/1184。原明确收脚过量缺陷已消除，剩余右靴15..25px轮廓/站幅和4px靴底差继续列为动作审核项；不能推断整段用户通过。

新源可见bbox[178,33,992,1191]，最小33px边距。躯干、人物和蛇矛整体保持原native尺度/归属，但生成纠错仍有少量脸/发髻/金纹/衣褶/矛刃细节变化，已记录。解剖右手屏左单把银蛇刃棕杆丈八蛇矛，左手屏右空拳腰边，紫金玉象牙白与短浓须道家Q身份保持。

**当前releaseBlockerCount:0，仅说明原明确内收阻塞已修正；releaseReady:false、candidate_pending_user_review、userReviewConfirmed:false、Unity:not_started、新增验收动作0。** 还需整段原速动作、武器/比例/支撑连续性和Unity验证。静态实际view不替代原速验收。

完整21条WARN原文id/value/threshold/files：`E:\work\lingfu-duiyi-art\records\continuation-20261127\zhangfei-exit-v2-warnings.md`。保留原第3帧支撑/第4帧发髻体量、低alpha噪点、无ICC/sRGB声明和图集运行时过滤等审核项。

## 本次05-v2实际参考图

三图编辑前均实际tools.view_image打开，并按以下顺序真实附入referenced_image_paths，无拼图：

1. `E:\work\lingfu-duiyi-art\classic-expansion-20261129\zhangfei-master-v1\source.png` — PRIMARY已验收本人native身份、道家Q比例、紫金象牙白玉饰画法/光照/武器归属；SHA6f459e03c5dabb880bbfb784f1e0d344f92f39ffd95324626bcc71fa850d96ac。
2. `E:\work\lingfu-duiyi-art\animations\classic-sanguo-zhangfei\front3q\exit\source\frame-05-v1.png` — SECONDARY只供上半身收势/构图，不采用有缺陷的内收右靴；未验收动作图，不是身份风格权威；SHA5f676aab1cf0e7bb7831f64fc9880f4b7322aef0a867d720a91b78506b3ebcdc。
3. `E:\work\lingfu-duiyi-art\animations\classic-sanguo-zhangfei\front3q\exit\source\frame-06-v1.png` — THIRD只供相邻双靴位置/站幅，不采用为新身份风格；未验收动作图；SHAab6570cafc09a8b3e654dec207559ca144802e12c78cd66dd23de886345566c8。

新包按六帧逐图列出所有实际输入和用途（其余5帧保留原生成的一张本人native参考）：`E:\work\lingfu-duiyi-art\records\continuation-20261127\zhangfei-exit-v2-reference-list.md`及同名JSON。

## 技术验证和保存范围

仅统一alpha≤8清零并保持nativeRGB，再45px零RGBApadding到1344。无脚本移脚、全身fit/缩放/旋转/镜像/warp、复制或倒放。native root[661,1187]→交付[706,1232]不变。6份原生像素独立，其中5份原源复用；图集切片逐像素一致，GIF实际帧数/尺寸/时长及HTML静态链接检查完成，superseded登记及v1计划SHA核对完成。宿主缓存仅为历史返回路径；可恢复文件/成功回执及来源SHA已落盘，克隆验证不依赖缓存存在。

终检：`E:\work\lingfu-duiyi-art\qa\continuation-20261127\zhangfei-exit-v2-final-verification.json`。
精确新增范围：`E:\work\lingfu-duiyi-art\records\continuation-20261127\zhangfei-exit-v2-owned-files.json`的files，加该owned自身。dependencies是原成功源/母图/注册等只读文件，不要据此扩大暂存。提交与私有远端Push由主窗口继续执行；本组未Git。
