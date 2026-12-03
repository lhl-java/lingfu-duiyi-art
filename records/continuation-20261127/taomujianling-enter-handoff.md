# 桃木剑灵 enter 完整候选接续

完整包：`E:\work\lingfu-duiyi-art\delivery\animations\collectible-f01-minion-05\front3q\enter\animation.json`；预览：`E:\work\lingfu-duiyi-art\delivery\animations\collectible-f01-minion-05\front3q\enter\previews\index.html`。

实际独立新绘6张，时序[80, 80, 80, 120, 100, 100]ms，总560ms，loop=False，事件[{'name': 'custom:reveal', 'atMs': 240}]。

逐图实际参考绝对路径、用途和回执：`E:\work\lingfu-duiyi-art\records\continuation-20261127\taomujianling-enter-reference-list.md`。

唯一PRIMARY：`E:\work\lingfu-duiyi-art\art\characters\collectible-f01-minion-05-master-v1.png`；用途：An anthropomorphic peachwood SWORD SPIRIT, not a human carrying a sword: one broad short pointed honey-brown carved wooden blade body, friendly pale round face inset below ornate cloud-scroll gold/wood crossguard, big teal-jade eyes, exactly two peach-bud/leaf twig arms and two round log feet. Grip rises above face with teal wrap and one pink peach blossom at pommel; jade/ivory taiji crossguard medallion, round jade chest charm, small ivory bead/red tassel, teal ribbons and jade-bead tassel remain complete. No human hair, skin limbs, clothing or extra held weapon.

1254原生RGBA仅alpha<=8统一清理及45px透明padding至1344；native root[574.25, 1208]→padded[619.25, 1253]，坐标仅元数据，不做逐帧平移/缩放/旋转/镜像/warp或脚底吸附。木剑体尖端不是脚底。

实际查看native明暗contact、1:1木足grid和交付512/128contact：True。未观看原速整段，不冒称时间连续性通过；userReviewConfirmed=false、releaseReady=false、Unitynot_started。

技术核验：`E:\work\lingfu-duiyi-art\qa\continuation-20261127\taomujianling-enter-final-verification.json`；精确文件SHA：`E:\work\lingfu-duiyi-art\records\continuation-20261127\taomujianling-enter-owned-files.json`。

## 实际观察

实际查看六帧原生明暗联系表：桃枝在胸前聚拢、准备、向外呈现、笑脸亮相、收枝、展开就绪。每帧均为独立新绘，圆脸玉眼、卷云护手、长握柄桃花、桃木剑身、两枝桃花、玉饰红穗青丝带和双圆木足完整，木剑体保持刚性，无人类肢体或手持剑。

实际查看1:1木足grid，六帧足底Y分别1209/1209、1209/1210、1213/1213、1209/1209、1210/1209、1208/1208，相对母图1208最多5px。左foot proxy462.5/462/461/457/456.5/453，右684/689/689.5/686/684.5/699；末帧支撑略展开（相对母图-11/+13px），未见巨大跳脚或离地。固定native根574.25/1208→pad619.25/1253，无对齐、缩放或脚底吸附。

## 全部WARN

```json
{
  "id": "original_speed_enter_requires_human_review",
  "severity": "review_required",
  "note": "六帧联系表已实际看，未通过GUI看560ms原速；80/80/80/120/100/100ms与reveal@240ms须用户审核。"
}
```

```json
{
  "id": "branch_blossom_ribbon_volume_and_ready_transition_review",
  "severity": "review_required",
  "note": "聚枝/展开时花叶遮挡与丝带红穗体积变化、collect→ready过渡需整段人审；静态未见裁切或漏肢。"
}
```

```json
{
  "id": "ready_frame_support_width_variation",
  "severity": "review_required",
  "note": "第6帧双木足proxy相对母图约-11/+13px，底Y一致；保留真实原生支撑变化，需原速审核稳定性，未做程序吸附。"
}
```

```json
{
  "id": "native_visible_margin_below_requested24",
  "frame": 1,
  "severity": "review_required",
  "value": [
    326,
    21,
    157,
    45
  ],
  "files": [
    "animations/collectible-f01-minion-05/front3q/enter/source/frame-01-v1.png"
  ],
  "note": "Raw source retained. Padding does not restore any off-canvas weapon or body pixels. No art acceptance."
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 1,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/collectible-f01-minion-05/front3q/enter/source/frame-01-v1.png"
  ]
}
```

```json
{
  "id": "native_visible_margin_below_requested24",
  "frame": 2,
  "severity": "review_required",
  "value": [
    329,
    19,
    161,
    44
  ],
  "files": [
    "animations/collectible-f01-minion-05/front3q/enter/source/frame-02-v1.png"
  ],
  "note": "Raw source retained. Padding does not restore any off-canvas weapon or body pixels. No art acceptance."
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 2,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/collectible-f01-minion-05/front3q/enter/source/frame-02-v1.png"
  ]
}
```

```json
{
  "id": "native_visible_margin_below_requested24",
  "frame": 3,
  "severity": "review_required",
  "value": [
    174,
    18,
    142,
    41
  ],
  "files": [
    "animations/collectible-f01-minion-05/front3q/enter/source/frame-03-v1.png"
  ],
  "note": "Raw source retained. Padding does not restore any off-canvas weapon or body pixels. No art acceptance."
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 3,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/collectible-f01-minion-05/front3q/enter/source/frame-03-v1.png"
  ]
}
```

```json
{
  "id": "native_visible_margin_below_requested24",
  "frame": 4,
  "severity": "review_required",
  "value": [
    166,
    20,
    157,
    45
  ],
  "files": [
    "animations/collectible-f01-minion-05/front3q/enter/source/frame-04-v1.png"
  ],
  "note": "Raw source retained. Padding does not restore any off-canvas weapon or body pixels. No art acceptance."
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 4,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/collectible-f01-minion-05/front3q/enter/source/frame-04-v1.png"
  ]
}
```

```json
{
  "id": "native_visible_margin_below_requested24",
  "frame": 5,
  "severity": "review_required",
  "value": [
    318,
    15,
    157,
    44
  ],
  "files": [
    "animations/collectible-f01-minion-05/front3q/enter/source/frame-05-v1.png"
  ],
  "note": "Raw source retained. Padding does not restore any off-canvas weapon or body pixels. No art acceptance."
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 5,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/collectible-f01-minion-05/front3q/enter/source/frame-05-v1.png"
  ]
}
```

```json
{
  "id": "native_visible_margin_below_requested24",
  "frame": 6,
  "severity": "review_required",
  "value": [
    201,
    20,
    163,
    46
  ],
  "files": [
    "animations/collectible-f01-minion-05/front3q/enter/source/frame-06-v1.png"
  ],
  "note": "Raw source retained. Padding does not restore any off-canvas weapon or body pixels. No art acceptance."
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 6,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/collectible-f01-minion-05/front3q/enter/source/frame-06-v1.png"
  ]
}
```

