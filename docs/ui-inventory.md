# UI功能与状态清单

更新 2026-11-04T17:04:04.829516+00:00。53系统与248状态，画布1920×1080。布局通过248张，静态美术通过181张，完整系统通过35个。 [状态清单](../delivery/ui/screen-manifest.json) · [CSV](../records/ui-inventory.csv) · [UI检视](../previews/ui/index.html)

启动→更新/公告→登录/地区/资料→主厅；主厅连接收藏/构筑、模式/匹配/换牌/战斗/结算、教学、商店/开包、任务/成就/排行/签到、好友/聊天/邮件、设置/帮助。新增卡组管理7状态和好友申请5状态已单列；后手换牌、法术/法器详情与设置选择器已覆盖。

| ID | 系统 | 状态 | 静态通过/要求 | 未完成原画依赖 |
|---|---|---|---:|---|
| ui-001 | 启动 | default | 0/1 | scene-01 |
| ui-002 | 更新与维护 | checking / progress / complete / network_error / maintenance / unsupported | 0/6 | scene-03 |
| ui-003 | 公告列表 | list / selected / empty / error | 4/4 | 无缺失依赖；Unity待验证 |
| ui-004 | 登录 | default / submitting / failure / agreement_required | 0/4 | scene-01 |
| ui-005 | 地区选择 | list / selected / maintenance | 3/3 | 无缺失依赖；Unity待验证 |
| ui-006 | 账号资料创建 | editing / invalid_name / avatar_select / confirm / success | 5/5 | 无缺失依赖；Unity待验证 |
| ui-007 | 账号资料 | default / edit / avatar_select / error | 4/4 | 无缺失依赖；Unity待验证 |
| ui-008 | 主厅 | default / new_player / reward_badge | 0/3 | scene-02 |
| ui-009 | 英雄与流派选择 | list / selected / locked / unlock_detail | 4/4 | 无缺失依赖；Unity待验证 |
| ui-010 | 卡牌收藏 | list / filtered / search_empty / not_owned / error | 5/5 | 无缺失依赖；Unity待验证 |
| ui-011 | 卡牌详情 | owned / not_owned / token / rarity / craftable / insufficient / spell_owned / relic_owned | 8/8 | 无缺失依赖；Unity待验证 |
| ui-012 | 合成确认 | confirm / insufficient / pending / success / failure | 5/5 | 无缺失依赖；Unity待验证 |
| ui-013 | 分解确认 | confirm / protected / pending / success / failure | 5/5 | 无缺失依赖；Unity待验证 |
| ui-014 | 卡组列表 | list / empty / selected / limit_reached | 4/4 | 无缺失依赖；Unity待验证 |
| ui-015 | 卡组编辑 | editing / full / incomplete / copy_limit / hero_conflict / unsaved | 6/6 | 无缺失依赖；Unity待验证 |
| ui-016 | 卡组检查弹窗 | valid / missing_cards / invalid_count / incompatible | 4/4 | 无缺失依赖；Unity待验证 |
| ui-017 | 对战模式 | casual / ranked / practice / locked | 4/4 | 无缺失依赖；Unity待验证 |
| ui-018 | 匹配 | searching / cancel / found / timeout / network_error | 5/5 | 无缺失依赖；Unity待验证 |
| ui-019 | 对手介绍 | default | 0/1 | scene-03 |
| ui-020 | 起手换牌 | selecting / selected / confirmed / waiting / second_player | 5/5 | 无缺失依赖；Unity待验证 |
| ui-021 | 对战主界面 | player_turn / opponent_turn / resource_shortage / hand_full / board_full / turn_timeout / fatigue | 0/7 | board-01-background、board-01-foreground、board-01-props、board-01-table |
| ui-022 | 对战目标选择 | valid / invalid / cancel | 0/3 | board-01-background、board-01-foreground、board-01-props、board-01-table |
| ui-023 | 对战选择卡牌 | three_choices / selected / confirm | 0/3 | board-01-background、board-01-foreground、board-01-props、board-01-table |
| ui-024 | 战斗记录 | list / expanded / empty | 0/3 | board-01-background、board-01-foreground、board-01-props、board-01-table |
| ui-025 | 战斗菜单 | default / concede_confirm | 2/2 | 无缺失依赖；Unity待验证 |
| ui-026 | 对战结算 | victory / defeat / draw / rank_up / rank_down / reward | 0/6 | scene-06 |
| ui-027 | 教学关卡图 | available / locked / completed | 0/3 | lesson-prop-01、lesson-prop-02、lesson-prop-03、lesson-prop-04、lesson-prop-05、lesson-prop-06、scene-04 |
| ui-028 | 教学关卡详情 | unlocked / locked / completed / replay | 0/4 | 无缺失依赖；Unity待验证 |
| ui-029 | 商店列表 | list / selected / sold_out / empty / error | 2/5 | pack-01 |
| ui-030 | 商品详情 | available / limited / owned / insufficient | 0/4 | pack-01 |
| ui-031 | 购买确认 | confirm / insufficient / pending / success / failure | 0/5 | pack-01 |
| ui-032 | 牌包仓库 | list / empty / selected | 1/3 | pack-01 |
| ui-033 | 开包 | sealed / opening / reveal / skip | 0/4 | pack-01、scene-05 |
| ui-034 | 开包结果 | five_cards / new_card / duplicate / rarity_highlight | 4/4 | 无缺失依赖；Unity待验证 |
| ui-035 | 任务列表 | daily / weekly / progress / claimable / claimed / empty | 6/6 | 无缺失依赖；Unity待验证 |
| ui-036 | 任务详情 | progress / completed / claimed / expired | 4/4 | 无缺失依赖；Unity待验证 |
| ui-037 | 成就 | categories / progress / claimable / claimed / locked | 5/5 | 无缺失依赖；Unity待验证 |
| ui-038 | 排行 | list / self / unranked / loading / error | 5/5 | 无缺失依赖；Unity待验证 |
| ui-039 | 赛季奖励 | progress / preview / claimable / claimed | 4/4 | 无缺失依赖；Unity待验证 |
| ui-040 | 好友列表 | online / offline / empty / search / search_empty / blocked | 6/6 | 无缺失依赖；Unity待验证 |
| ui-041 | 好友资料 | default / online / offline / challenge_unavailable | 4/4 | 无缺失依赖；Unity待验证 |
| ui-042 | 好友申请与约战 | incoming / outgoing / accepted / declined / expired / busy / friend_request_incoming / friend_request_outgoing / friend_request_accepted / friend_request_declined / friend_request_expired | 11/11 | 无缺失依赖；Unity待验证 |
| ui-043 | 聊天 | conversation / empty / sending / send_failure / muted | 5/5 | 无缺失依赖；Unity待验证 |
| ui-044 | 邮件列表 | unread / read / reward / claimed / expired / empty | 6/6 | 无缺失依赖；Unity待验证 |
| ui-045 | 邮件详情 | attachment / notification / claimable / claimed / expired / claim_error | 6/6 | 无缺失依赖；Unity待验证 |
| ui-046 | 设置 | sound / graphics / controls / language / confirm_reset | 5/5 | 无缺失依赖；Unity待验证 |
| ui-047 | 帮助与规则 | categories / article / search / no_results | 4/4 | 无缺失依赖；Unity待验证 |
| ui-048 | 新手引导 | highlight / dialogue / gesture / completed / skip_confirm | 0/5 | board-01-background、board-01-foreground、board-01-props、board-01-table |
| ui-049 | 断线与重连 | lost / reconnecting / restored / failed / opponent_left | 5/5 | 无缺失依赖；Unity待验证 |
| ui-050 | 通用弹窗 | info / confirm_cancel / quantity / condition_shortage / locked / error / success / option_select | 8/8 | 无缺失依赖；Unity待验证 |
| ui-051 | 通用通知 | toast / badge / reward_toast / network_banner / loading | 5/5 | 无缺失依赖；Unity待验证 |
| ui-052 | 七日签到 | available / claimable / claimed / missed / all_complete | 5/5 | 无缺失依赖；Unity待验证 |
| ui-053 | 卡组管理 | menu / rename / invalid_name / copy / limit_reached / delete_confirm / deleted | 7/7 | 无缺失依赖；Unity待验证 |

## 设计与运行的边界

整屏PNG是视觉布局与状态表达。控件资源、中文文本区域、字体/字号/色值/对齐、精确资源引用与设计跳转在各自layout.json；动态卡牌/筛选/数量通过dataBinding记录。仅与展示数据精确对应的跳转有nextDesignState，不能把切换示例图当作实际筛选或业务实现。

67个状态保留 in_review。完成专用图后需采用到对应画面并目检，画面与依赖SHA登记在 `records/ui-native-replacements-accepted.json`。功能联调留待Unity下一阶段。
