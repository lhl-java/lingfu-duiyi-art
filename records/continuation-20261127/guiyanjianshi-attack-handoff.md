# 归雁剑士 attack 完整候选接续

完整包：`E:\work\lingfu-duiyi-art\delivery\animations\collectible-f01-minion-06\front3q\attack\animation.json`；预览：`E:\work\lingfu-duiyi-art\delivery\animations\collectible-f01-minion-06\front3q\attack\previews\index.html`。

实际独立新绘6张，时序[100, 140, 70, 90, 100, 140]ms，总640ms，loop=False，事件[{'name': 'hit', 'atMs': 240}]。

逐图实际参考绝对路径、用途和回执：`E:\work\lingfu-duiyi-art\records\continuation-20261127\guiyanjianshi-attack-reference-list.md`。

唯一PRIMARY：`E:\work\lingfu-duiyi-art\art\characters\collectible-f01-minion-06-master-v1.png`；用途：Cheerful young male travelling swordsman with chestnut tousled hair/high ponytail, jade-gold hair tie/pale-teal ribbons, warm brown eyes and rounded youthful face. Pale-aqua cloud travel scarf, green/gold short robe, ivory cloud trousers/sleeves, jade/gold boots. One ivory gold-cloud travel bag/red tassel and one blue-grey bedroll across upper back. Anatomical RIGHT hand viewer-left holds bag strap; LEFT hand viewer-right near hip. Exactly one sheathed gold/brown sword at anatomical LEFT hip viewer-right, with jade bead/red tassel. No bird pet or second bag/sword.

1254原生RGBA仅alpha<=8统一清理及45px透明padding至1344；native root[630.5, 1221]→padded[675.5, 1266]，坐标仅元数据，不做逐帧平移/缩放/旋转/镜像/warp或脚底吸附。剑鞘、流苏和衣袍尖端不是脚底。

实际查看native明暗contact、1:1靴底grid和交付512/128contact：True。未观看原速整段，不冒称时间连续性通过；userReviewConfirmed=false、releaseReady=false、Unitynot_started。

技术核验：`E:\work\lingfu-duiyi-art\qa\continuation-20261127\guiyanjianshi-attack-runtime-v3-final-verification.json`；精确文件SHA：`E:\work\lingfu-duiyi-art\records\continuation-20261127\guiyanjianshi-attack-owned-files.json`。

## 实际观察

已实看原生六帧明暗contact：准备时左手触剑柄；蓄力左手紧握原剑柄并短拔出银刃；第3帧左手向前右短刺、左髋空鞘；第4帧单剑向右下随势；第5帧银刃部分回鞘；第6帧佩剑全入鞘，左手恢复空手。右手六帧始终握包带，唯一挎包/铺盖卷/棕马尾与青云围巾完整，未换持侧或新增道具。第2帧v1灰wash被保留排除，实际imagegen定向透明返修为v2后入选。

实际查看1:1靴底grid：左soleY1222/1222/1223/1221/1220/1221，右1205/1206/1205/1204/1203/1205；母图exclusive Y1221/1202。同一bottom7px proxy母图左467/右793.5，六帧左467/465.5/466.5/467/467/467，右797/794.5/795/797/794.5/795.5。相对本次母图同法测量X最大3.5px、Y最大4px。角色冻结native root[630.5,1221]→[675.5,1266]原样；无平移缩放镜像warp或脚底吸附。

## 全部WARN

```json
{
  "id": "original_speed_attack_requires_human_review",
  "severity": "review_required",
  "note": "未使用GUI实看640ms原速；100/140/70/90/100/140ms与hit@240ms需用户审核。准备/蓄力/打击表情变化请连看。"
}
```

```json
{
  "id": "compact_blade_and_scabbard_followthrough_review",
  "severity": "review_required",
  "note": "第3→4帧银刃投影角度、空鞘角度及左袖/红穗变化，第4→5回鞘需原速和128像素目验。六帧静态已实看，单剑/单鞘数量正确，不代表整段已通过。"
}
```

```json
{
  "id": "native_visible_margin_below_requested24",
  "frame": 1,
  "severity": "review_required",
  "value": [
    169,
    20,
    261,
    32
  ],
  "files": [
    "animations/collectible-f01-minion-06/front3q/attack/source/frame-01-v1.png"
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
    "animations/collectible-f01-minion-06/front3q/attack/source/frame-01-v1.png"
  ]
}
```

```json
{
  "id": "native_visible_margin_below_requested24",
  "frame": 2,
  "severity": "review_required",
  "value": [
    168,
    18,
    209,
    32
  ],
  "files": [
    "animations/collectible-f01-minion-06/front3q/attack/source/frame-02-v2.png"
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
    "animations/collectible-f01-minion-06/front3q/attack/source/frame-02-v2.png"
  ]
}
```

```json
{
  "id": "native_visible_margin_below_requested24",
  "frame": 3,
  "severity": "review_required",
  "value": [
    161,
    23,
    60,
    31
  ],
  "files": [
    "animations/collectible-f01-minion-06/front3q/attack/source/frame-03-v1.png"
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
    "animations/collectible-f01-minion-06/front3q/attack/source/frame-03-v1.png"
  ]
}
```

```json
{
  "id": "native_visible_margin_below_requested24",
  "frame": 4,
  "severity": "review_required",
  "value": [
    174,
    15,
    53,
    33
  ],
  "files": [
    "animations/collectible-f01-minion-06/front3q/attack/source/frame-04-v1.png"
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
    "animations/collectible-f01-minion-06/front3q/attack/source/frame-04-v1.png"
  ]
}
```

```json
{
  "id": "native_visible_margin_below_requested24",
  "frame": 5,
  "severity": "review_required",
  "value": [
    172,
    19,
    241,
    34
  ],
  "files": [
    "animations/collectible-f01-minion-06/front3q/attack/source/frame-05-v1.png"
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
    "animations/collectible-f01-minion-06/front3q/attack/source/frame-05-v1.png"
  ]
}
```

```json
{
  "id": "native_visible_margin_below_requested24",
  "frame": 6,
  "severity": "review_required",
  "value": [
    172,
    20,
    290,
    33
  ],
  "files": [
    "animations/collectible-f01-minion-06/front3q/attack/source/frame-06-v1.png"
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
    "animations/collectible-f01-minion-06/front3q/attack/source/frame-06-v1.png"
  ]
}
```

