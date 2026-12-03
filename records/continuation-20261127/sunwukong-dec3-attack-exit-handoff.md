# 孙悟空12月3日攻击与退场完整候选接续

本批新增10张真实原生1254RGBA：攻击04、05、06与01定向返修v2，加退场01–06。保留攻击原01作为未选图。已验收idle及既有hurt/enter/v3包未修改；未操作Git、index、HEAD、LFS或共享清单。

- 攻击完整包：`E:\work\lingfu-duiyi-art\delivery\animations\classic-xiyou-sunwukong\front3q\attack\runtime-v3\animation.json`，六帧640ms，hit240ms。
- 攻击预览：`E:\work\lingfu-duiyi-art\delivery\animations\classic-xiyou-sunwukong\front3q\attack\runtime-v3\previews\index.html`。
- 退场完整包：`E:\work\lingfu-duiyi-art\delivery\animations\classic-xiyou-sunwukong\front3q\exit\animation.json`，六帧560ms，custom:leave400ms。
- 退场预览：`E:\work\lingfu-duiyi-art\delivery\animations\classic-xiyou-sunwukong\front3q\exit\previews\index.html`。

两套均有六张1344交付帧、3x2固定格atlas、512/128明暗四GIF与contact、HTML、manifest/timing/events、QA/registration/真实手动观察、reference-list.md/json。只统一alpha≤8清理及45px透明pad；无scale/warp/平移、镜像或程序伪动作。

## 实际核验与待审

原生contact、1:1靴底grid、交付512/128明暗contact均实际view_image。逐图源PNG、回执、generation与successcall在生成返回同exec保存后显示；每call前freshview并实际传入绝对路径。两套pixel/provenance/alpha/padding/atlas/timing/GIF/HTML技术核验通过，无原生24px边距例外。releaseBlockerCount=0只是已记录技术问题结果，不等于用户美术通过。

攻击01原左靴317.5→返修451.5，与02完整左靴约434.5横差由117px降约17px；02→03完整左靴仍约39px及右靴36.5px变化，已WARN，冻结左靴ROI部分裁掉03鞋体，不误称完整脚位。退场左靴support458..461/sole1196..1198，右810.5..819/1187..1190，脚位稳定；头发与尾部轮廓仍待原速审查。

未GUI看原速整段，0自授人审。两套均candidate_pending_user_review、userReviewConfirmed=false、Unitynot_started、releaseReady=false。整款终版状态仅主窗口结合总清单判断。

## 参考图（逐张详表）

- 攻击选中六帧：`E:\work\lingfu-duiyi-art\records\continuation-20261127\sunwukong-attack-v3-reference-list.md`。
- 原01未选图：`E:\work\lingfu-duiyi-art\records\continuation-20261127\sunwukong-attack-unselected-reference-list.md`。
- 退场六帧：`E:\work\lingfu-duiyi-art\records\continuation-20261127\sunwukong-exit-reference-list.md`，无未选图。
- 每帧PRIMARY：`E:\work\lingfu-duiyi-art\classic-expansion-20261129\sunwukong-master-v1\source.png`，用户通过金猴身份、道家Q版软绘风格、服饰比例、持棒侧与卷金尾。
- 仅攻击01v2额外EDIT TARGET：`E:\work\lingfu-duiyi-art\animations\classic-xiyou-sunwukong\front3q\attack\source\frame-01-v1.png`，保留原ready上身，真正重绘下肢站姿。
- 无参考拼图，无其他人物或三国志11素材。内置image_gen，actualModel/actualQuality未披露null。

## 历史记录和保存分工

攻击04前两call均真实连接失败无图；唯一授权第三transport call成功，授权原文与失败call未改，outcome另存。05旧call/ref字节归档，旧prepared不伪造失败/成功，记录previous_result_not_persisted_before_session_boundary；fresh attempt02实际成功。出生计划与既有gen绑定的runtime-v2计划未改，01修正新建runtime-v3选择计划。

本工作者没有提交或Push权限分工，交由root统一Git阶段保存。精确SHA/字节范围见sunwukong-dec3-attack-exit-owned-files.json及两套action owned清单。
