# 灵符对弈 · 独立美术制作

**整款游戏美术尚未完成，Unity 尚未验证。** 当前记录截点：2026-11-30T03:31:34-05:00（America/New_York）。

唯一制作仓库：`E:/work/lingfu-duiyi-art`。当前分支 `main`；成果远端 [lhl-java/lingfu-duiyi-art](https://github.com/lhl-java/lingfu-duiyi-art)（public），`origin` 已配置为 `https://github.com/lhl-java/lingfu-duiyi-art.git`。用户已授权在本仓库正常 commit、push 及补全 pull；保存在制稿、部分验收成果和必要来源证据，与整款美术验收分别记录。发布范围见 [发布约定](docs/PUBLICATION_STATUS.json)，文件清单见 [PUBLICATION_MANIFEST.json](PUBLICATION_MANIFEST.json)。实际提交与 push 结果以具体保存回执为准。

正式名“灵符对弈”，英文 Talisman Duel，稳定标识 `lingfu-duiyi`。功能源码与参照客户端尚未核验，首发范围按已记录的原创双人构筑卡牌设计假设推进；见 [内容合同](config/content-scope.json)、[玩法研究](docs/gameplay-research.md) 与 [命名依据](docs/naming.md)。

资源总表 487 行、763 个用途变体；已验收 424 行、648 个用途变体。卡图 121/121，母图 81/90，动作 18/456，特效 30/30，完整棋盘 0/6。UI 布局通过 248 状态，静态美术通过 181/248 状态。

## 当前批次候选

待审队列包含 9 张角色母图候选，其中 9 张来自 20261127 批。保留源图、提示词、来源链、实际输出画布及明暗底/256 像素预览；大于1344的原生画布按实际尺寸保留。视觉审核交用户；自动技术检查不能记作用户 PASS。

| 角色候选 | 源图与提示词证据 | 预览与 QA |
|---|---|---|
| 关羽 `classic-sanguo-guanyu` | [源图](classic-expansion-20261129/guanyu-master-v1/source.png) · [生成记录](records/continuation-20261127/classic-master-bridges/classic-sanguo-guanyu-source-link.json) | 预览待补 · [QA](qa/continuation-20261127/classic-sanguo-guanyu-master.json) |
| 张飞 `classic-sanguo-zhangfei` | [源图](classic-expansion-20261129/zhangfei-master-v1/source.png) · [生成记录](records/continuation-20261127/classic-master-bridges/classic-sanguo-zhangfei-source-link.json) | 预览待补 · [QA](qa/continuation-20261127/classic-sanguo-zhangfei-master.json) |
| 诸葛亮 `classic-sanguo-zhugeliang` | [源图](classic-expansion-20261129/zhugeliang-master-v1/source.png) · [生成记录](records/continuation-20261127/classic-master-bridges/classic-sanguo-zhugeliang-source-link.json) | 预览待补 · [QA](qa/continuation-20261127/classic-sanguo-zhugeliang-master.json) |
| 林冲 `classic-shuihu-linchong` | [源图](classic-expansion-20261129/linchong-master-v1/source.png) · [生成记录](records/continuation-20261127/classic-master-bridges/classic-shuihu-linchong-source-link.json) | 预览待补 · [QA](qa/continuation-20261127/classic-shuihu-linchong-master.json) |
| 鲁智深 `classic-shuihu-luzhishen` | [源图](classic-expansion-20261129/luzhishen-master-v1/source.png) · [生成记录](records/continuation-20261127/classic-master-bridges/classic-shuihu-luzhishen-source-link.json) | 预览待补 · [QA](qa/continuation-20261127/classic-shuihu-luzhishen-master.json) |
| 武松 `classic-shuihu-wusong` | [源图](classic-expansion-20261129/wusong-master-v1/source.png) · [生成记录](records/continuation-20261127/classic-master-bridges/classic-shuihu-wusong-source-link.json) | 预览待补 · [QA](qa/continuation-20261127/classic-shuihu-wusong-master.json) |
| 孙悟空 `classic-xiyou-sunwukong` | [源图](classic-expansion-20261129/sunwukong-master-v1/source.png) · [生成记录](records/continuation-20261127/classic-master-bridges/classic-xiyou-sunwukong-source-link.json) | 预览待补 · [QA](qa/continuation-20261127/classic-xiyou-sunwukong-master.json) |
| 唐僧 `classic-xiyou-tangsanzang` | [源图](classic-expansion-20261129/tangsanzang-master-v1/source.png) · [生成记录](records/continuation-20261127/classic-master-bridges/classic-xiyou-tangsanzang-source-link.json) | 预览待补 · [QA](qa/continuation-20261127/classic-xiyou-tangsanzang-master.json) |
| 猪八戒 `classic-xiyou-zhubajie` | [源图](classic-expansion-20261129/zhubajie-master-v1/source.png) · [生成记录](records/continuation-20261127/classic-master-bridges/classic-xiyou-zhubajie-source-link.json) | 预览待补 · [QA](qa/continuation-20261127/classic-xiyou-zhubajie-master.json) |

`ui-028` 的 unlocked、locked、completed、replay 四态已修正真实依赖为 enemy-01/02，保留完整画面及技术复查证据：[四态复查记录](qa/continuation-20261111/ui-028-review.json)。四态复用现有静态构图，completed/replay 为同图的两个用途；这一批也等待用户视觉审核。

本批使用宿主内置 `image_gen.imagegen`，实际 model/quality 未披露，逐图记录为未知/null。原生像素、透明补边和任何加工分别记录；角色母图不计为动作完成。

原始技术警告（保留原文）：

> Source contains neither declared sRGB chunk nor ICC; sRGB encoding remains unverified.

涉及：`classic-sanguo-guanyu`、`classic-sanguo-zhangfei`、`classic-sanguo-zhugeliang`、`classic-xiyou-sunwukong`、`classic-xiyou-tangsanzang`、`classic-xiyou-zhubajie`。

> Native nonzero alpha touches an outer edge; inspect faint residue. No alpha cleanup was applied.

涉及：`classic-sanguo-guanyu`、`classic-sanguo-zhugeliang`、`classic-xiyou-sunwukong`、`classic-xiyou-tangsanzang`、`classic-xiyou-zhubajie`。

> Source has no declared ICC or sRGB chunk; color-space encoding remains unverified.

涉及：`classic-shuihu-linchong`、`classic-shuihu-luzhishen`、`classic-shuihu-wusong`。

> Native visible-alpha margins do not meet every requested 6% margin; full art retained and master only adds 45px transparent padding per side.

涉及：`classic-shuihu-linchong`、`classic-shuihu-luzhishen`、`classic-shuihu-wusong`。

> Native nonzero alpha touches an edge; faint residue is retained, no alpha cleanup.

涉及：`classic-shuihu-luzhishen`、`classic-shuihu-wusong`。

角色动作待审记录：4 项；仅在实际文件和JSON引用存在时列入审核页，部分帧或静图不算整项完成。

特效待审记录：0 项；仅在实际文件和JSON引用存在时列入审核页，部分帧或静图不算整项完成。

棋盘待审记录：4 项；仅在实际文件和JSON引用存在时列入审核页，部分帧或静图不算整项完成。

独立物件状态待审记录：9 项；仅在实际文件和JSON引用存在时列入审核页，部分帧或静图不算整项完成。

[每张成图实际参考的绝对路径与用途](docs/actual-reference-inputs-20261127.md)

[新增经典人物逐图实际参考（含真实编辑链）](docs/classic-character-references-20261129.md)

[全部批次审核索引](records/pending-review-index.json)

[打开本批统一审核页](previews/continuation-20261127/index-v15.html)

请审核这一批。通过后再按用户确认更新视觉验收，具体返修点继续留在未完成清单。

## 接续与边界

- 角色母图仍有 9 张未验收；透明半身肖像还有 0 个用途变体未验收。
- 角色动作仍有 438 段未验收，按独立绘制关键姿势、固定画布、时序与实际速度播放合同推进。
- 透明序列特效仍有 0 项未验收，其中 0 项已有待审记录；完整棋盘仍为 0/6，背景、桌面、前景及交互物件按层验收。
- UI 仍有 67 个静态状态未验收，含专用场景、教学节点物件、牌包等依赖；候选不计完成。
- Unity 工程装配、导入/压缩、Animator/Prefab、输入和业务联调、设备显示与运行验收均未完成。

下一未验收母图：`classic-sanguo-guanyu` 关羽，总表状态 `in_review`。

完整逐项缺口见 [未完成清单](delivery/uncompleted-assets.json)、[角色母图覆盖](records/character-master-coverage.json) 和 [456 动作清单](records/character-actions.csv)。批次保存是继续制作的断点。

最新用户约束：禁止 Computer Use/CUA/sky 等 GUI 操作；视觉审核交用户。制作与技术检查通过已授权的项目内脚本和宿主生图推进，不以程序变形、静图、切片数或空映射抵动作完成。

[当前详细状态](docs/current-delivery-status.md) · [总预览](previews/index.html) · [UI预览](previews/ui/index.html) · [卡图预览](previews/cards/index.html) · [局部正式资源入口](delivery/README.md) · [正式Logo](delivery/branding/README.md) · [特效播放](previews/fx/index.html)

[总清单JSON](records/art-inventory.json) · [总清单CSV](records/art-inventory.csv) · [UI清单](docs/ui-inventory.md) · [动作生产合同](docs/action-production.md) · [资源规格](docs/resource-specifications.md) · [Unity交接](docs/unity-handoff.md)

[来源与历史关联](docs/image-reference-associations.md) · [逐图来源索引](records/image-provenance-index.json) · [规则快照](records/reference-rule-snapshot.json) · [历史边界事件](logs/boundary-incident.json) · [图像配置](config/image-generation.json) · [型号证据边界](docs/model-evidence-audit.md)。历史记录按当时事实保留，当前路径和保存授权以本页为准。
