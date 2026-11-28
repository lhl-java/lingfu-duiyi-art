# 灵符对弈 · 当前真实交付状态

核实记录截点：2026-11-28T08:09:31-05:00（America/New_York）。**整款游戏美术尚未完成。**

唯一制作仓库：`E:/work/lingfu-duiyi-art`。当前分支 `main`；成果远端 [lhl-java/lingfu-duiyi-art](https://github.com/lhl-java/lingfu-duiyi-art)（private），`origin` 已配置为 `https://github.com/lhl-java/lingfu-duiyi-art.git`。用户已授权在本仓库正常 commit、push 及补全 pull；保存在制稿、部分验收成果和必要来源证据，与整款美术验收分别记录。发布范围见 [发布约定](PUBLICATION_STATUS.json)，文件清单见 [PUBLICATION_MANIFEST.json](../PUBLICATION_MANIFEST.json)。实际提交与 push 结果以具体保存回执为准。

## 当前统计与采用范围

资源总表 478 行、754 个用途变体；已验收 386 行、598 个用途变体。卡图 121/121，母图 79/81，动作 2/411，特效 2/30，完整棋盘 0/6。UI 布局通过 248 状态，静态美术通过 181/248 状态。

历史验收继续按各自范围保留：Logo及适配、独立卡图、通用控件、卡框/卡背/图标、静态派生肖像、既有母图和半身肖像、沈青岚攻击与受击、普通攻击命中与回春治疗序列。裁切派生、用途复用、静态母图、动作与 Unity 接入分别计数，不能互相替代。实际取用以 [已验收用途索引](../delivery/accepted-assets.json) 为准。

## 本批生成与待用户审核

待审队列包含 2 张角色母图候选，其中 2 张来自 20261127 批。保留源图、提示词、来源链、实际输出画布及明暗底/256 像素预览；大于1344的原生画布按实际尺寸保留。视觉审核交用户；自动技术检查不能记作用户 PASS。

| 角色候选 | 源图与提示词证据 | 预览与 QA |
|---|---|---|
| 醉葫芦仙 `collectible-f03-minion-11` | [源图](../art/characters/collectible-f03-minion-11-master-v1.png) · [生成记录](../art/characters/collectible-f03-minion-11-master-v1.png.generation.json) | [明暗预览](../qa/continuation-20261127/collectible-f03-minion-11-master-light-dark.png) · [QA](../qa/continuation-20261127/collectible-f03-minion-11-master.json) |
| 九转炉君 `collectible-f03-minion-13` | [源图](../art/characters/collectible-f03-minion-13-master-v1.png) · [生成记录](../art/characters/collectible-f03-minion-13-master-v1.png.generation.json) | [明暗预览](../qa/continuation-20261127/collectible-f03-minion-13-master-light-dark.png) · [QA](../qa/continuation-20261127/collectible-f03-minion-13-master.json) |

`ui-028` 的 unlocked、locked、completed、replay 四态已修正真实依赖为 enemy-01/02，保留完整画面及技术复查证据：[四态复查记录](../qa/continuation-20261111/ui-028-review.json)。四态复用现有静态构图，completed/replay 为同图的两个用途；这一批也等待用户视觉审核。

本批使用宿主内置 `image_gen.imagegen`，实际 model/quality 未披露，逐图记录为未知/null。原生像素、透明补边和任何加工分别记录；角色母图不计为动作完成。

原始技术警告（保留原文）：

> Source has neither an sRGB chunk nor an ICC profile; sRGB encoding is unverified.

涉及：`collectible-f03-minion-11`、`collectible-f03-minion-13`。

> Gourd and cup are on opposite viewer sides from the accepted card and saved prompt (candidate viewer-left cup, viewer-right gourd). Identity, hand ownership, preferred handedness and costume continuity need user review; no automated visual approval.

涉及：`collectible-f03-minion-11`。

> Alchemy scepter and open palm are on opposite viewer sides from the accepted card and saved prompt (candidate viewer-right scepter). Identity, preferred handedness and prop continuity need user review; no automated visual approval.

涉及：`collectible-f03-minion-13`。

角色动作待审记录：3 项；仅在实际文件和JSON引用存在时列入审核页，部分帧或静图不算整项完成。

特效待审记录：28 项；仅在实际文件和JSON引用存在时列入审核页，部分帧或静图不算整项完成。

棋盘待审记录：1 项；仅在实际文件和JSON引用存在时列入审核页，部分帧或静图不算整项完成。

独立物件状态待审记录：20 项；仅在实际文件和JSON引用存在时列入审核页，部分帧或静图不算整项完成。

[每张成图实际参考的绝对路径与用途](actual-reference-inputs-20261127.md)

[全部批次审核索引](../records/pending-review-index.json)

[打开本批统一审核页](../previews/continuation-20261127/index-v3.html)

请审核这一批。通过后再按用户确认更新视觉验收，具体返修点继续留在未完成清单。

最新用户约束：禁止 Computer Use/CUA/sky 等 GUI 操作；视觉审核交用户。自动核对 PNG 解码、实际尺寸、真 Alpha、SHA、源链和映射，仅能形成技术检查记录，不能作为用户视觉 PASS。

## 明确剩余工作

- 角色母图仍有 2 张未验收；透明半身肖像还有 12 个用途变体未验收。
- 角色动作仍有 409 段未验收，按独立绘制关键姿势、固定画布、时序与实际速度播放合同推进。
- 透明序列特效仍有 28 项未验收，其中 28 项已有待审记录；完整棋盘仍为 0/6，背景、桌面、前景及交互物件按层验收。
- UI 仍有 67 个静态状态未验收，含专用场景、教学节点物件、牌包等依赖；候选不计完成。
- Unity 工程装配、导入/压缩、Animator/Prefab、输入和业务联调、设备显示与运行验收均未完成。

下一未验收母图：`collectible-f03-minion-11` 醉葫芦仙，总表状态 `not_reviewed`。

完整逐项缺口见 [未完成清单](../delivery/uncompleted-assets.json)、[角色母图覆盖](../records/character-master-coverage.json) 和 [411 动作清单](../records/character-actions.csv)。批次保存是继续制作的断点。

参照客户端到位后还需核对功能与动画；当前功能按 [首发合同](../config/content-scope.json) 的设计假设记录，[功能研究](gameplay-research.md) 不等于实现审计。直接2D动作仍按 [动作生产合同](action-production.md)，不依赖新增付费 API、订阅或密钥。

## 核验与交接

[文件一致性审计](../qa/delivery-file-audit.json) · [总审计](../qa/current-delivery-audit.json) · [来源索引](../records/image-provenance-index.json) · [UI状态记录](../qa/ui/state-layout-acceptance.json)。文件审计的零警告仅说明其检查范围，逐图的色彩编码、视觉审核及引擎限制继续保留。

[总预览入口](../previews/index.html) · [UI状态预览](../previews/ui/index.html) · [正式资源入口](../delivery/README.md) · [资源规格](resource-specifications.md) · [Unity下一阶段](unity-handoff.md)。

[来源和历史关联](image-reference-associations.md)、[规则快照](../records/reference-rule-snapshot.json)、[历史边界事件](../logs/boundary-incident.json) 保留当时证据；[发布约定](PUBLICATION_STATUS.json) 记录当前私有仓库范围。成果保存和整款验收分别管理。
