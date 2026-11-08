# 来源与项目关联

本地项目：`D:/work/image/炉石卡牌独立项目_20261029_034724`。正式名灵符对弈；标识lingfu-duiyi。核实截点：2026-11-04T17:04:04.829516+00:00。当前功能、风格、动作方法与成果提交分别管理。

## 功能依据

用户明确没有GitHub地址，已授权按《炉石传说》常规双人回合制构筑卡牌范围推进并记录假设。地址/分支/提交未提供，`references/game`未克隆源码，不声称审计既有实现。[玩法研究](gameplay-research.md)保存公开官方功能资料；[首发合同](../config/content-scope.json)是本项目设计假设，非原作全部历史内容复刻。

## 原美术参考资料，只读

已实际阅读 `D:/work/image/AGENTS.md`、根README接手说明及其 `docs/WUXING_QITAN_HANDOFF.md`，`docs/QDAO_ART_DIRECTION.md`、`docs/IMAGE_MODEL_POLICY.md`、`config/image-generation.json`、`designs/README.md`、`docs/AI_DESIGN_TOOLS_SETUP.md`；邮件目录README/UI_SPEC和组队目录README。指定 `qdao_ui_redesign_v5/UI_SPEC.md` 当前缺失，未从旧Git恢复。旧任务进度、业务数据、主城地图尺寸/上传分工不继承为本项目合同。

| 原有路径 | 本项目位置/使用位置 | 关联类型与证据 |
|---|---|---|
| designs/mail-ui-v1/01-mail-event.png | references/art/mail-ui.png；Logo、UI、卡图、角色生成参考 | 风格参考；实际查看原图并在相应内置调用中实际附图，逐图记录引用SHA |
| designs/team-ui-v2/team-ui-v2.png | references/art/team-ui.png；同上 | 风格参考；实际查看，非只在提示词提及文件名 |
| designs/team-ui-v2/unity-slices/manifest.json及png | references/art/team-slices-source-manifest.json；delivery/ui/controls | 直接复用及改造；27个初始用途记录见records/ui-reuse.json，当前33类81状态见正式manifest。只在本项目修复原切片中的纸面拼接痕迹和状态，未回写来源 |
| 原AGENTS.md | references/art/root-AGENTS.source.md | 交接规则快照；来源/当前SHA见records/reference-rule-snapshot.json，不作为新增活动AGENTS文件 |

其他人物风格参考的实际路径与副本见 `references/art/character-style.png.processing.json`。后续图像加工和采用位置由 `records/image-provenance-index.json`、逐文件侧车与动作animation.json追溯，不将复用/裁切当作本项目新模型绘制。

原美术仓库当前本地origin配置为 `https://luyuacpp.visualstudio.com/image/_git/image`，它是Azure DevOps地址，不能称为已核实GitHub对应仓库。只读配置证据见 `records/art-reference-local-remote-evidence.json`；远端实际内容及历史来源均未核验。此地址不是本项目成果目标。早期失败clone触发共享FETCH_HEAD边界事件，保留 `logs/boundary-incident.json`，后续没有为补救而修改共享HEAD/index/refs，也未提交/推送。

## 动作方法来源

[agent-sprite-forge](https://github.com/0x0funky/agent-sprite-forge)，main固定提交 `5324342fdfab72430f4e9604f3fe427009f8596d`，上游0.4.0。完整clone未成功，HTTP只读取得13份必要文档及MIT许可，位于 `references/agent-sprite-forge`。已读README、generate2dsprite/video2dsprite说明、母图/动作规划/配准/导出/检查/已知限制；完整证据见 [工具核实](motion-reference-audit.md)。

关联类型为流程参考：母图身份锁定、每动作独立、固定画布、逐帧检查、实际速度、透明序列/图集/元数据。用户已改用直接几帧的标准2D方案，视频不是前置，不采用上游像素人物、默认尺寸、八方向或Godot接入证明。

## 字体与图像入口

Noto Sans SC来自Google Fonts官方固定提交 `6c1dbe27dcf7d817d4b62cec033ba77fa8e2a5ec`，未修改TTF及完整OFL许可在 `delivery/fonts`；来源 `records/font-source.json`。字体是授权直接使用，不是AI生成。Unity/TMP待验证。

本项目图像目标在 `config/image-generation.json` 维护。官方配置核实证据见 `docs/model-evidence-audit.md`。宿主管理入口未公开调用型号及画质，逐图保存目标、实参、返回证据和源图哈希。完整索引见 `records/image-provenance-index.json`。

## 成果目标

GitHub账号、目标地址、提交要求：待用户后续提供。当前本项目未初始化成果Git仓库，未commit/Push/发布，不能默认使用上级美术仓库远端。参考文档/完整工具或游戏源码克隆不混入正式运行交付；规则快照与两张风格参考按交接用途保留。
