# 孙悟空 enter 完整候选接续

完整包：`delivery/animations/classic-xiyou-sunwukong/front3q/enter/runtime-v3/animation.json`；审核预览：`delivery/animations/classic-xiyou-sunwukong/front3q/enter/runtime-v3/previews/index.html`。原生独立新绘6张，时序[80, 80, 80, 120, 100, 100]ms，总560ms，loop=False，事件[{'name': 'custom:reveal', 'atMs': 240}]。

逐图实际参考图绝对路径、用途、提示词及回执：`records/continuation-20261127/sunwukong-enter-v3-reference-list.md` 与 `records/continuation-20261127/sunwukong-enter-v3-reference-list.json`。每call前实际view_image母图，同一路径实际referenced_image_paths输入；返回同exec保存byte-identical源PNG、generation、receipt与successcall。内置image_gen；实际model/quality未披露null。无参考拼图。

唯一PRIMARY：`E:\work\lingfu-duiyi-art\classic-expansion-20261129\sunwukong-master-v1\source.png`。用途：用户已批准金猴身份、金箍无羽冠、红巾金玉甲白裤青带、画面左解剖右手一根完整红金如意棒、画面右空左手和完整卷金尾，以及道家Q版软绘风格。

1254原生RGBA只统一alpha≤8清理并加45px透明边到1344，scale1。boot-only根[637,1196]→[682,1241]为元数据；无逐帧平移、旋转、缩放、镜像、复制、反放或鞋底吸附。atlas固定单元无trim；四GIF为512/128明暗原时序预览。

实际查看native明暗contact、1:1靴底grid和交付512/128contact：True。未GUI观看原速整段，不声称原速验收；userReviewConfirmed=false，Unitynot_started，releaseReady=false。

技术核验：`qa/continuation-20261127/sunwukong-enter-runtime-v3-final-verification.json`；精确文件和SHA：`records/continuation-20261127/sunwukong-enter-v3-owned-files.json`。Git和总索引由主窗口统一保存/Push，本工作者未操作。

## 实际观察

实际查看runtime-v3原生明暗contact与1:1靴底grid：保持六张gather→prepare→present→reveal→recover→ready。原第6帧宽幅晕染已由v2独立背景精修解决，保留6v2。主窗口授权额外针对第2帧脚位精准重绘，实际逐一打开并输入已批准母图、2v1编辑目标、1v1邻帧上下文；原2v1、6v1及runtime-v2/旧包全部保留。2v2仍为抬眼/空左手prepare，金猴脸、金箍无羽冠、单红金棒/完整卷尾和道家Q版材质一致。

runtime-v3实际1:1观察：右靴proxy从2v1=872.5改为2v2=771.5，未完全命中785–815目标（比下限左13.5px）。前段785→771.5仅13.5px，原87.5px大跳已明显改善；其后771.5→811.5仍40px恢复，左靴463.5接近邻帧442.5/466；鞋底Y1196/1193，足体完整且无程序平移缩放。2v2有效alpha边界>=51px，6v2保持去晕染结果。当前不再存在原87.5/61px突跳，剩余足位变化需原速审查，不自授根点锁定或动作通过。

## 全部WARN（原值）

```json
{
  "id": "enter_residual_boot_support_recovery_after_targeted_redraw",
  "severity": "review_required",
  "frames": [
    1,
    2,
    3
  ],
  "rightBootProxyX": [
    785,
    771.5,
    811.5
  ],
  "masterRightBootProxyX": 816.5,
  "requestedFrame2Range": [
    785,
    815
  ],
  "note": "真实重绘将原大跳87.5px减为13.5px，但frame2落点仍比目标下限左13.5px，随后40px脚位恢复。原速审核脚滑及屈膝站姿衔接；不以metadata或程序对齐隐藏变化。"
}
```

```json
{
  "id": "originalspeed_enter_action_not_visually_reviewed",
  "severity": "review_required",
  "note": "560ms六帧原生/交付静态contact已看，尚未GUI观看原速整段；Unity未验证，未自授通过。"
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 1,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/classic-xiyou-sunwukong/front3q/enter/source/frame-01-v1.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 2,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/classic-xiyou-sunwukong/front3q/enter/source/frame-02-v2.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 3,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/classic-xiyou-sunwukong/front3q/enter/source/frame-03-v1.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 4,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/classic-xiyou-sunwukong/front3q/enter/source/frame-04-v1.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 5,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/classic-xiyou-sunwukong/front3q/enter/source/frame-05-v1.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 6,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/classic-xiyou-sunwukong/front3q/enter/source/frame-06-v2.png"
  ]
}
```

