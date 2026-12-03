# 桃木剑灵 attack 完整候选接续

完整包：`E:\work\lingfu-duiyi-art\delivery\animations\collectible-f01-minion-05\front3q\attack\animation.json`；预览：`E:\work\lingfu-duiyi-art\delivery\animations\collectible-f01-minion-05\front3q\attack\previews\index.html`。

实际独立新绘6张，时序[100, 140, 70, 90, 100, 140]ms，总640ms，loop=False，事件[{'name': 'hit', 'atMs': 240}]。

逐图实际参考绝对路径、用途和回执：`E:\work\lingfu-duiyi-art\records\continuation-20261127\taomujianling-attack-reference-list.md`。

唯一PRIMARY：`E:\work\lingfu-duiyi-art\art\characters\collectible-f01-minion-05-master-v1.png`；用途：An anthropomorphic peachwood SWORD SPIRIT, not a human carrying a sword: one broad short pointed honey-brown carved wooden blade body, friendly pale round face inset below ornate cloud-scroll gold/wood crossguard, big teal-jade eyes, exactly two peach-bud/leaf twig arms and two round log feet. Grip rises above face with teal wrap and one pink peach blossom at pommel; jade/ivory taiji crossguard medallion, round jade chest charm, small ivory bead/red tassel, teal ribbons and jade-bead tassel remain complete. No human hair, skin limbs, clothing or extra held weapon.

1254原生RGBA仅alpha<=8统一清理及45px透明padding至1344；native root[574.25, 1208]→padded[619.25, 1253]，坐标仅元数据，不做逐帧平移/缩放/旋转/镜像/warp或脚底吸附。木剑体尖端不是脚底。

实际查看native明暗contact、1:1木足grid和交付512/128contact：True。未观看原速整段，不冒称时间连续性通过；userReviewConfirmed=false、releaseReady=false、Unitynot_started。

技术核验：`E:\work\lingfu-duiyi-art\qa\continuation-20261127\taomujianling-attack-runtime-v2-final-verification.json`；精确文件SHA：`E:\work\lingfu-duiyi-art\records\continuation-20261127\taomujianling-attack-owned-files.json`。

## 实际观察

已实际查看六帧原生明暗contact：准备时左枝收胸、右枝展开，蓄力时右枝举向脸旁，打击时右桃枝短距离向前推并花叶透视放大，随后落枝、收回、双枝低位恢复。木剑身保持直立刚性，圆脸玉眼、云护手、柄顶桃花、两枝桃花叶、玉饰红穗青丝带及双木足完整；未加人形肢体或额外武器。01-v1明显身体倾斜/左足左移，已用母图+失败帧真实编辑至01-v2，其余02–06首次按新版本执行prompt新绘；原计划/原图保留。

实际查看1:1木足grid：六帧左右soleY1208/1208、1208/1208、1208/1209、1209/1209、1209/1209、1209/1209，母图1208/1208；左proxy465.5/464.5/463.5/464.5/464/463.5，右687.5/683.5/687/685/687/688.5。双足最大X偏2.5px、底Y偏1px，没有程序平移缩放旋转镜像或吸附，未把木剑尖当脚底。

## 全部WARN

```json
{
  "id": "original_speed_attack_requires_human_review",
  "severity": "review_required",
  "note": "已实看静态contact，未通过GUI看640ms原速；100/140/70/90/100/140ms与hit@240ms需要用户审核。"
}
```

```json
{
  "id": "strike_blossom_foreshortening_and_branch_transition_review",
  "severity": "review_required",
  "note": "第3帧右枝花叶随前推透视放大，2→3→4花叶体积、左枝收放与随势需原速人审；静态完整未clip，不自动授予通过。"
}
```

```json
{
  "id": "native_visible_margin_below_requested24",
  "frame": 1,
  "severity": "review_required",
  "value": [
    314,
    20,
    164,
    46
  ],
  "files": [
    "animations/collectible-f01-minion-05/front3q/attack/source/frame-01-v2.png"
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
    "animations/collectible-f01-minion-05/front3q/attack/source/frame-01-v2.png"
  ]
}
```

```json
{
  "id": "native_visible_margin_below_requested24",
  "frame": 2,
  "severity": "review_required",
  "value": [
    330,
    21,
    164,
    46
  ],
  "files": [
    "animations/collectible-f01-minion-05/front3q/attack/source/frame-02-v1.png"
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
    "animations/collectible-f01-minion-05/front3q/attack/source/frame-02-v1.png"
  ]
}
```

```json
{
  "id": "native_visible_margin_below_requested24",
  "frame": 3,
  "severity": "review_required",
  "value": [
    194,
    21,
    163,
    45
  ],
  "files": [
    "animations/collectible-f01-minion-05/front3q/attack/source/frame-03-v1.png"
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
    "animations/collectible-f01-minion-05/front3q/attack/source/frame-03-v1.png"
  ]
}
```

```json
{
  "id": "native_visible_margin_below_requested24",
  "frame": 4,
  "severity": "review_required",
  "value": [
    193,
    22,
    164,
    45
  ],
  "files": [
    "animations/collectible-f01-minion-05/front3q/attack/source/frame-04-v1.png"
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
    "animations/collectible-f01-minion-05/front3q/attack/source/frame-04-v1.png"
  ]
}
```

```json
{
  "id": "native_visible_margin_below_requested24",
  "frame": 5,
  "severity": "review_required",
  "value": [
    174,
    19,
    164,
    45
  ],
  "files": [
    "animations/collectible-f01-minion-05/front3q/attack/source/frame-05-v1.png"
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
    "animations/collectible-f01-minion-05/front3q/attack/source/frame-05-v1.png"
  ]
}
```

```json
{
  "id": "native_visible_margin_below_requested24",
  "frame": 6,
  "severity": "review_required",
  "value": [
    182,
    23,
    163,
    45
  ],
  "files": [
    "animations/collectible-f01-minion-05/front3q/attack/source/frame-06-v1.png"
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
    "animations/collectible-f01-minion-05/front3q/attack/source/frame-06-v1.png"
  ]
}
```

