# 剩余静态美术及接续工作

核对时间：2026-11-30T07:00:18.023389+00:00。项目：`E:\work\lingfu-duiyi-art`。

这是盘上清单、生成记录、图片尺寸和UI加工依赖的静态快照；没有生成/编辑图片，没有改变验收或共享清单。清单统计仍是建议首发范围，游戏源码和Unity接入未验证。

剩余 **63行 / 115个静态用途**；动作独立计为 **14/456**，尚余442项。

|类别|未验收用途|
|---|---:|
|ui-screen|67|
|board-layer|24|
|scene-background|6|
|map-prop|9|
|character-master|9|

|UI接续性质|状态数|
|---|---:|
|blocked_by_native_asset|49|
|embedded_art_pending_screen_user_review|18|

`existing_art_needs_adoption`是已有通过素材尚未在加工记录中确认使用当前文件；`embedded_art_pending_screen_user_review`是已嵌入当前素材但整屏用户审查仍待完成。两类均不能通过素材存在自动验收。

9行的已记录原生来源不足目标。正式目标文件不存在的未验收用途：39；连已记录来源/实际图都不存在：21。残留正式文件和候选图不等于当前验收完成。

## 可独立开工顺序

1. UI采用与复审：先处理已通过的pack-01对14个商店/商品/购买/仓库状态的替换证据，教学详情4状态已嵌母图，推进整屏用户复审；开包4状态还依赖scene-05。不要重新生成已通过牌包。
2. 第一棋盘：board-01的4层共同解除21个UI状态依赖；背景v1/v2均只有1672×941，低于1920×1080，不可放大冒充原生。补齐桌面、前景、交互道具，进行14灵侍+双方英雄+HUD叠放检查。
3. 独立展示背景可并行：scene-03关联7个UI状态、scene-06关联6个、scene-01关联5个、scene-05关联4个、scene-02关联3个；每张均1920×1080原生，不烘焙动态文案。
4. 教学路线：scene-04加lesson-prop-01四状态及其他5个道具用途，共1张底图+9个道具用途，关联教学地图3状态。各PNG保持独立，节点/路径/锁印/完成印/光环/奖励箱分别检查。
5. 其余五棋盘可按包独立制作：每包background/table/foreground/props共4层，保持一致槽位；现有5张背景均需原生尺寸补足。
6. 未过母图（若仍列在下表）由当前负责者继续修复；静态通过后再解锁该实体动作。全体442项剩余动作另按action-contract执行，不包含在115个静态用途内。

## UI依赖影响（按实际表）

|依赖|名称|素材现在通过|影响UI状态|仍被旧字段列未完成|已嵌当前SHA|
|---|---|---|---:|---:|---:|
|scene-01|登录仙山牌亭|False|5|0|0|
|scene-03|加载纸鹤云海|False|7|0|0|
|scene-02|主厅云台牌阁|False|3|0|0|
|board-01-background|天游道院远景背景|False|21|0|0|
|board-01-table|天游道院对战桌面|False|21|0|0|
|board-01-foreground|天游道院前景遮挡|False|21|0|0|
|board-01-props|天游道院交互装饰|False|21|0|0|
|scene-06|结算云纹底景|False|6|0|0|
|rank-03|筑基段位徽章|True|1|0|1|
|rank-02|炼气段位徽章|True|1|0|1|
|scene-04|六节点教学路线|False|3|0|0|
|lesson-prop-01|关卡节点|False|3|0|0|
|lesson-prop-02|路径线|False|3|0|0|
|lesson-prop-03|锁定封印|False|3|0|0|
|lesson-prop-04|完成玉印|False|3|0|0|
|lesson-prop-05|当前节点光环|False|3|0|0|
|lesson-prop-06|关卡奖励箱|False|3|0|0|
|master-enemy-01|守门小道教学敌手母图|True|3|0|3|
|master-enemy-02|竹影剑客教学敌手母图|True|1|0|1|
|pack-01|基础牌包|True|18|4|14|
|scene-05|开包玉台|False|4|0|0|

## 所有未验收静态用途

规格、源图、正式/实际路径、缺失、候选文件及每项QA完整信息见同批JSON。以下路径均是清单目标；缺失标记不会生成虚假可点击链接。

|ID / 名称|状态|目标尺寸/Alpha|制作/验收|正式文件|实际文件|接续性质|
|---|---|---|---|---|---|---|
|ui-001 · 启动|default|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\startup.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\screens\startup.png` (存在)|blocked_by_native_asset|
|ui-002 · 更新与维护|checking|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\updater--checking.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\screens\updater--checking.png` (存在)|blocked_by_native_asset|
|ui-002 · 更新与维护|progress|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\updater--progress.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\screens\updater--progress.png` (存在)|blocked_by_native_asset|
|ui-002 · 更新与维护|complete|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\updater--complete.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\screens\updater--complete.png` (存在)|blocked_by_native_asset|
|ui-002 · 更新与维护|network_error|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\updater--network_error.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\screens\updater--network_error.png` (存在)|blocked_by_native_asset|
|ui-002 · 更新与维护|maintenance|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\updater--maintenance.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\screens\updater--maintenance.png` (存在)|blocked_by_native_asset|
|ui-002 · 更新与维护|unsupported|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\updater--unsupported.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\screens\updater--unsupported.png` (存在)|blocked_by_native_asset|
|ui-004 · 登录|default|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\login.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\screens\login.png` (存在)|blocked_by_native_asset|
|ui-004 · 登录|submitting|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\login--submitting.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\screens\login--submitting.png` (存在)|blocked_by_native_asset|
|ui-004 · 登录|failure|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\login--failure.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\screens\login--failure.png` (存在)|blocked_by_native_asset|
|ui-004 · 登录|agreement_required|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\login--agreement_required.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\screens\login--agreement_required.png` (存在)|blocked_by_native_asset|
|ui-008 · 主厅|default|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\hall.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\screens\hall.png` (存在)|blocked_by_native_asset|
|ui-008 · 主厅|new_player|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\hall--new_player.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\screens\hall--new_player.png` (存在)|blocked_by_native_asset|
|ui-008 · 主厅|reward_badge|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\hall--reward_badge.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\screens\hall--reward_badge.png` (存在)|blocked_by_native_asset|
|ui-019 · 对手介绍|default|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\versus.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\screens\versus.png` (存在)|blocked_by_native_asset|
|ui-021 · 对战主界面|player_turn|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\battle--player_turn.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\screens\battle--player_turn.png` (存在)|blocked_by_native_asset|
|ui-021 · 对战主界面|opponent_turn|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\battle--opponent_turn.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\screens\battle--opponent_turn.png` (存在)|blocked_by_native_asset|
|ui-021 · 对战主界面|resource_shortage|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\battle--resource_shortage.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\screens\battle--resource_shortage.png` (存在)|blocked_by_native_asset|
|ui-021 · 对战主界面|hand_full|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\battle--hand_full.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\screens\battle--hand_full.png` (存在)|blocked_by_native_asset|
|ui-021 · 对战主界面|board_full|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\battle--board_full.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\screens\battle--board_full.png` (存在)|blocked_by_native_asset|
|ui-021 · 对战主界面|turn_timeout|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\battle--turn_timeout.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\screens\battle--turn_timeout.png` (存在)|blocked_by_native_asset|
|ui-021 · 对战主界面|fatigue|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\battle--fatigue.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\screens\battle--fatigue.png` (存在)|blocked_by_native_asset|
|ui-022 · 对战目标选择|valid|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\targeting--valid.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\screens\targeting--valid.png` (存在)|blocked_by_native_asset|
|ui-022 · 对战目标选择|invalid|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\targeting--invalid.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\screens\targeting--invalid.png` (存在)|blocked_by_native_asset|
|ui-022 · 对战目标选择|cancel|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\targeting--cancel.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\screens\targeting--cancel.png` (存在)|blocked_by_native_asset|
|ui-023 · 对战选择卡牌|three_choices|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\choice--three_choices.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\screens\choice--three_choices.png` (存在)|blocked_by_native_asset|
|ui-023 · 对战选择卡牌|selected|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\choice--selected.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\screens\choice--selected.png` (存在)|blocked_by_native_asset|
|ui-023 · 对战选择卡牌|confirm|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\choice--confirm.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\screens\choice--confirm.png` (存在)|blocked_by_native_asset|
|ui-024 · 战斗记录|list|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\battle_history--list.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\screens\battle_history--list.png` (存在)|blocked_by_native_asset|
|ui-024 · 战斗记录|expanded|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\battle_history--expanded.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\screens\battle_history--expanded.png` (存在)|blocked_by_native_asset|
|ui-024 · 战斗记录|empty|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\battle_history--empty.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\screens\battle_history--empty.png` (存在)|blocked_by_native_asset|
|ui-026 · 对战结算|victory|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\battle_result--victory.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\screens\battle_result--victory.png` (存在)|blocked_by_native_asset|
|ui-026 · 对战结算|defeat|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\battle_result--defeat.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\screens\battle_result--defeat.png` (存在)|blocked_by_native_asset|
|ui-026 · 对战结算|draw|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\battle_result--draw.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\screens\battle_result--draw.png` (存在)|blocked_by_native_asset|
|ui-026 · 对战结算|rank_up|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\battle_result--rank_up.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\screens\battle_result--rank_up.png` (存在)|blocked_by_native_asset|
|ui-026 · 对战结算|rank_down|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\battle_result--rank_down.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\screens\battle_result--rank_down.png` (存在)|blocked_by_native_asset|
|ui-026 · 对战结算|reward|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\battle_result--reward.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\screens\battle_result--reward.png` (存在)|blocked_by_native_asset|
|ui-027 · 教学关卡图|available|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\lesson_map--available.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\screens\lesson_map--available.png` (存在)|blocked_by_native_asset|
|ui-027 · 教学关卡图|locked|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\lesson_map--locked.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\screens\lesson_map--locked.png` (存在)|blocked_by_native_asset|
|ui-027 · 教学关卡图|completed|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\lesson_map--completed.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\screens\lesson_map--completed.png` (存在)|blocked_by_native_asset|
|ui-028 · 教学关卡详情|unlocked|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\lesson_detail--unlocked.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\screens\lesson_detail--unlocked.png` (存在)|embedded_art_pending_screen_user_review|
|ui-028 · 教学关卡详情|locked|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\lesson_detail--locked.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\screens\lesson_detail--locked.png` (存在)|embedded_art_pending_screen_user_review|
|ui-028 · 教学关卡详情|completed|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\lesson_detail--completed.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\screens\lesson_detail--completed.png` (存在)|embedded_art_pending_screen_user_review|
|ui-028 · 教学关卡详情|replay|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\lesson_detail--replay.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\screens\lesson_detail--replay.png` (存在)|embedded_art_pending_screen_user_review|
|ui-029 · 商店列表|list|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\shop--list.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\candidates\continuation-20261127\pack-adoption-v1\ui-029--list.png` (存在)|embedded_art_pending_screen_user_review|
|ui-029 · 商店列表|selected|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\shop--selected.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\candidates\continuation-20261127\pack-adoption-v1\ui-029--selected.png` (存在)|embedded_art_pending_screen_user_review|
|ui-029 · 商店列表|sold_out|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\shop--sold_out.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\candidates\continuation-20261127\pack-adoption-v1\ui-029--sold_out.png` (存在)|embedded_art_pending_screen_user_review|
|ui-030 · 商品详情|available|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\product_detail--available.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\candidates\continuation-20261127\pack-adoption-v1\ui-030--available.png` (存在)|embedded_art_pending_screen_user_review|
|ui-030 · 商品详情|limited|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\product_detail--limited.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\candidates\continuation-20261127\pack-adoption-v1\ui-030--limited.png` (存在)|embedded_art_pending_screen_user_review|
|ui-030 · 商品详情|owned|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\product_detail--owned.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\candidates\continuation-20261127\pack-adoption-v1\ui-030--owned.png` (存在)|embedded_art_pending_screen_user_review|
|ui-030 · 商品详情|insufficient|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\product_detail--insufficient.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\candidates\continuation-20261127\pack-adoption-v1\ui-030--insufficient.png` (存在)|embedded_art_pending_screen_user_review|
|ui-031 · 购买确认|confirm|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\purchase--confirm.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\candidates\continuation-20261127\pack-adoption-v1\ui-031--confirm.png` (存在)|embedded_art_pending_screen_user_review|
|ui-031 · 购买确认|insufficient|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\purchase--insufficient.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\candidates\continuation-20261127\pack-adoption-v1\ui-031--insufficient.png` (存在)|embedded_art_pending_screen_user_review|
|ui-031 · 购买确认|pending|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\purchase--pending.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\candidates\continuation-20261127\pack-adoption-v1\ui-031--pending.png` (存在)|embedded_art_pending_screen_user_review|
|ui-031 · 购买确认|success|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\purchase--success.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\candidates\continuation-20261127\pack-adoption-v1\ui-031--success.png` (存在)|embedded_art_pending_screen_user_review|
|ui-031 · 购买确认|failure|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\purchase--failure.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\candidates\continuation-20261127\pack-adoption-v1\ui-031--failure.png` (存在)|embedded_art_pending_screen_user_review|
|ui-032 · 牌包仓库|list|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\pack_inventory--list.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\candidates\continuation-20261127\pack-adoption-v1\ui-032--list.png` (存在)|embedded_art_pending_screen_user_review|
|ui-032 · 牌包仓库|selected|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\pack_inventory--selected.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\candidates\continuation-20261127\pack-adoption-v1\ui-032--selected.png` (存在)|embedded_art_pending_screen_user_review|
|ui-033 · 开包|sealed|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\pack_open--sealed.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\screens\pack_open--sealed.png` (存在)|blocked_by_native_asset|
|ui-033 · 开包|opening|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\pack_open--opening.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\screens\pack_open--opening.png` (存在)|blocked_by_native_asset|
|ui-033 · 开包|reveal|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\pack_open--reveal.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\screens\pack_open--reveal.png` (存在)|blocked_by_native_asset|
|ui-033 · 开包|skip|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\pack_open--skip.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\screens\pack_open--skip.png` (存在)|blocked_by_native_asset|
|ui-048 · 新手引导|highlight|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\tutorial--highlight.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\screens\tutorial--highlight.png` (存在)|blocked_by_native_asset|
|ui-048 · 新手引导|dialogue|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\tutorial--dialogue.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\screens\tutorial--dialogue.png` (存在)|blocked_by_native_asset|
|ui-048 · 新手引导|gesture|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\tutorial--gesture.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\screens\tutorial--gesture.png` (存在)|blocked_by_native_asset|
|ui-048 · 新手引导|completed|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\tutorial--completed.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\screens\tutorial--completed.png` (存在)|blocked_by_native_asset|
|ui-048 · 新手引导|skip_confirm|[1920, 1080] / False|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\ui\screens\tutorial--skip_confirm.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\ui\screens\tutorial--skip_confirm.png` (存在)|blocked_by_native_asset|
|board-01-background · 天游道院远景背景|default|[1920, 1080] / False|generated / pending_native_resolution_and_layers|`E:\work\lingfu-duiyi-art\delivery\scenes\board-01\background.png` (缺失)|`E:\work\lingfu-duiyi-art\art\scenes\board-01-background-v1.png` (存在)|native_resolution_and_layer_review|
|board-01-table · 天游道院对战桌面|default|[1920, 1080] / True|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\scenes\board-01\table.png` (缺失)|`E:\work\lingfu-duiyi-art\art\scenes\board-01-table-v1.png` (存在)|native_resolution_and_layer_review|
|board-01-foreground · 天游道院前景遮挡|default|[1920, 1080] / True|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\scenes\board-01\foreground.png` (缺失)|`E:\work\lingfu-duiyi-art\art\scenes\board-01-foreground-v3.png` (存在)|native_resolution_and_layer_review|
|board-01-props · 天游道院交互装饰|default|[1920, 1080] / True|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\scenes\board-01\props.png` (缺失)|`E:\work\lingfu-duiyi-art\art\scenes\board-01-props-v1.png` (存在)|native_resolution_and_layer_review|
|board-02-background · 桃溪渡远景背景|default|[1920, 1080] / False|generated / pending_native_resolution_and_layers|`E:\work\lingfu-duiyi-art\delivery\scenes\board-02\background.png` (缺失)|`E:\work\lingfu-duiyi-art\art\scenes\board-02-background-v1.png` (存在)|native_resolution_and_layer_review|
|board-02-table · 桃溪渡对战桌面|default|[1920, 1080] / True|not_started / not_reviewed|`E:\work\lingfu-duiyi-art\delivery\scenes\board-02\table.png` (缺失)|`未记录` (缺失/未记录)|not_produced|
|board-02-foreground · 桃溪渡前景遮挡|default|[1920, 1080] / True|not_started / not_reviewed|`E:\work\lingfu-duiyi-art\delivery\scenes\board-02\foreground.png` (缺失)|`未记录` (缺失/未记录)|not_produced|
|board-02-props · 桃溪渡交互装饰|default|[1920, 1080] / True|not_started / not_reviewed|`E:\work\lingfu-duiyi-art\delivery\scenes\board-02\props.png` (缺失)|`未记录` (缺失/未记录)|not_produced|
|board-03-background · 竹海丹房远景背景|default|[1920, 1080] / False|generated / pending_native_resolution_and_layers|`E:\work\lingfu-duiyi-art\delivery\scenes\board-03\background.png` (缺失)|`E:\work\lingfu-duiyi-art\art\scenes\board-03-background-v1.png` (存在)|native_resolution_and_layer_review|
|board-03-table · 竹海丹房对战桌面|default|[1920, 1080] / True|not_started / not_reviewed|`E:\work\lingfu-duiyi-art\delivery\scenes\board-03\table.png` (缺失)|`未记录` (缺失/未记录)|not_produced|
|board-03-foreground · 竹海丹房前景遮挡|default|[1920, 1080] / True|not_started / not_reviewed|`E:\work\lingfu-duiyi-art\delivery\scenes\board-03\foreground.png` (缺失)|`未记录` (缺失/未记录)|not_produced|
|board-03-props · 竹海丹房交互装饰|default|[1920, 1080] / True|not_started / not_reviewed|`E:\work\lingfu-duiyi-art\delivery\scenes\board-03\props.png` (缺失)|`未记录` (缺失/未记录)|not_produced|
|board-04-background · 云台雷阁远景背景|default|[1920, 1080] / False|generated / pending_native_resolution_and_layers|`E:\work\lingfu-duiyi-art\delivery\scenes\board-04\background.png` (缺失)|`E:\work\lingfu-duiyi-art\art\scenes\board-04-background-v1.png` (存在)|native_resolution_and_layer_review|
|board-04-table · 云台雷阁对战桌面|default|[1920, 1080] / True|not_started / not_reviewed|`E:\work\lingfu-duiyi-art\delivery\scenes\board-04\table.png` (缺失)|`未记录` (缺失/未记录)|not_produced|
|board-04-foreground · 云台雷阁前景遮挡|default|[1920, 1080] / True|not_started / not_reviewed|`E:\work\lingfu-duiyi-art\delivery\scenes\board-04\foreground.png` (缺失)|`未记录` (缺失/未记录)|not_produced|
|board-04-props · 云台雷阁交互装饰|default|[1920, 1080] / True|not_started / not_reviewed|`E:\work\lingfu-duiyi-art\delivery\scenes\board-04\props.png` (缺失)|`未记录` (缺失/未记录)|not_produced|
|board-05-background · 霜松剑坪远景背景|default|[1920, 1080] / False|generated / pending_native_resolution_and_layers|`E:\work\lingfu-duiyi-art\delivery\scenes\board-05\background.png` (缺失)|`E:\work\lingfu-duiyi-art\art\scenes\board-05-background-v1.png` (存在)|native_resolution_and_layer_review|
|board-05-table · 霜松剑坪对战桌面|default|[1920, 1080] / True|not_started / not_reviewed|`E:\work\lingfu-duiyi-art\delivery\scenes\board-05\table.png` (缺失)|`未记录` (缺失/未记录)|not_produced|
|board-05-foreground · 霜松剑坪前景遮挡|default|[1920, 1080] / True|not_started / not_reviewed|`E:\work\lingfu-duiyi-art\delivery\scenes\board-05\foreground.png` (缺失)|`未记录` (缺失/未记录)|not_produced|
|board-05-props · 霜松剑坪交互装饰|default|[1920, 1080] / True|not_started / not_reviewed|`E:\work\lingfu-duiyi-art\delivery\scenes\board-05\props.png` (缺失)|`未记录` (缺失/未记录)|not_produced|
|board-06-background · 太虚星坛远景背景|default|[1920, 1080] / False|generated / pending_native_resolution_and_layers|`E:\work\lingfu-duiyi-art\delivery\scenes\board-06\background.png` (缺失)|`E:\work\lingfu-duiyi-art\art\scenes\board-06-background-v1.png` (存在)|native_resolution_and_layer_review|
|board-06-table · 太虚星坛对战桌面|default|[1920, 1080] / True|not_started / not_reviewed|`E:\work\lingfu-duiyi-art\delivery\scenes\board-06\table.png` (缺失)|`未记录` (缺失/未记录)|not_produced|
|board-06-foreground · 太虚星坛前景遮挡|default|[1920, 1080] / True|not_started / not_reviewed|`E:\work\lingfu-duiyi-art\delivery\scenes\board-06\foreground.png` (缺失)|`未记录` (缺失/未记录)|not_produced|
|board-06-props · 太虚星坛交互装饰|default|[1920, 1080] / True|not_started / not_reviewed|`E:\work\lingfu-duiyi-art\delivery\scenes\board-06\props.png` (缺失)|`未记录` (缺失/未记录)|not_produced|
|scene-01 · 登录仙山牌亭|default|[1920, 1080] / False|not_started / not_reviewed|`E:\work\lingfu-duiyi-art\delivery\scenes\login\background.png` (缺失)|`未记录` (缺失/未记录)|not_produced|
|scene-02 · 主厅云台牌阁|default|[1920, 1080] / False|not_started / not_reviewed|`E:\work\lingfu-duiyi-art\delivery\scenes\hall\background.png` (缺失)|`未记录` (缺失/未记录)|not_produced|
|scene-03 · 加载纸鹤云海|default|[1920, 1080] / False|not_started / not_reviewed|`E:\work\lingfu-duiyi-art\delivery\scenes\loading\background.png` (缺失)|`未记录` (缺失/未记录)|not_produced|
|scene-04 · 六节点教学路线|default|[1920, 1080] / False|not_started / not_reviewed|`E:\work\lingfu-duiyi-art\delivery\scenes\lesson_map\background.png` (缺失)|`未记录` (缺失/未记录)|not_produced|
|scene-05 · 开包玉台|default|[1920, 1080] / False|not_started / not_reviewed|`E:\work\lingfu-duiyi-art\delivery\scenes\pack\background.png` (缺失)|`未记录` (缺失/未记录)|not_produced|
|scene-06 · 结算云纹底景|default|[1920, 1080] / False|not_started / not_reviewed|`E:\work\lingfu-duiyi-art\delivery\scenes\result\background.png` (缺失)|`未记录` (缺失/未记录)|not_produced|
|lesson-prop-01 · 关卡节点|available|[256, 256] / True|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\scenes\lesson_map\prop-01--available.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\scenes\lesson_map\prop-01--available.png` (存在)|file_exists_unaccepted|
|lesson-prop-01 · 关卡节点|selected|[256, 256] / True|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\scenes\lesson_map\prop-01--selected.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\scenes\lesson_map\prop-01--selected.png` (存在)|file_exists_unaccepted|
|lesson-prop-01 · 关卡节点|locked|[256, 256] / True|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\scenes\lesson_map\prop-01--locked.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\scenes\lesson_map\prop-01--locked.png` (存在)|file_exists_unaccepted|
|lesson-prop-01 · 关卡节点|completed|[256, 256] / True|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\scenes\lesson_map\prop-01--completed.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\scenes\lesson_map\prop-01--completed.png` (存在)|file_exists_unaccepted|
|lesson-prop-02 · 路径线|default|[256, 256] / True|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\scenes\lesson_map\prop-02.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\scenes\lesson_map\prop-02.png` (存在)|file_exists_unaccepted|
|lesson-prop-03 · 锁定封印|default|[256, 256] / True|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\scenes\lesson_map\prop-03.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\scenes\lesson_map\prop-03.png` (存在)|file_exists_unaccepted|
|lesson-prop-04 · 完成玉印|default|[256, 256] / True|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\scenes\lesson_map\prop-04.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\scenes\lesson_map\prop-04.png` (存在)|file_exists_unaccepted|
|lesson-prop-05 · 当前节点光环|default|[256, 256] / True|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\scenes\lesson_map\prop-05.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\scenes\lesson_map\prop-05.png` (存在)|file_exists_unaccepted|
|lesson-prop-06 · 关卡奖励箱|default|[256, 256] / True|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\scenes\lesson_map\prop-06.png` (存在)|`E:\work\lingfu-duiyi-art\delivery\scenes\lesson_map\prop-06.png` (存在)|file_exists_unaccepted|
|master-classic-sanguo-guanyu · 关羽·经典人物扩展母图|default|[1344, 1344] / True|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\characters\classic-sanguo-guanyu\master.png` (缺失)|`E:\work\lingfu-duiyi-art\classic-expansion-20261129\guanyu-master-v1\master.png` (存在)|file_exists_unaccepted|
|master-classic-sanguo-zhangfei · 张飞·经典人物扩展母图|default|[1344, 1344] / True|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\characters\classic-sanguo-zhangfei\master.png` (缺失)|`E:\work\lingfu-duiyi-art\classic-expansion-20261129\zhangfei-master-v1\master.png` (存在)|file_exists_unaccepted|
|master-classic-sanguo-zhugeliang · 诸葛亮·经典人物扩展母图|default|[1344, 1344] / True|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\characters\classic-sanguo-zhugeliang\master.png` (缺失)|`E:\work\lingfu-duiyi-art\classic-expansion-20261129\zhugeliang-master-v1\master.png` (存在)|file_exists_unaccepted|
|master-classic-shuihu-linchong · 林冲·经典人物扩展母图|default|[1344, 1344] / True|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\characters\classic-shuihu-linchong\master.png` (缺失)|`E:\work\lingfu-duiyi-art\classic-expansion-20261129\linchong-master-v1\master.png` (存在)|file_exists_unaccepted|
|master-classic-shuihu-wusong · 武松·经典人物扩展母图|default|[1344, 1344] / True|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\characters\classic-shuihu-wusong\master.png` (缺失)|`E:\work\lingfu-duiyi-art\classic-expansion-20261129\wusong-master-v1\master.png` (存在)|file_exists_unaccepted|
|master-classic-shuihu-luzhishen · 鲁智深·经典人物扩展母图|default|[1344, 1344] / True|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\characters\classic-shuihu-luzhishen\master.png` (缺失)|`E:\work\lingfu-duiyi-art\classic-expansion-20261129\luzhishen-master-v1\master.png` (存在)|file_exists_unaccepted|
|master-classic-xiyou-sunwukong · 孙悟空·经典人物扩展母图|default|[1344, 1344] / True|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\characters\classic-xiyou-sunwukong\master.png` (缺失)|`E:\work\lingfu-duiyi-art\classic-expansion-20261129\sunwukong-master-v1\master.png` (存在)|file_exists_unaccepted|
|master-classic-xiyou-zhubajie · 猪八戒·经典人物扩展母图|default|[1344, 1344] / True|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\characters\classic-xiyou-zhubajie\master.png` (缺失)|`E:\work\lingfu-duiyi-art\classic-expansion-20261129\zhubajie-master-v1\master.png` (存在)|file_exists_unaccepted|
|master-classic-xiyou-tangsanzang · 唐僧·经典人物扩展母图|default|[1344, 1344] / True|processed / in_review|`E:\work\lingfu-duiyi-art\delivery\characters\classic-xiyou-tangsanzang\master.png` (缺失)|`E:\work\lingfu-duiyi-art\classic-expansion-20261129\tangsanzang-master-v1\master.png` (存在)|file_exists_unaccepted|

## 建议参考图（不是本次实际生成输入）

本次没有生成或编辑图片。以下仅为下一步建议，执行者仍须每次实际打开并作为图片输入；先选本项目已验收同类资源。公共原路径未挂载时需先找到并核对副本，不能宣称已经使用。

- `E:\work\lingfu-duiyi-art\references\art\mail-ui.png`：已存本项目通用层级、青玉/米白/暖金配色和手绘材质。当前存在；建议参考；本次只审计，未打开作为生成输入、未调用图像工具。
- `E:\work\lingfu-duiyi-art\references\art\team-ui.png`：已存本项目面板、圆润控件、布料与玉石材质。当前存在；建议参考；本次只审计，未打开作为生成输入、未调用图像工具。
- `E:\work\lingfu-duiyi-art\references\art\world-map.png`：地图画法和环境色；先核实副本是否存在。当前未找到；建议参考；本次只审计，未打开作为生成输入、未调用图像工具。
- `F:\work\image\designs\world-map-original-20260925\world-map-original.png`：公共环境参考：六棋盘和教学路线环境画法。当前存在；建议参考；本次只审计，未打开作为生成输入、未调用图像工具。
- `F:\work\image\designs\equipment-ui-20261009\tooltip-paper-source.png`：公共纸张参考：教学节点、纸质提示层。当前存在；建议参考；本次只审计，未打开作为生成输入、未调用图像工具。
- `E:\work\image\Forge_道家卡牌美术_20261029_021828\references\art\character-calligrapher-style.png`：公共人物参考：道家Q版比例及服饰；优先同项目验收角色。当前存在；建议参考；本次只审计，未打开作为生成输入、未调用图像工具。
- `E:\work\lingfu-duiyi-art\delivery\characters\hero-01\master.png`：项目已验收Q版角色全身比例、服饰与透明轮廓。当前存在；建议参考；本次只审计，未打开作为生成输入、未调用图像工具。
- `E:\work\lingfu-duiyi-art\delivery\cards\art\collectible-f03-minion-11.png`：醉葫芦仙母图身份、葫芦、服饰和持械侧。当前存在；建议参考；本次只审计，未打开作为生成输入、未调用图像工具。
- `E:\work\lingfu-duiyi-art\delivery\cards\art\collectible-f03-minion-13.png`：九转炉君母图身份、丹炉、服饰和轮廓。当前存在；建议参考；本次只审计，未打开作为生成输入、未调用图像工具。
