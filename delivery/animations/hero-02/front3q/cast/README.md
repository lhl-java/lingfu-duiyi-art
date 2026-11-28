# 苏小铃 · 施法候选

`candidate_pending_user_review`：六张真实重绘关键姿势及导出包已具备，用户尚未确认，不增加已验收动作数量。未执行GUI代审或Unity验证。

打开 [720毫秒实速预览与单次播放器](previews/index.html)，或查看 [浅底GIF](previews/cast-light-512.gif)、[深底GIF](previews/cast-dark-512.gif)、[六帧联系表](previews/contact-light-dark.png)。另有128像素明暗GIF。预览GIF循环展示，交付动作是单次触发。

| 帧 | 阶段 | 时长 | 开始时间 |
|---|---|---:|---:|
| 0 | 预备 | 100ms | 0ms |
| 1 | 聚气 | 120ms | 100ms |
| 2 | 加强 | 100ms | 220ms |
| 3 | 释放 | 90ms | 320ms |
| 4 | 余势 | 140ms | 410ms |
| 5 | 收势 | 170ms | 550ms |

实际时长720毫秒，`custom:cast`事件在320毫秒、释放帧开始处。六帧分别调用宿主内置 `image_gen.imagegen`，每次重新查看并真实传入已验收苏小铃母图及mail/team主风格参考。双符始终在角色右手（画面左侧）握持，左手指诀随阶段变化；没有受击倒放、静图程序形变、抛符或复制姿势。此包只有角色动作，技能光效/粒子另行制作。

源图原生1254×1254 RGBA，统一透明加边45像素到1344×1344，scale=1；仅清Alpha≤8的极弱残留。根点建议 `[690,1250]` 来自苏小铃本身母图与本批靴底观察。原生强化/释放帧的站距有变化：画面左靴x约405–465，相比母图最大约70像素偏移，靴底整体差异约25像素。未逐帧吸附、平移、缩放掩盖这些变化；请重点审核动作接地感和体积连贯性。

[animation.json](animation.json)记录稳定合同ID `anim-hero-02-portrait-cast`、固定画布/根点/Pivot、帧序、时长、事件和来源；[atlas.json](atlas.json)记录4096×2736的3×2图集映射（左上与Unity左下坐标），无trim、无旋转。图集切片已逐像素核对，四个GIF均有六帧及准确逐帧时长。本全身候选不代替尚未制作的512方肖像派生。

逐图提示词位于项目根目录 `prompts/continuation-20261127/hero-02-cast`，源图和逐图真实来源位于 `animations/hero-02/front3q/cast/source`，回执位于 `records/continuation-20261127/hero-02-cast`。实际模型、质量、服务生成时间未披露，保留null。源图没有sRGB/ICC标记，色彩编码尚未核实。

用户实速审核、人物/手指细节、透明边、技能FX配合和Unity验证均未完成。详细技术记录、内部意见及风险见项目根目录 `qa/continuation-20261127/hero-02-cast-candidate.json` 与 `hero-02-cast-registration.json`。
