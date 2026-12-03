# 桃木剑灵 hurt 完整候选接续

完整包：`E:\work\lingfu-duiyi-art\delivery\animations\collectible-f01-minion-05\front3q\hurt\animation.json`；预览：`E:\work\lingfu-duiyi-art\delivery\animations\collectible-f01-minion-05\front3q\hurt\previews\index.html`。

实际独立新绘4张，时序[70, 90, 100, 140]ms，总400ms，loop=False，事件[{'name': 'custom:recoil', 'atMs': 160}]。

逐图实际参考绝对路径、用途和回执：`E:\work\lingfu-duiyi-art\records\continuation-20261127\taomujianling-hurt-reference-list.md`。

唯一PRIMARY：`E:\work\lingfu-duiyi-art\art\characters\collectible-f01-minion-05-master-v1.png`；用途：An anthropomorphic peachwood SWORD SPIRIT, not a human carrying a sword: one broad short pointed honey-brown carved wooden blade body, friendly pale round face inset below ornate cloud-scroll gold/wood crossguard, big teal-jade eyes, exactly two peach-bud/leaf twig arms and two round log feet. Grip rises above face with teal wrap and one pink peach blossom at pommel; jade/ivory taiji crossguard medallion, round jade chest charm, small ivory bead/red tassel, teal ribbons and jade-bead tassel remain complete. No human hair, skin limbs, clothing or extra held weapon.

1254原生RGBA仅alpha<=8统一清理及45px透明padding至1344；native root[574.25, 1208]→padded[619.25, 1253]，坐标仅元数据，不做逐帧平移/缩放/旋转/镜像/warp或脚底吸附。木剑体尖端不是脚底。

实际查看native明暗contact、1:1木足grid和交付512/128contact：True。未观看原速整段，不冒称时间连续性通过；userReviewConfirmed=false、releaseReady=false、Unitynot_started。

技术核验：`E:\work\lingfu-duiyi-art\qa\continuation-20261127\taomujianling-hurt-runtime-v2-final-verification.json`；精确文件SHA：`E:\work\lingfu-duiyi-art\records\continuation-20261127\taomujianling-hurt-owned-files.json`。

## 实际观察

实际查看原生明暗联系表：impact与recoil分别闭右眼、闭左眼并缩起桃枝，ease与recover重新睁眼并展开桃枝。桃木剑体保持刚性直立，护手下圆脸、玉眼、顶端长握柄桃花、两条桃枝、玉饰红穗青丝带和两只圆木足均完整；没有人类肢体或额外手持剑。01/02原v1有明显脚位漂移，已各用一次真实AI编辑至v2，原v1保留且不用于运行帧。

已实际查看1:1木足grid。修后01/02足底Y为1209/1208与1209/1209，03/04为1209/1210和1211/1211，母图1208/1208；左足proxy466/461/458.5/460、右足685.5/687/691/686.5，与母图464/686仅数像素差。明确未用剑尖当脚底，未做任何逐帧平移缩放吸附。原01/02的71–82.5px左足偏移已由真实新绘修复。

## 全部WARN

```json
{
  "id": "original_speed_hurt_requires_human_review",
  "severity": "review_required",
  "note": "静态联系表已实看；未通过GUI观看400ms原速整段，70/90/100/140ms节奏及custom:recoil@160ms需用户审核。"
}
```

```json
{
  "id": "wood_branch_ribbon_volume_continuity_review",
  "severity": "review_required",
  "note": "桃枝缩展、交替闭眼、丝带与红穗微量形变需整段审核，静态未见漏肢或裁切。"
}
```

```json
{
  "id": "superseded_v1_frame01_capture_recovery_incident",
  "severity": "review_required",
  "note": "已弃用的hurt01-v1发生本地cache路径解析错误：同exec保存回执但source在后续exec恢复，sourceCopySameExec=false；原receipt.recordedAt被恢复helper覆盖，未保留其完整原字节。原outputHint、错误路径、原ref、缓存与source SHA一致均有incident；当前运行01-v2严格同exec复制。",
  "incident": "records/continuation-20261127/taomujianling-hurt-frame01-capture-incident-v1.json"
}
```

```json
{
  "id": "native_visible_margin_below_requested24",
  "frame": 1,
  "severity": "review_required",
  "value": [
    251,
    22,
    163,
    45
  ],
  "files": [
    "animations/collectible-f01-minion-05/front3q/hurt/source/frame-01-v2.png"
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
    "animations/collectible-f01-minion-05/front3q/hurt/source/frame-01-v2.png"
  ]
}
```

```json
{
  "id": "native_visible_margin_below_requested24",
  "frame": 2,
  "severity": "review_required",
  "value": [
    259,
    20,
    163,
    45
  ],
  "files": [
    "animations/collectible-f01-minion-05/front3q/hurt/source/frame-02-v2.png"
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
    "animations/collectible-f01-minion-05/front3q/hurt/source/frame-02-v2.png"
  ]
}
```

```json
{
  "id": "native_visible_margin_below_requested24",
  "frame": 3,
  "severity": "review_required",
  "value": [
    208,
    23,
    145,
    44
  ],
  "files": [
    "animations/collectible-f01-minion-05/front3q/hurt/source/frame-03-v1.png"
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
    "animations/collectible-f01-minion-05/front3q/hurt/source/frame-03-v1.png"
  ]
}
```

```json
{
  "id": "native_visible_margin_below_requested24",
  "frame": 4,
  "severity": "review_required",
  "value": [
    192,
    21,
    156,
    43
  ],
  "files": [
    "animations/collectible-f01-minion-05/front3q/hurt/source/frame-04-v1.png"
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
    "animations/collectible-f01-minion-05/front3q/hurt/source/frame-04-v1.png"
  ]
}
```


## 捕获例外与全部实际尝试


运行帧01/02选用真实新绘v2；原v1保留。已弃用的01-v1回执在同exec写入，但源复制因本地路径解析错误在后续exec恢复；sourceCopySameExec=false，recoveredInFollowingExec=true。恢复helper覆盖原receipt.recordedAt，原回执完整原字节未保留，禁止称其为原始raw档案。精确outputHint、最初错误路径、原ref与真实缓存/工作区SHA见：`E:\work\lingfu-duiyi-art\records\continuation-20261127\taomujianling-hurt-frame01-capture-incident-v1.json`。此例外未放宽当前运行帧校验。

### 未入选原生图：`E:\work\lingfu-duiyi-art\animations\collectible-f01-minion-05\front3q\hurt\source\frame-01-v1.png`

- SHA-256：`cabbf5a48792b37a73173adeb67a37aa5cad92200a6d457a9309c9b0d721cf01`
- 原始生成参考如下；无拼图。
- 实际参考图：`E:\work\lingfu-duiyi-art\art\characters\collectible-f01-minion-05-master-v1.png`
- 用途：An anthropomorphic peachwood SWORD SPIRIT, not a human carrying a sword: one broad short pointed honey-brown carved wooden blade body, friendly pale round face inset below ornate cloud-scroll gold/wood crossguard, big teal-jade eyes, exactly two peach-bud/leaf twig arms and two round log feet. Grip rises above face with teal wrap and one pink peach blossom at pommel; jade/ivory taiji crossguard medallion, round jade chest charm, small ivory bead/red tassel, teal ribbons and jade-bead tassel remain complete. No human hair, skin limbs, clothing or extra held weapon.

### 未入选原生图：`E:\work\lingfu-duiyi-art\animations\collectible-f01-minion-05\front3q\hurt\source\frame-02-v1.png`

- SHA-256：`b5b96e493a42516bf728f6db5f5007f061532a76f85dbec7dc337bce54e23978`
- 原始生成参考如下；无拼图。
- 实际参考图：`E:\work\lingfu-duiyi-art\art\characters\collectible-f01-minion-05-master-v1.png`
- 用途：An anthropomorphic peachwood SWORD SPIRIT, not a human carrying a sword: one broad short pointed honey-brown carved wooden blade body, friendly pale round face inset below ornate cloud-scroll gold/wood crossguard, big teal-jade eyes, exactly two peach-bud/leaf twig arms and two round log feet. Grip rises above face with teal wrap and one pink peach blossom at pommel; jade/ivory taiji crossguard medallion, round jade chest charm, small ivory bead/red tassel, teal ribbons and jade-bead tassel remain complete. No human hair, skin limbs, clothing or extra held weapon.
