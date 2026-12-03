# 霜眉剑师 idle 完整候选接续

完整包：`E:\work\lingfu-duiyi-art\delivery\animations\collectible-f01-minion-07\front3q\idle\animation.json`；预览：`E:\work\lingfu-duiyi-art\delivery\animations\collectible-f01-minion-07\front3q\idle\previews\index.html`。

实际独立新绘4张，时序[500, 420, 180, 500]ms，总1600ms，loop=True，事件[]。

逐图实际参考绝对路径、用途和回执：`E:\work\lingfu-duiyi-art\records\continuation-20261127\shuangmeijianshi-idle-reference-list.md`。

唯一PRIMARY：`E:\work\lingfu-duiyi-art\art\characters\collectible-f01-minion-07-master-v1.png`；用途：Kind elderly FEMALE grandmother sword teacher, softly rounded wrinkled face, warm brown eyes, thick white frost eyebrows, no beard/moustache, silver-white compact high bun with gold-cloud jade hairpin/tiny ivory flowers and jade ribbons. Jade-green/ivory robe with thick ivory FUR collar/sleeves/hem, warm-gold clouds, dark-jade loose trousers, low dark-jade ivory-soled boots/gold-jade clasps, jade rings/green tassels. Two elderly feminine hands stack on ONE SHEATHED sword pommel slightly viewer-left in front. Long charcoal-jade gold-decorated scabbard, white-jade taiji charm, jade ornaments/green tassels. Never a man, young girl, cane, exposed blade or second sword.

1254原生RGBA仅alpha<=8统一清理及45px透明padding至1344；native root[677.5, 1225]→padded[722.5, 1270]，坐标仅元数据，不做逐帧平移/缩放/旋转/镜像/warp或脚底吸附。剑鞘、流苏和衣袍尖端不是脚底。

实际查看native明暗contact、1:1靴底grid和交付512/128contact：True。未观看原速整段，不冒称时间连续性通过；userReviewConfirmed=false、releaseReady=false、Unitynot_started。

技术核验：`E:\work\lingfu-duiyi-art\qa\continuation-20261127\shuangmeijianshi-idle-runtime-v2-final-verification.json`；精确文件SHA：`E:\work\lingfu-duiyi-art\records\continuation-20261127\shuangmeijianshi-idle-owned-files.json`。

## 实际观察

已实际查看霜眉剑师native明暗contact与1:1靴底grid。四张为休息、轻微肩颈吸气、闭眼微笑眨眼、呼气恢复；白发白眉圆润皱纹老太太脸、无胡子，玉/象牙/金纹厚毛领服装保留。两只年长女性手全程叠握画面左前唯一完整黑金入鞘剑，白玉太极佩与绿穗齐全，没有拔刀、第二剑或拐杖。

冻结native根[677.5,1225]→[722.5,1270]保持元数据。固定双靴ROI当前alpha>8/bottom7px观测：左support538.5..541.5/sole1212..1215，右817.5..819/1225..1228，母图同口径539.5/1212和818/1225；冻结登记使用bottom6px另口径，仍保留原537.5/1211、817.5/1224，不据此改根或对齐图像。可见鞋体与地面高度稳定，未平移/缩放/warp/镜像/鞋底吸附。

## 全部WARN

```json
{
  "id": "pending_user_original_speed_idle_cycle_review",
  "severity": "review_required",
  "note": "未GUI观看1600ms整段回环，需用户512/128明暗原速审核呼吸/眨眼/回环节奏；0自授人审，Unity未验证。"
}
```

```json
{
  "id": "native_hair_fur_ribbon_strokes_require_review",
  "severity": "review_required",
  "note": "各帧白发/毛边/丝带有真实绘制纹理细差，需原速确认128实际尺度体积与边缘稳定性。"
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 1,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/collectible-f01-minion-07/front3q/idle/source/frame-01-v1.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 2,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/collectible-f01-minion-07/front3q/idle/source/frame-02-v1.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 3,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/collectible-f01-minion-07/front3q/idle/source/frame-03-v1.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 4,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/collectible-f01-minion-07/front3q/idle/source/frame-04-v1.png"
  ]
}
```

