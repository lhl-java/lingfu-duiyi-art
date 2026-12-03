# 归雁剑士 hurt 完整候选接续

完整包：`E:\work\lingfu-duiyi-art\delivery\animations\collectible-f01-minion-06\front3q\hurt\animation.json`；预览：`E:\work\lingfu-duiyi-art\delivery\animations\collectible-f01-minion-06\front3q\hurt\previews\index.html`。

实际独立新绘4张，时序[70, 90, 100, 140]ms，总400ms，loop=False，事件[{'name': 'custom:recoil', 'atMs': 160}]。

逐图实际参考绝对路径、用途和回执：`E:\work\lingfu-duiyi-art\records\continuation-20261127\guiyanjianshi-hurt-reference-list.md`。

唯一PRIMARY：`E:\work\lingfu-duiyi-art\art\characters\collectible-f01-minion-06-master-v1.png`；用途：Cheerful young male travelling swordsman with chestnut tousled hair/high ponytail, jade-gold hair tie/pale-teal ribbons, warm brown eyes and rounded youthful face. Pale-aqua cloud travel scarf, green/gold short robe, ivory cloud trousers/sleeves, jade/gold boots. One ivory gold-cloud travel bag/red tassel and one blue-grey bedroll across upper back. Anatomical RIGHT hand viewer-left holds bag strap; LEFT hand viewer-right near hip. Exactly one sheathed gold/brown sword at anatomical LEFT hip viewer-right, with jade bead/red tassel. No bird pet or second bag/sword.

1254原生RGBA仅alpha<=8统一清理及45px透明padding至1344；native root[630.5, 1221]→padded[675.5, 1266]，坐标仅元数据，不做逐帧平移/缩放/旋转/镜像/warp或脚底吸附。剑鞘、流苏和衣袍尖端不是脚底。

实际查看native明暗contact、1:1靴底grid和交付512/128contact：True。未观看原速整段，不冒称时间连续性通过；userReviewConfirmed=false、releaseReady=false、Unitynot_started。

技术核验：`E:\work\lingfu-duiyi-art\qa\continuation-20261127\guiyanjianshi-hurt-final-verification.json`；精确文件SHA：`E:\work\lingfu-duiyi-art\records\continuation-20261127\guiyanjianshi-hurt-owned-files.json`。

## 实际观察

Actually viewed native light/dark contact and1:1 boot grid. Impact opens mouth and leans back, recoil narrows one eye, ease returns quickly to a smile, final recovers. Young male travelling identity, ponytail, jade/teal/ivory materials, one bag/bedroll and sheathed sword remain. Right hand holds bag strap in all frames; empty left hand opens for balance then settles. Full-speed transition has not been inspected.

Own frozen root unchanged [630.5,1221]→[675.5,1266], no per-frame shift. Left boot native proxy x439.5/458.5/468.5/468.5 and soleY1229/1223/1222/1221; right x763.5/766.5/797.5/794, soleY1201/1203/1204/1204. Impact leans with boot-shape/support difference about27.5/30px from master and recoil→ease right proxy31px; retained explicitly for original-speed review, no snapped roots. All tips complete, native top margins13/14/10/20px below requested24 but no alpha>8 edge contact.

## 全部WARN

```json
{
  "id": "impact_boot_support_variation",
  "severity": "review_required",
  "frame": 1,
  "value": {
    "leftXDifferenceFromMaster": -27.5,
    "rightXDifferenceFromMaster": -30,
    "leftSoleYDifferenceFromMaster": 8
  },
  "note": "Native reaction includes changed boot angles and support position; no image translation, scale or foot snapping. Requires original-speed review for sliding."
}
```

```json
{
  "id": "recoil_to_ease_right_boot_change",
  "severity": "review_required",
  "frame": 3,
  "value": {
    "previousX": 766.5,
    "currentX": 797.5,
    "differencePx": 31
  },
  "note": "Recovery changes right boot silhouette/support about31px. Native1:1 grid inspected; full-speed review still pending."
}
```

```json
{
  "id": "reaction_expression_returns_to_smile_on_ease",
  "severity": "review_required",
  "frame": 3,
  "note": "Expression becomes cheerful at160ms ease onset, following surprised/winking impact/recoil. Check whether recovery feels too quick at original speed."
}
```

```json
{
  "id": "native_visible_margin_below_requested24",
  "frame": 1,
  "severity": "review_required",
  "value": [
    139,
    13,
    154,
    25
  ],
  "files": [
    "animations/collectible-f01-minion-06/front3q/hurt/source/frame-01-v1.png"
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
    "animations/collectible-f01-minion-06/front3q/hurt/source/frame-01-v1.png"
  ]
}
```

```json
{
  "id": "native_visible_margin_below_requested24",
  "frame": 2,
  "severity": "review_required",
  "value": [
    139,
    14,
    217,
    31
  ],
  "files": [
    "animations/collectible-f01-minion-06/front3q/hurt/source/frame-02-v1.png"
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
    "animations/collectible-f01-minion-06/front3q/hurt/source/frame-02-v1.png"
  ]
}
```

```json
{
  "id": "native_visible_margin_below_requested24",
  "frame": 3,
  "severity": "review_required",
  "value": [
    212,
    10,
    258,
    32
  ],
  "files": [
    "animations/collectible-f01-minion-06/front3q/hurt/source/frame-03-v1.png"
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
    "animations/collectible-f01-minion-06/front3q/hurt/source/frame-03-v1.png"
  ]
}
```

```json
{
  "id": "native_visible_margin_below_requested24",
  "frame": 4,
  "severity": "review_required",
  "value": [
    177,
    20,
    260,
    33
  ],
  "files": [
    "animations/collectible-f01-minion-06/front3q/hurt/source/frame-04-v1.png"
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
    "animations/collectible-f01-minion-06/front3q/hurt/source/frame-04-v1.png"
  ]
}
```

