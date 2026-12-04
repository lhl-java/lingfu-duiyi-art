# 桃木剑灵 exit 完整候选接续

完整包：`E:\work\lingfu-duiyi-art\delivery\animations\collectible-f01-minion-05\front3q\exit\animation.json`；预览：`E:\work\lingfu-duiyi-art\delivery\animations\collectible-f01-minion-05\front3q\exit\previews\index.html`。

实际独立新绘6张，时序[80, 80, 80, 80, 80, 160]ms，总560ms，loop=False，事件[{'name': 'custom:leave', 'atMs': 400}]。

逐图实际参考绝对路径、用途和回执：`E:\work\lingfu-duiyi-art\records\continuation-20261127\taomujianling-exit-reference-list.md`。

唯一PRIMARY：`E:\work\lingfu-duiyi-art\art\characters\collectible-f01-minion-05-master-v1.png`；用途：An anthropomorphic peachwood SWORD SPIRIT, not a human carrying a sword: one broad short pointed honey-brown carved wooden blade body, friendly pale round face inset below ornate cloud-scroll gold/wood crossguard, big teal-jade eyes, exactly two peach-bud/leaf twig arms and two round log feet. Grip rises above face with teal wrap and one pink peach blossom at pommel; jade/ivory taiji crossguard medallion, round jade chest charm, small ivory bead/red tassel, teal ribbons and jade-bead tassel remain complete. No human hair, skin limbs, clothing or extra held weapon.

1254原生RGBA仅alpha<=8统一清理及45px透明padding至1344；native root[574.25, 1208]→padded[619.25, 1253]，坐标仅元数据，不做逐帧平移/缩放/旋转/镜像/warp或脚底吸附。木剑体尖端不是脚底。

实际查看native明暗contact、1:1木足grid和交付512/128contact：True。未观看原速整段，不冒称时间连续性通过；userReviewConfirmed=false、releaseReady=false、Unitynot_started。

技术核验：`E:\work\lingfu-duiyi-art\qa\continuation-20261127\taomujianling-exit-runtime-v2-final-verification.json`；精确文件SHA：`E:\work\lingfu-duiyi-art\records\continuation-20261127\taomujianling-exit-owned-files.json`。

## 实际观察

已实际查看六帧原生明暗联系表：双枝低放、收胸准备、半闭眼致意、画面右枝抬起挥别、双枝再收胸、低放半闭眼收定。刚性桃木剑身直立，圆脸玉眼、云护手、柄顶桃花、两枝花叶、玉饰红穗、青丝带和双圆木足完整。第3帧双枝相对第2帧重新张开后接第4帧挥别，需原速审核其节奏。

实际查看原生1:1木足grid：左右soleY依次1209/1209、1209/1210、1209/1209、1210/1209、1209/1209、1208/1208，母图1208/1208；左proxy464.5/463.5/463/462.5/465/465，右686/688/687/686.5/685/686。足底最大Y偏2px、X偏2px；木剑尖未计入地面，未程序平移、缩放、旋转、镜像、变形或脚底吸附。

## 全部WARN

```json
{
  "id": "original_speed_exit_requires_human_review",
  "severity": "review_required",
  "note": "已实看静态联系表和木足grid；未使用GUI观看560ms实速。80/80/80/80/80/160ms、leave@400ms及2→3→4枝臂张合、5→6收定需要用户原速审核。"
}
```

```json
{
  "id": "acknowledge_branches_reopen_before_farewell",
  "severity": "review_required",
  "note": "第3帧半闭眼致意时双枝比第2帧更展开，随后第4帧右枝挥别，第5帧收胸；请结合原速判断体积与节奏。"
}
```

```json
{
  "id": "native_visible_margin_below_requested24",
  "frame": 1,
  "severity": "review_required",
  "value": [
    205,
    22,
    163,
    45
  ],
  "files": [
    "animations/collectible-f01-minion-05/front3q/exit/source/frame-01-v1.png"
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
    "animations/collectible-f01-minion-05/front3q/exit/source/frame-01-v1.png"
  ]
}
```

```json
{
  "id": "native_visible_margin_below_requested24",
  "frame": 2,
  "severity": "review_required",
  "value": [
    284,
    20,
    163,
    44
  ],
  "files": [
    "animations/collectible-f01-minion-05/front3q/exit/source/frame-02-v1.png"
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
    "animations/collectible-f01-minion-05/front3q/exit/source/frame-02-v1.png"
  ]
}
```

```json
{
  "id": "native_visible_margin_below_requested24",
  "frame": 3,
  "severity": "review_required",
  "value": [
    210,
    21,
    160,
    45
  ],
  "files": [
    "animations/collectible-f01-minion-05/front3q/exit/source/frame-03-v1.png"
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
    "animations/collectible-f01-minion-05/front3q/exit/source/frame-03-v1.png"
  ]
}
```

```json
{
  "id": "native_visible_margin_below_requested24",
  "frame": 4,
  "severity": "review_required",
  "value": [
    323,
    21,
    163,
    44
  ],
  "files": [
    "animations/collectible-f01-minion-05/front3q/exit/source/frame-04-v1.png"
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
    "animations/collectible-f01-minion-05/front3q/exit/source/frame-04-v1.png"
  ]
}
```

```json
{
  "id": "native_visible_margin_below_requested24",
  "frame": 5,
  "severity": "review_required",
  "value": [
    330,
    22,
    164,
    45
  ],
  "files": [
    "animations/collectible-f01-minion-05/front3q/exit/source/frame-05-v1.png"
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
    "animations/collectible-f01-minion-05/front3q/exit/source/frame-05-v1.png"
  ]
}
```

```json
{
  "id": "native_visible_margin_below_requested24",
  "frame": 6,
  "severity": "review_required",
  "value": [
    209,
    22,
    164,
    46
  ],
  "files": [
    "animations/collectible-f01-minion-05/front3q/exit/source/frame-06-v1.png"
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
    "animations/collectible-f01-minion-05/front3q/exit/source/frame-06-v1.png"
  ]
}
```

