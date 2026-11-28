# 苏小铃 · 待机候选

状态为 `candidate_pending_user_review`。四张独立生成的呼吸/眨眼关键帧及导出包已具备，用户尚未审核确认，不增加已验收动作数量。未执行GUI代审或Unity验证。

打开 [1600毫秒原速循环与单轮播放器](previews/index.html)，或查看 [512浅底GIF](previews/idle-light-512.gif)、[512深底GIF](previews/idle-dark-512.gif)、[四帧明暗联系表](previews/contact-light-dark.png)。另有128像素明暗GIF，展示缩小后的实际显示尺寸。

| 帧 | 阶段 | 时长 |
|---|---|---:|
| 0 | 中性 | 500ms |
| 1 | 吸气 | 420ms |
| 2 | 自然眨眼 | 180ms |
| 3 | 呼气归位 | 500ms |

四帧均通过内置 `image_gen.imagegen` 独立绘制，身份输入为已验收苏小铃母图，每次实际传入同一母图与mail/team风格图。没有用受击候选作身份源，没有复制静图、倒放或用程序缩放/变形模拟呼吸。右手（画面左侧）保留两张符纸，左手（画面右侧）保持双指诀；动作变化集中在肩胸、袖折、眼睑与饰带。

源图原生1254×1254 RGBA，交付统一加45像素透明边到1344×1344，scale=1。只清除Alpha≤8的极弱残留，没有逐帧裁切、脚底吸附或尺度修正。根点 `[690,1250]` 是从苏小铃已验收母图及本批靴底网格观察得到的待审建议，非另一角色的根点。四帧靴底及站距差异约在10像素人工观察误差内；这不等于精确对齐或Unity接地验证。

[animation.json](animation.json)记录稳定合同ID `anim-hero-02-portrait-idle`、前向循环、逐帧时长、固定根点和来源链；[atlas.json](atlas.json)记录2720×2720图集的左上坐标、Unity左下坐标和Pivot。无旋转、无trim，全部图集切片逐像素一致。全身包不代替尚未制作的512方肖像派生。

逐图提示词位于项目根目录 `prompts/continuation-20261127/hero-02-idle`，源图及来源侧车位于 `animations/hero-02/front3q/idle/source`，真实工具回执位于 `records/continuation-20261127/hero-02-idle`。实际模型、质量和服务生成时间未披露，保留null；四个源图均没有sRGB/ICC标记，色彩编码未核实。

检查已覆盖四个独立源哈希、提示词与实际参考哈希、RGBA、可见轮廓边距、图集切回以及四个GIF的四帧和准确1600毫秒时长。循环自然度、第四帧回第一帧的细节变化、透明边与缩小可读性仍需用户实际播放审核。详情见项目根目录 `qa/continuation-20261127/hero-02-idle-candidate.json` 与 `hero-02-idle-registration.json`。
