# 桃木剑灵 idle 完整候选接续

完整包：`E:\work\lingfu-duiyi-art\delivery\animations\collectible-f01-minion-05\front3q\idle\animation.json`；预览：`E:\work\lingfu-duiyi-art\delivery\animations\collectible-f01-minion-05\front3q\idle\previews\index.html`。

实际独立新绘4张，时序[500, 420, 180, 500]ms，总1600ms，loop=True，事件[]。

逐图实际参考绝对路径、用途和回执：`E:\work\lingfu-duiyi-art\records\continuation-20261127\taomujianling-idle-reference-list.md`。

唯一PRIMARY：`E:\work\lingfu-duiyi-art\art\characters\collectible-f01-minion-05-master-v1.png`；用途：An anthropomorphic peachwood SWORD SPIRIT, not a human carrying a sword: one broad short pointed honey-brown carved wooden blade body, friendly pale round face inset below ornate cloud-scroll gold/wood crossguard, big teal-jade eyes, exactly two peach-bud/leaf twig arms and two round log feet. Grip rises above face with teal wrap and one pink peach blossom at pommel; jade/ivory taiji crossguard medallion, round jade chest charm, small ivory bead/red tassel, teal ribbons and jade-bead tassel remain complete. No human hair, skin limbs, clothing or extra held weapon.

1254原生RGBA仅alpha<=8统一清理及45px透明padding至1344；native root[574.25, 1208]→padded[619.25, 1253]，坐标仅元数据，不做逐帧平移/缩放/旋转/镜像/warp或脚底吸附。木剑体尖端不是脚底。

实际查看native明暗contact、1:1木足grid和交付512/128contact：True。未观看原速整段，不冒称时间连续性通过；userReviewConfirmed=false、releaseReady=false、Unitynot_started。

技术核验：`E:\work\lingfu-duiyi-art\qa\continuation-20261127\taomujianling-idle-final-verification.json`；精确文件SHA：`E:\work\lingfu-duiyi-art\records\continuation-20261127\taomujianling-idle-owned-files.json`。

## 实际观察

实际查看原生明暗联系表：四帧为安定睁眼、桃枝轻抬、闭眼眨眼、桃枝回落并重新睁眼。桃木剑身保持刚性，圆脸/玉眼/卷云护手、顶端桃花、丝带玉珠与红穗、两条桃枝和两只圆木足均完整，没有变成人形或增加手持剑。四帧为真实独立新绘，未镜像或复制。

实际打开修正为本角色1208地面的1:1木足网格。原母图双足exclusive soleY均1208；四帧分别1211/1208/1209/1211，左右足底proxy仅有数像素变化，未把木剑身尖端当脚底。固定native根574.25/1208、padded619.25/1253来自本角色bottom6px测量；辅助QA bottom7px proxy略有亚像素差异，不用于吸附。无逐帧位移或缩放修复。

## 全部WARN

```json
{
  "id": "original_speed_loop_requires_human_review",
  "severity": "review_required",
  "note": "未通过GUI观看整段原速；4→1枝条/桃花/丝带的回环和180ms眨眼节奏须用户原速审核。"
}
```

```json
{
  "id": "wood_leaf_charm_volume_continuity_review",
  "severity": "review_required",
  "note": "桃枝抬落、花叶形与丝带玉珠轻微体积变化需要原速审核；2D联系表中没有静态裁切/漏肢，不自动授予动作通过。"
}
```

```json
{
  "id": "native_visible_margin_below_requested24",
  "frame": 1,
  "severity": "review_required",
  "value": [
    206,
    22,
    159,
    43
  ],
  "files": [
    "animations/collectible-f01-minion-05/front3q/idle/source/frame-01-v1.png"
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
    "animations/collectible-f01-minion-05/front3q/idle/source/frame-01-v1.png"
  ]
}
```

```json
{
  "id": "native_visible_margin_below_requested24",
  "frame": 2,
  "severity": "review_required",
  "value": [
    207,
    21,
    153,
    46
  ],
  "files": [
    "animations/collectible-f01-minion-05/front3q/idle/source/frame-02-v1.png"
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
    "animations/collectible-f01-minion-05/front3q/idle/source/frame-02-v1.png"
  ]
}
```

```json
{
  "id": "native_visible_margin_below_requested24",
  "frame": 3,
  "severity": "review_required",
  "value": [
    204,
    23,
    161,
    45
  ],
  "files": [
    "animations/collectible-f01-minion-05/front3q/idle/source/frame-03-v1.png"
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
    "animations/collectible-f01-minion-05/front3q/idle/source/frame-03-v1.png"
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
    19,
    160,
    43
  ],
  "files": [
    "animations/collectible-f01-minion-05/front3q/idle/source/frame-04-v1.png"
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
    "animations/collectible-f01-minion-05/front3q/idle/source/frame-04-v1.png"
  ]
}
```

