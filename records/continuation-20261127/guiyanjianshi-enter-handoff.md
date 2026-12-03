# 归雁剑士 enter 完整候选接续

完整包：`E:\work\lingfu-duiyi-art\delivery\animations\collectible-f01-minion-06\front3q\enter\animation.json`；预览：`E:\work\lingfu-duiyi-art\delivery\animations\collectible-f01-minion-06\front3q\enter\previews\index.html`。

实际独立新绘6张，时序[80, 80, 80, 120, 100, 100]ms，总560ms，loop=False，事件[{'name': 'custom:reveal', 'atMs': 240}]。

逐图实际参考绝对路径、用途和回执：`E:\work\lingfu-duiyi-art\records\continuation-20261127\guiyanjianshi-enter-reference-list.md`。

唯一PRIMARY：`E:\work\lingfu-duiyi-art\art\characters\collectible-f01-minion-06-master-v1.png`；用途：Cheerful young male travelling swordsman with chestnut tousled hair/high ponytail, jade-gold hair tie/pale-teal ribbons, warm brown eyes and rounded youthful face. Pale-aqua cloud travel scarf, green/gold short robe, ivory cloud trousers/sleeves, jade/gold boots. One ivory gold-cloud travel bag/red tassel and one blue-grey bedroll across upper back. Anatomical RIGHT hand viewer-left holds bag strap; LEFT hand viewer-right near hip. Exactly one sheathed gold/brown sword at anatomical LEFT hip viewer-right, with jade bead/red tassel. No bird pet or second bag/sword.

1254原生RGBA仅alpha<=8统一清理及45px透明padding至1344；native root[630.5, 1221]→padded[675.5, 1266]，坐标仅元数据，不做逐帧平移/缩放/旋转/镜像/warp或脚底吸附。剑鞘、流苏和衣袍尖端不是脚底。

实际查看native明暗contact、1:1靴底grid和交付512/128contact：True。未观看原速整段，不冒称时间连续性通过；userReviewConfirmed=false、releaseReady=false、Unitynot_started。

技术核验：`E:\work\lingfu-duiyi-art\qa\continuation-20261127\guiyanjianshi-enter-runtime-v3-final-verification.json`；精确文件SHA：`E:\work\lingfu-duiyi-art\records\continuation-20261127\guiyanjianshi-enter-owned-files.json`。

## 实际观察

Actually inspected the final native light/dark contact and1:1 boot grid after real separate redraws of01/02. Gather crouches, prepare/present raise empty LEFT hand to greet, reveal opens palm, collect/ready recover. RIGHT hand holds travel-bag strap; one bag/bedroll and one fully sheathed sword stay attached. Friendly young male, costume, camera and painted material maintained. The crouch to greeting rises quickly in80ms and requires original-speed review. No actual full-speed playback claim.

Own root [630.5,1221]→[675.5,1266] unchanged. Selected left support x451/478.5/468.5/466.5/466/466.5, y1219/1222/1221/1222/1221/1222; right x753.5/787.5/800/795.5/805/796, y1206/1207/1205/1204/1204/1204. True frame02 repair reduced first-to-second right boot jump69.5 to34px, and corrected sole displacement from17/24px to1/5px versus master. Frame01 remains crouched with right support40px from master and27.5/34px1to2 support variations; explicitly pending visual review, no pixel alignment. Full silhouettes retained with no visible edge contact. Native top margins66/13/19/21/18/24px; thin top margins recorded.

## 全部WARN

```json
{
  "id": "gather_to_prepare_boot_variation_after_real_repairs",
  "severity": "review_required",
  "frame": 2,
  "value": {
    "leftSupportDifferencePx": 27.5,
    "rightSupportDifferencePx": 34,
    "previousRightJumpPx": 69.5
  },
  "note": "Both first two frames have actual second-image corrections. Residual support/stance change and quick crouch-to-greeting rise remain for original-speed human review. No shifting or warping applied."
}
```

```json
{
  "id": "gather_crouch_stance_differs_from_master",
  "severity": "review_required",
  "frame": 1,
  "value": {
    "rightSupportXDifferenceFromMaster": -40,
    "leftSupportXDifferenceFromMaster": -16
  },
  "note": "First gather pose crouches and retains narrower support after one genuine corrective edit. Preserve exact native image and disclose remaining difference."
}
```

```json
{
  "id": "greeting_recovery_fabric_volume_requires_playback",
  "severity": "review_required",
  "note": "Actual native contacts inspected. Hair/scarf/bag volume, fast first80ms rise and collect/ready recovery need original-speed human review."
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 1,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/collectible-f01-minion-06/front3q/enter/source/frame-01-v2.png"
  ]
}
```

```json
{
  "id": "native_visible_margin_below_requested24",
  "frame": 2,
  "severity": "review_required",
  "value": [
    136,
    13,
    255,
    32
  ],
  "files": [
    "animations/collectible-f01-minion-06/front3q/enter/source/frame-02-v2.png"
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
    "animations/collectible-f01-minion-06/front3q/enter/source/frame-02-v2.png"
  ]
}
```

```json
{
  "id": "native_visible_margin_below_requested24",
  "frame": 3,
  "severity": "review_required",
  "value": [
    181,
    19,
    258,
    33
  ],
  "files": [
    "animations/collectible-f01-minion-06/front3q/enter/source/frame-03-v1.png"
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
    "animations/collectible-f01-minion-06/front3q/enter/source/frame-03-v1.png"
  ]
}
```

```json
{
  "id": "native_visible_margin_below_requested24",
  "frame": 4,
  "severity": "review_required",
  "value": [
    175,
    21,
    245,
    32
  ],
  "files": [
    "animations/collectible-f01-minion-06/front3q/enter/source/frame-04-v1.png"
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
    "animations/collectible-f01-minion-06/front3q/enter/source/frame-04-v1.png"
  ]
}
```

```json
{
  "id": "native_visible_margin_below_requested24",
  "frame": 5,
  "severity": "review_required",
  "value": [
    175,
    18,
    245,
    33
  ],
  "files": [
    "animations/collectible-f01-minion-06/front3q/enter/source/frame-05-v1.png"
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
    "animations/collectible-f01-minion-06/front3q/enter/source/frame-05-v1.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 6,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/collectible-f01-minion-06/front3q/enter/source/frame-06-v1.png"
  ]
}
```

