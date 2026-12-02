# 张飞 idle4 / hurt4 原生候选交接

项目：`E:\work\lingfu-duiyi-art`。本组仅张飞待机、受击及独立根点测量；没有操作 Git、全局库存/动作契约、其他组动作或原经典人物 package。阶段提交与 Push 由主窗口按既定分工执行。

## 已落盘

|动作|帧数|时长|循环|事件|入口|
|---|---:|---|---|---|---|
|idle|4|500/420/180/500 = 1600ms|true|无|`E:\work\lingfu-duiyi-art\delivery\animations\classic-sanguo-zhangfei\front3q\idle\previews\index.html`|
|hurt|4|70/90/100/140 = 400ms|false|custom:recoil @160ms|`E:\work\lingfu-duiyi-art\delivery\animations\classic-sanguo-zhangfei\front3q\hurt\previews\index.html`|

每组包含四张真实独立内置 image_gen 原生1254 RGBA、原始回执/实际参数/逐帧参考记录，1344全幅帧、2720方形2x2图集及切片映射、animation/timing/events JSON、512和128浅深底原速GIF、单次HTML播放器、512/128联系表、原生联系表和1:1靴底grid、QA及owned文件清单。无付费API、CLI生成、视频、GUI或CUA。

只统一将alpha≤8清零且RGB原样保留，再加45px零RGBA透明边；无放大、裁切、逐帧fit、位移、旋转、镜像、复制或倒放。独立测得张飞左右靴底bottom7px支撑代理x464/x858、sole1187/1180，排除蛇矛玉金尾端，native逻辑根[661,1187]；交付[706,1232]。根点为元数据，不移动原画。注册计划SHA256：`0200758671baa32b42515096f31f6ef6c5cf0bb1c3d7f5a7ad8748473c772783`；已提供其他张飞动作组只读共享。

## 实际参考图

八帧每次生成前都实际以tools.view_image重新打开，真实传入绝对referenced_image_paths，唯一图像输入：`E:\work\lingfu-duiyi-art\classic-expansion-20261129\zhangfei-master-v1\source.png`，SHA256 `6f459e03c5dabb880bbfb784f1e0d344f92f39ffd95324626bcc71fa850d96ac`。用途：本人已验收原创道家Q比例、温暖棕肤圆眼浓眉/短密须、紫金头带发髻/道袍/玉饰、正面3/4体量、右手屏左单把棕杆银刃丈八蛇矛、空左手屏右腰侧、画法与春节配色。没有参考拼图。正式母图实际打开作身份核对，但未附入本批生成。

逐张源图与实际用途、输入SHA和回执详见：

- `E:\work\lingfu-duiyi-art\records\continuation-20261127\zhangfei-idle-reference-list.md` / `.json`
- `E:\work\lingfu-duiyi-art\records\continuation-20261127\zhangfei-hurt-reference-list.md` / `.json`

## 恢复证据

idle01第一次内置工具成功后，输出提示字符串不含原先regex误写的字面括号，初exec已在functions.store保留完整结果，下一exec从该同一次返回的原始cache复制并保存生成记录/回执后展示，未重生。其回执明确 `captureSameExec:false`，有原始output_hint、精确cache路径和源图/cache SHA绑定。其余七帧均真正同exec立即保存native+generation+receipt后再generatedImage，回执为true。不能为通过检查把首帧改成true。

## 验证及待审核

8个cache路径和8份原生像素哈希均独立。逐帧RGB未变、alpha清理精确、45px零RGBA边、图集切片逐像素一致、8份GIF四帧实际时长精确、HTML静态引用存在、timing/events符合现有契约。已实际打开native/formal母图、两组原生明暗联系表、靴底grid，以及512/128导出明暗联系表。GIF文件数据已核对，未声称执行原速播放、浏览器或Unity。

两动作各有14条WARN，完整原文id/value/threshold/files：`E:\work\lingfu-duiyi-art\records\continuation-20261127\zhangfei-idle-hurt-warnings.md`。主要为靴底轮廓少量变化、脸/头带/衣纹/蛇矛细节连续性、idle呼吸/眨眼4→1节奏、hurt后挫方向/体量及恢复节奏、源图无ICC/sRGB声明、原生alpha1..8边缘噪点、无挤出图集的运行时过滤待验。idle另记录首帧真实恢复例外。不能报告“全部通过”。

**两组均 candidate_pending_user_review，userReviewConfirmed:false，Unity:not_started；本组新增验收动作0，不代表整款美术终版完成。** 用户整段原速动作验收与Unity导入/运行时验证仍待完成。

审计：`E:\work\lingfu-duiyi-art\records\continuation-20261127\zhangfei-idle-hurt-final-audit.json`。独立逐像素及来源核对脚本：`E:\work\lingfu-duiyi-art\scripts\verify_zhangfei_idle_hurt_candidate.py`。

## 提交归属

精确可暂存文件为以下两个owned清单的files并集，再加这两个owned清单自身。dependencies是既有只读参考/字体/已验收记录，不应因此重复扩张暂存范围。已归属注册计划/grid及共享本组脚本列于files中。

- `E:\work\lingfu-duiyi-art\records\continuation-20261127\zhangfei-idle-owned-files.json`
- `E:\work\lingfu-duiyi-art\records\continuation-20261127\zhangfei-hurt-owned-files.json`

本组未运行任何Git命令，未提交或Push；请主窗口按其私有远端核验和LFS分工保存本批候选。
