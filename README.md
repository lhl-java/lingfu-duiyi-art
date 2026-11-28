# 灵符对弈 · 独立美术制作

**整款游戏美术尚未完成，Unity 尚未验证。** 当前记录截点：2026-11-28T08:09:31-05:00（America/New_York）。

唯一制作仓库：`E:/work/lingfu-duiyi-art`。当前分支 `main`；成果远端 [lhl-java/lingfu-duiyi-art](https://github.com/lhl-java/lingfu-duiyi-art)（private），`origin` 已配置为 `https://github.com/lhl-java/lingfu-duiyi-art.git`。用户已授权在本仓库正常 commit、push 及补全 pull；保存在制稿、部分验收成果和必要来源证据，与整款美术验收分别记录。发布范围见 [发布约定](docs/PUBLICATION_STATUS.json)，文件清单见 [PUBLICATION_MANIFEST.json](PUBLICATION_MANIFEST.json)。实际提交与 push 结果以具体保存回执为准。

正式名“灵符对弈”，英文 Talisman Duel，稳定标识 `lingfu-duiyi`。功能源码与参照客户端尚未核验，首发范围按已记录的原创双人构筑卡牌设计假设推进；见 [内容合同](config/content-scope.json)、[玩法研究](docs/gameplay-research.md) 与 [命名依据](docs/naming.md)。

资源总表 478 行、754 个用途变体；已验收 386 行、598 个用途变体。卡图 121/121，母图 79/81，动作 2/411，特效 2/30，完整棋盘 0/6。UI 布局通过 248 状态，静态美术通过 181/248 状态。

## 当前批次候选

待审队列包含 2 张角色母图候选，其中 2 张来自 20261127 批。保留源图、提示词、来源链、实际输出画布及明暗底/256 像素预览；大于1344的原生画布按实际尺寸保留。视觉审核交用户；自动技术检查不能记作用户 PASS。

| 角色候选 | 源图与提示词证据 | 预览与 QA |
|---|---|---|
| 醉葫芦仙 `collectible-f03-minion-11` | [源图](art/characters/collectible-f03-minion-11-master-v1.png) · [生成记录](art/characters/collectible-f03-minion-11-master-v1.png.generation.json) | [明暗预览](qa/continuation-20261127/collectible-f03-minion-11-master-light-dark.png) · [QA](qa/continuation-20261127/collectible-f03-minion-11-master.json) |
| 九转炉君 `collectible-f03-minion-13` | [源图](art/characters/collectible-f03-minion-13-master-v1.png) · [生成记录](art/characters/collectible-f03-minion-13-master-v1.png.generation.json) | [明暗预览](qa/continuation-20261127/collectible-f03-minion-13-master-light-dark.png) · [QA](qa/continuation-20261127/collectible-f03-minion-13-master.json) |

`ui-028` 的 unlocked、locked、completed、replay 四态已修正真实依赖为 enemy-01/02，保留完整画面及技术复查证据：[四态复查记录](qa/continuation-20261111/ui-028-review.json)。四态复用现有静态构图，completed/replay 为同图的两个用途；这一批也等待用户视觉审核。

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

[每张成图实际参考的绝对路径与用途](docs/actual-reference-inputs-20261127.md)

[全部批次审核索引](records/pending-review-index.json)

[打开本批统一审核页](previews/continuation-20261127/index-v3.html)

请审核这一批。通过后再按用户确认更新视觉验收，具体返修点继续留在未完成清单。

## 接续与边界

- 角色母图仍有 2 张未验收；透明半身肖像还有 12 个用途变体未验收。
- 角色动作仍有 409 段未验收，按独立绘制关键姿势、固定画布、时序与实际速度播放合同推进。
- 透明序列特效仍有 28 项未验收，其中 28 项已有待审记录；完整棋盘仍为 0/6，背景、桌面、前景及交互物件按层验收。
- UI 仍有 67 个静态状态未验收，含专用场景、教学节点物件、牌包等依赖；候选不计完成。
- Unity 工程装配、导入/压缩、Animator/Prefab、输入和业务联调、设备显示与运行验收均未完成。

下一未验收母图：`collectible-f03-minion-11` 醉葫芦仙，总表状态 `not_reviewed`。

完整逐项缺口见 [未完成清单](delivery/uncompleted-assets.json)、[角色母图覆盖](records/character-master-coverage.json) 和 [411 动作清单](records/character-actions.csv)。批次保存是继续制作的断点。

最新用户约束：禁止 Computer Use/CUA/sky 等 GUI 操作；视觉审核交用户。制作与技术检查通过已授权的项目内脚本和宿主生图推进，不以程序变形、静图、切片数或空映射抵动作完成。

[当前详细状态](docs/current-delivery-status.md) · [总预览](previews/index.html) · [UI预览](previews/ui/index.html) · [卡图预览](previews/cards/index.html) · [局部正式资源入口](delivery/README.md) · [正式Logo](delivery/branding/README.md) · [特效播放](previews/fx/index.html)

[总清单JSON](records/art-inventory.json) · [总清单CSV](records/art-inventory.csv) · [UI清单](docs/ui-inventory.md) · [动作生产合同](docs/action-production.md) · [资源规格](docs/resource-specifications.md) · [Unity交接](docs/unity-handoff.md)

[来源与历史关联](docs/image-reference-associations.md) · [逐图来源索引](records/image-provenance-index.json) · [规则快照](records/reference-rule-snapshot.json) · [历史边界事件](logs/boundary-incident.json) · [图像配置](config/image-generation.json) · [型号证据边界](docs/model-evidence-audit.md)。历史记录按当时事实保留，当前路径和保存授权以本页为准。
