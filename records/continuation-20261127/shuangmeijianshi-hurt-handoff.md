# 霜眉剑师 hurt 完整候选接续

完整包：`E:\work\lingfu-duiyi-art\delivery\animations\collectible-f01-minion-07\front3q\hurt\animation.json`；预览：`E:\work\lingfu-duiyi-art\delivery\animations\collectible-f01-minion-07\front3q\hurt\previews\index.html`。

实际独立新绘4张，时序[70, 90, 100, 140]ms，总400ms，loop=False，事件[{'name': 'custom:recoil', 'atMs': 160}]。

逐图实际参考绝对路径、用途和回执：`E:\work\lingfu-duiyi-art\records\continuation-20261127\shuangmeijianshi-hurt-reference-list.md`。

唯一PRIMARY：`E:\work\lingfu-duiyi-art\art\characters\collectible-f01-minion-07-master-v1.png`；用途：Kind elderly FEMALE grandmother sword teacher, softly rounded wrinkled face, warm brown eyes, thick white frost eyebrows, no beard/moustache, silver-white compact high bun with gold-cloud jade hairpin/tiny ivory flowers and jade ribbons. Jade-green/ivory robe with thick ivory FUR collar/sleeves/hem, warm-gold clouds, dark-jade loose trousers, low dark-jade ivory-soled boots/gold-jade clasps, jade rings/green tassels. Two elderly feminine hands stack on ONE SHEATHED sword pommel slightly viewer-left in front. Long charcoal-jade gold-decorated scabbard, white-jade taiji charm, jade ornaments/green tassels. Never a man, young girl, cane, exposed blade or second sword.

1254原生RGBA仅alpha<=8统一清理及45px透明padding至1344；native root[677.5, 1225]→padded[722.5, 1270]，坐标仅元数据，不做逐帧平移/缩放/旋转/镜像/warp或脚底吸附。剑鞘、流苏和衣袍尖端不是脚底。

实际查看native明暗contact、1:1靴底grid和交付512/128contact：True。未观看原速整段，不冒称时间连续性通过；userReviewConfirmed=false、releaseReady=false、Unitynot_started。

技术核验：`E:\work\lingfu-duiyi-art\qa\continuation-20261127\shuangmeijianshi-hurt-runtime-v2-final-verification.json`；精确文件SHA：`E:\work\lingfu-duiyi-art\records\continuation-20261127\shuangmeijianshi-hurt-owned-files.json`。

## 实际观察

已实际查看native明暗contact与1:1靴底grid：impact短促皱眉/单眼闭合，recoil肩颈稍后坐，ease缓解，recover回到慈祥微笑。四张独立真绘；白发白眉皱纹老太太、无胡子、厚毛领玉象牙金服饰保持。双手始终叠握/控制画面左前同一把完整黑金入鞘剑，白玉太极佩及绿穗保留，没有拔剑、变年轻或变男性。

当前alpha>8/bottom7px只读鞋底观测：左support538..540/sole1213..1215，右818..820.5/1226；母图同口径539.5/1212和818/1225。双靴位置稳定，动作在表情肩颈与小幅衣摆关节中，未全体搬动。冻结root与bottom6登记不改，固定45pad无对齐。

## 全部WARN

```json
{
  "id": "pending_user_original_speed_hurt_review",
  "severity": "review_required",
  "note": "未GUI观看400ms整段，需用户512/128明暗原速审核受击强度、缓解与恢复衔接；0自授人审，Unity未验证。"
}
```

```json
{
  "id": "fur_robe_and_recoil_volume_requires_review",
  "severity": "review_required",
  "note": "impact衣摆/毛领横向展开与head/shoulder反应保留为真实动作，需原速确认体积连贯。"
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 1,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/collectible-f01-minion-07/front3q/hurt/source/frame-01-v1.png"
  ]
}
```

```json
{
  "id": "native_visible_margin_below_requested24",
  "frame": 2,
  "severity": "review_required",
  "value": [
    187,
    35,
    163,
    21
  ],
  "files": [
    "animations/collectible-f01-minion-07/front3q/hurt/source/frame-02-v1.png"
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
    "animations/collectible-f01-minion-07/front3q/hurt/source/frame-02-v1.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 3,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/collectible-f01-minion-07/front3q/hurt/source/frame-03-v1.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 4,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/collectible-f01-minion-07/front3q/hurt/source/frame-04-v1.png"
  ]
}
```

