> 历史 runtime-v2，已被 runtime-v3 替代；原始逐字节版本及渲染文件见 sunwukong-enter-v2-history-index.json。当前候选以规范 enter/active-selection.json 为准。

# 孙悟空 enter 完整候选接续

完整包：`delivery/animations/classic-xiyou-sunwukong/front3q/enter/animation.json`；审核预览：`delivery/animations/classic-xiyou-sunwukong/front3q/enter/previews/index.html`。原生独立新绘6张，时序[80, 80, 80, 120, 100, 100]ms，总560ms，loop=False，事件[{'name': 'custom:reveal', 'atMs': 240}]。

逐图实际参考图绝对路径、用途、提示词及回执：`records/continuation-20261127/sunwukong-enter-reference-list.md` 与 `records/continuation-20261127/sunwukong-enter-reference-list.json`。每call前实际view_image母图，同一路径实际referenced_image_paths输入；返回同exec保存byte-identical源PNG、generation、receipt与successcall。内置image_gen；实际model/quality未披露null。无参考拼图。

唯一PRIMARY：`E:\work\lingfu-duiyi-art\classic-expansion-20261129\sunwukong-master-v1\source.png`。用途：用户已批准金猴身份、金箍无羽冠、红巾金玉甲白裤青带、画面左解剖右手一根完整红金如意棒、画面右空左手和完整卷金尾，以及道家Q版软绘风格。

1254原生RGBA只统一alpha≤8清理并加45px透明边到1344，scale1。boot-only根[637,1196]→[682,1241]为元数据；无逐帧平移、旋转、缩放、镜像、复制、反放或鞋底吸附。atlas固定单元无trim；四GIF为512/128明暗原时序预览。

实际查看native明暗contact、1:1靴底grid和交付512/128contact：True。未GUI观看原速整段，不声称原速验收；userReviewConfirmed=false，Unitynot_started，releaseReady=false。

技术核验：`qa/continuation-20261127/sunwukong-enter-runtime-v2-final-verification.json`；精确文件和SHA：`records/continuation-20261127/sunwukong-enter-owned-files.json`。Git和总索引由主窗口统一保存/Push，本工作者未操作。

## 实际观察

实际查看runtime-v2原生明暗contact：六张从屈膝gather、抬眼prepare、空左掌present、自信reveal、收手recover到回稳ready，金猴脸/圆耳/金箍无羽冠/红巾金玉甲白裤青带保持；右手画左单根直红金棒、画右一条完整金尾与空左手无丢失。第6帧v1有非目标背景晕染，唯一一次真实母图+v1双输入背景精修生成v2，原v1/birthplan保留。v2明暗底未见原宽幅晕染。

实际查看native1:1靴底grid。原frame6v1宽幅背景使alpha>8bbox触顶且污染鞋底统计，经v2纠正后有效alpha四边>=56/57px且鞋底1197/1190，未程序擦除或缩放。其余1→2右靴支撑785→872.5有87.5px横跳，2→3回811.5为61px；左靴442.5→472有29.5px变化。gather屈膝与prepare展姿造成明显脚位变化，不能声称固定根/无脚滑已通过；本套唯一纠正额度已用于透明底，继续保留并报告。

## 全部WARN（原值）

```json
{
  "id": "enter_boot_support_jump_requires_revision_or_explicit_review",
  "severity": "release_blocker",
  "frames": [
    1,
    2,
    3
  ],
  "rightBootProxyX": [
    785,
    872.5,
    811.5
  ],
  "masterRightBootProxyX": 816.5,
  "note": "前两帧87.5px脚位变化和随后61px恢复在80ms节奏可能出现脚滑/跳位；唯一次精准修图已用于frame6非透明晕染，未再重绘/程序对齐，需后续修改或明确实际审核后再决定发布。"
}
```

```json
{
  "id": "originalspeed_enter_action_not_visually_reviewed",
  "severity": "review_required",
  "note": "560ms六帧仅实际查看静态原生与交付contact/grid；四GIF时序技术验证不代替原速整段或Unity。"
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
    "animations/classic-xiyou-sunwukong/front3q/enter/source/frame-02-v1.png"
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

