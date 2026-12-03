# 归雁剑士 idle 完整候选接续

完整包：`E:\work\lingfu-duiyi-art\delivery\animations\collectible-f01-minion-06\front3q\idle\animation.json`；预览：`E:\work\lingfu-duiyi-art\delivery\animations\collectible-f01-minion-06\front3q\idle\previews\index.html`。

实际独立新绘4张，时序[500, 420, 180, 500]ms，总1600ms，loop=True，事件[]。

逐图实际参考绝对路径、用途和回执：`E:\work\lingfu-duiyi-art\records\continuation-20261127\guiyanjianshi-idle-reference-list.md`。

唯一PRIMARY：`E:\work\lingfu-duiyi-art\art\characters\collectible-f01-minion-06-master-v1.png`；用途：Cheerful young male travelling swordsman with chestnut tousled hair/high ponytail, jade-gold hair tie/pale-teal ribbons, warm brown eyes and rounded youthful face. Pale-aqua cloud travel scarf, green/gold short robe, ivory cloud trousers/sleeves, jade/gold boots. One ivory gold-cloud travel bag/red tassel and one blue-grey bedroll across upper back. Anatomical RIGHT hand viewer-left holds bag strap; LEFT hand viewer-right near hip. Exactly one sheathed gold/brown sword at anatomical LEFT hip viewer-right, with jade bead/red tassel. No bird pet or second bag/sword.

1254原生RGBA仅alpha<=8统一清理及45px透明padding至1344；native root[630.5, 1221]→padded[675.5, 1266]，坐标仅元数据，不做逐帧平移/缩放/旋转/镜像/warp或脚底吸附。剑鞘、流苏和衣袍尖端不是脚底。

实际查看native明暗contact、1:1靴底grid和交付512/128contact：True。未观看原速整段，不冒称时间连续性通过；userReviewConfirmed=false、releaseReady=false、Unitynot_started。

技术核验：`E:\work\lingfu-duiyi-art\qa\continuation-20261127\guiyanjianshi-idle-final-verification.json`；精确文件SHA：`E:\work\lingfu-duiyi-art\records\continuation-20261127\guiyanjianshi-idle-owned-files.json`。

## 实际观察

Actually viewed the native light/dark contact and 1:1 boot grid. Four distinct stills show rest, small shoulder/chest inhale, both-eyes blink and exhale with half-open eyes. Young male identity, one ivory travel bag, one back bedroll and one sheathed left-hip sword remain; right hand retains the bag strap and left stays empty. Scarf, ponytail and tassels move modestly. Full original-speed playback has not been viewed.

Frozen own native root [630.5,1221] and padded [675.5,1266]. Left boot support x across frames 467/466.5/468/468, y1222/1221/1221/1222; right x795/794.5/795.5/781, y1204/1204/1203/1204. Fourth right boot contour changes about14.5px from third, explicitly left for original-speed review, no pixel alignment applied. Top margins20/17/24/31px; all hair and ribbons visibly complete with no alpha>8 edge contact.

## 全部WARN

```json
{
  "id": "right_boot_contour_change_frame04",
  "severity": "review_required",
  "frame": 4,
  "value": {
    "previousX": 795.5,
    "currentX": 781,
    "differencePx": -14.5
  },
  "note": "Native boot contour/angle changes in exhale. No whole-frame alignment or warp applied; review at original speed and128px."
}
```

```json
{
  "id": "idle_loop_and_fabric_volume_requires_playback",
  "severity": "review_required",
  "note": "Native contact inspected; loop4to1, inhale volume and scarf/tassel continuity require actual original-speed user review. Agent does not claim playback acceptance."
}
```

```json
{
  "id": "native_visible_margin_below_requested24",
  "frame": 1,
  "severity": "review_required",
  "value": [
    176,
    20,
    260,
    32
  ],
  "files": [
    "animations/collectible-f01-minion-06/front3q/idle/source/frame-01-v1.png"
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
    "animations/collectible-f01-minion-06/front3q/idle/source/frame-01-v1.png"
  ]
}
```

```json
{
  "id": "native_visible_margin_below_requested24",
  "frame": 2,
  "severity": "review_required",
  "value": [
    161,
    17,
    253,
    33
  ],
  "files": [
    "animations/collectible-f01-minion-06/front3q/idle/source/frame-02-v1.png"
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
    "animations/collectible-f01-minion-06/front3q/idle/source/frame-02-v1.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 3,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/collectible-f01-minion-06/front3q/idle/source/frame-03-v1.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 4,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/collectible-f01-minion-06/front3q/idle/source/frame-04-v1.png"
  ]
}
```

