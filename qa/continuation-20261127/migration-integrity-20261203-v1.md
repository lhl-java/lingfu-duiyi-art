# 换机迁移完整性审计（暂停制作快照）

基线 `23a28e373d525870bc2a073d26b6caae26573eaa`；观察HEAD `23a28e373d525870bc2a073d26b6caae26573eaa`。本审计只写本JSON/MD，不生图、不改验收/源码、不操作Git写入或Push。

- 已跟踪PNG/GIF：3887，逐字节保持：True。
- 原57通过动作字典完全一致：True；当前通过 69，新增12仅v21/v22真实回执绑定。
- 新source：75，实际审计 75；完整新包13，缺帧WIP2，分开计数。
- 未解决不一致：0。

## 原01捕获例外

`records/continuation-20261127/taomujianling-hurt-frame01-capture-incident-v1.json` 明确保留sourceCopySameExec=false、后续exec恢复、原receipt.recordedAt被覆盖且原完整原字节不可得；原outputHint/最初错误路径/原ref/真实缓存与source SHA证据保留。此图为已弃用原生01-v1；当前hurt运行01-v2不沿用该例外。

## 完整新包与在制边界

- animations/classic-xiyou-sunwukong/front3q/attack：6帧/640ms，complete_accepted。
- animations/classic-xiyou-sunwukong/front3q/exit：6帧/560ms，complete_accepted。
- animations/classic-xiyou-tangsanzang/front3q/attack：6帧/640ms，complete_candidate_pending_human_review。
- animations/classic-xiyou-tangsanzang/front3q/enter：6帧/560ms，complete_accepted。
- animations/classic-xiyou-tangsanzang/front3q/exit：6帧/560ms，complete_candidate_pending_human_review。
- animations/collectible-f01-minion-05/front3q/attack：6帧/640ms，complete_candidate_pending_human_review。
- animations/collectible-f01-minion-05/front3q/enter：6帧/560ms，complete_candidate_pending_human_review。
- animations/collectible-f01-minion-05/front3q/hurt：4帧/400ms，complete_accepted。
- animations/collectible-f01-minion-06/front3q/enter：6帧/560ms，complete_candidate_pending_human_review。
- animations/collectible-f01-minion-06/front3q/hurt：4帧/400ms，complete_accepted。
- animations/collectible-f01-minion-06/front3q/idle：4帧/1600ms，complete_accepted。
- animations/collectible-f01-minion-07/front3q/hurt：4帧/400ms，complete_candidate_pending_human_review。
- animations/collectible-f01-minion-07/front3q/idle：4帧/1600ms，complete_candidate_pending_human_review。
- animations/collectible-f01-minion-05/front3q/exit：在制2/6帧，缺[3, 4, 5, 6]；无完整交付包。
- 霜眉剑师（collectible-f01-minion-07；白发老太，双手握鞘剑）· animations/collectible-f01-minion-07/front3q/enter：在制3/6帧，缺[4, 5, 6]；无完整交付包。

## 迁移依赖与范围

实际参考以项目内相对路径和SHA恢复；历史绝对外部缓存地址仅为生成来源证据，原生PNG已保存时不是恢复必需品。详细引用逐项记录见JSON。旧PUBLICATION_MANIFEST仍声明public，是历史发布信息，私有备份授权及远端核验由主窗口另行记录。忽略目录、上游clone与敏感文件名筛查范围见JSON；不扫描或输出凭据值。

## 真实不一致

未发现阻碍项目内恢复的未解决不一致；历史证据异常单列在下一节。

## 非阻塞历史证据异常

- `animations/collectible-f01-minion-01/front3q/enter/source/frame-02-v1.png` 的项目源图仍符合生成SHA且与基线字节一致；历史外部缓存 `C:\Users\luyua\.codex\generated_images\01a22c2a-9db2-7612-936c-ba92e7e549e2\exec-28c78c17-f533-49c8-b6af-e3368d262ccf.png` 为零填充失效文件，非恢复必需品，不能声称缓存仍相同。
- PUBLICATION_MANIFEST声明排除上游前缀，但基线已含17份LICENSE/文档/技能/下载证据镜像；当前该前缀新增文件0，未发现新clone混入。策略文字矛盾需主窗口明确。

本技术审计不代替用户视觉通过，不授予Unity完成或整款终版完成。
