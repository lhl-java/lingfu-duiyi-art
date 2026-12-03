# 灵符对弈 · 当前真实交付状态

核实记录截点：2026-12-03T10:46:12-05:00（America/New_York）。**整款游戏美术尚未完成。**

唯一制作仓库：`E:/work/lingfu-duiyi-art`。当前本地分支 `main`；本次获准的私有换机备份为 [luyuan-cpp/lingfu-duiyi-art-backup](https://github.com/luyuan-cpp/lingfu-duiyi-art-backup)，远端分支 `migration/lingfu-art-20261203`。本地专用远端为 `migration-private`，旧 `origin` 仍是历史公开库，后续迁移成果只推指定私有目标。完整接续与恢复步骤见 [换机交接](PRIVATE-MIGRATION-20261203.md)；制作已暂停，上传及独立取回验证以具体迁移回执为准，不代表整款终版。

## 当前统计与采用范围

资源总表 496 行、772 个用途变体；已验收 433 行、657 个用途变体。卡图 121/121，母图 90/90，动作 69/456，特效 30/30，完整棋盘 0/6。UI 布局通过 248 状态，既有静态美术通过 181/248 状态；春节组合已通过 8/248 状态，其他状态另行验收。

历史验收继续按各自范围保留：Logo及适配、独立卡图、通用控件、卡框/卡背/图标、静态派生肖像、既有母图和半身肖像、沈青岚攻击与受击、普通攻击命中与回春治疗序列。裁切派生、用途复用、静态母图、动作与 Unity 接入分别计数，不能互相替代。实际取用以 [已验收用途索引](../delivery/accepted-assets.json) 为准。

## 本批生成与待用户审核

待审队列包含 0 张角色母图候选，其中 0 张来自 20261127 批。保留源图、提示词、来源链、实际输出画布及明暗底/256 像素预览；大于1344的原生画布按实际尺寸保留。视觉审核交用户；自动技术检查不能记作用户 PASS。

| 角色候选 | 源图与提示词证据 | 预览与 QA |
|---|---|---|

`ui-028` 的 unlocked、locked、completed、replay 四态已修正真实依赖为 enemy-01/02，保留完整画面及技术复查证据：[四态复查记录](../qa/continuation-20261111/ui-028-review.json)。四态复用现有静态构图，completed/replay 为同图的两个用途；这一批也等待用户视觉审核。

本批使用宿主内置 `image_gen.imagegen`，实际 model/quality 未披露，逐图记录为未知/null。原生像素、透明补边和任何加工分别记录；角色母图不计为动作完成。

角色动作待审记录：23 项；仅在实际文件和JSON引用存在时列入审核页，部分帧或静图不算整项完成。

特效待审记录：0 项；仅在实际文件和JSON引用存在时列入审核页，部分帧或静图不算整项完成。

棋盘待审记录：4 项；仅在实际文件和JSON引用存在时列入审核页，部分帧或静图不算整项完成。

独立物件状态待审记录：9 项；仅在实际文件和JSON引用存在时列入审核页，部分帧或静图不算整项完成。

[每张成图实际参考的绝对路径与用途](actual-reference-inputs-20261127.md)

[新增经典人物逐图实际参考（含真实编辑链）](classic-character-references-20261129.md)

[全部批次审核索引](../records/pending-review-index.json)

[打开本批统一审核页](../previews/continuation-20261127/index-v30.html)

请审核这一批。通过后再按用户确认更新视觉验收，具体返修点继续留在未完成清单。

最新用户约束：禁止 Computer Use/CUA/sky 等 GUI 操作；视觉审核交用户。自动核对 PNG 解码、实际尺寸、真 Alpha、SHA、源链和映射，仅能形成技术检查记录，不能作为用户视觉 PASS。

## 明确剩余工作

- 角色母图仍有 0 张未验收；透明半身肖像还有 9 个用途变体未验收。
- 角色动作仍有 387 段未验收，按独立绘制关键姿势、固定画布、时序与实际速度播放合同推进。
- 透明序列特效仍有 0 项未验收，其中 0 项已有待审记录；完整棋盘仍为 0/6，背景、桌面、前景及交互物件按层验收。
- UI 仍有 67 个静态状态未验收，含专用场景、教学节点物件、牌包等依赖；候选不计完成。
- Unity 工程装配、导入/压缩、Animator/Prefab、输入和业务联调、设备显示与运行验收均未完成。


完整逐项缺口见 [未完成清单](../delivery/uncompleted-assets.json)、[角色母图覆盖](../records/character-master-coverage.json) 和 [456 动作清单](../records/character-actions.csv)。批次保存是继续制作的断点。

参照客户端到位后还需核对功能与动画；当前功能按 [首发合同](../config/content-scope.json) 的设计假设记录，[功能研究](gameplay-research.md) 不等于实现审计。直接2D动作仍按 [动作生产合同](action-production.md)，不依赖新增付费 API、订阅或密钥。

## 核验与交接

[文件一致性审计](../qa/delivery-file-audit.json) · [总审计](../qa/current-delivery-audit.json) · [来源索引](../records/image-provenance-index.json) · [UI状态记录](../qa/ui/state-layout-acceptance.json)。文件审计的零警告仅说明其检查范围，逐图的色彩编码、视觉审核及引擎限制继续保留。

[总预览入口](../previews/index.html) · [UI状态预览](../previews/ui/index.html) · [正式资源入口](../delivery/README.md) · [资源规格](resource-specifications.md) · [Unity下一阶段](unity-handoff.md)。

[来源和历史关联](image-reference-associations.md)、[规则快照](../records/reference-rule-snapshot.json)、[历史边界事件](../logs/boundary-incident.json) 保留当时证据；[发布约定](PUBLICATION_STATUS.json) 记录当前仓库可见性与发布授权。成果保存和整款验收分别管理。


## 春节主题全状态核对

用户已要求全部界面、控件和状态继续采用道家Q版春节风格；人物保留身份与标志性道具并统一道家Q版。既有美术验收保留，新增春节统一层需要实际参考、整屏适配和全状态视觉验收，不能从旧版通过自动推定。[春节UI制作与验收计划](spring-ui-theme-production.md) · [逐状态基图和制作门槛](../records/continuation-20261127/spring-ui-theme-plan-v1.json)。

已出248份1920图层清单与248张实际960预览；8张原样例仅在1920RGBA像素完全一致后复用原通过证据，其他状态仍以当前人工验收索引为准。[全部53系统／248状态春节预览](../previews/continuation-20261127/spring-ui-all-states-v1/index.html) · [逐状态实际参考](../records/continuation-20261127/spring-ui-all-states-v1/references-v1.md)。

33族／81控件状态的既有图像保留，已准备春节语境下的明暗同族对照；当前已通过0/81状态，其余等待适配审核。这不是81次新绘画。[控件81状态对照](../previews/continuation-20261127/spring-control-states-v1/index.html)。

[各批待审预览入口](../previews/continuation-20261127/review-dashboard-v9/index.html)。

完整动作包92套，已验收69套，未验收23套（其中2套存在明确返修阻塞）；另有364套尚无完整包。

用户已确认棋盘允许原生图层／图块按1:1拼装至1920×1080，允许透明留边且禁止放大像素。此前每层必须单张原生1920的制作门槛按此次新决定调整；旧检查历史保留。这项决定不授予棋盘画面通过，接缝、透明边、层序和玩法净空仍须实际检查并目验。[棋盘制作规格实际确认记录](../records/user-reviews/20261203/board-native-assembly-method-confirmed.json)。

猪八戒旧母图验收历史保留；实查旧耙头十齿与九齿设定冲突，旧待机/受击暂需返修。实际九齿重绘候选另待静态复审，不是新增角色，也不自动通过动作。[九齿修正版及逐图参考](../classic-expansion-20261129/zhubajie-master-v2-nine-tines/preview.html)。
