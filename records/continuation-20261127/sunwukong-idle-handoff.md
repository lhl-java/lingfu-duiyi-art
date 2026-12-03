# 孙悟空 idle 完整候选接续

完整包：`delivery/animations/classic-xiyou-sunwukong/front3q/idle/animation.json`；审核预览：`delivery/animations/classic-xiyou-sunwukong/front3q/idle/previews/index.html`。原生独立新绘4张，时序[500, 420, 180, 500]ms，总1600ms，loop=True，事件[]。

逐图实际参考图绝对路径、用途、提示词及回执：`records/continuation-20261127/sunwukong-idle-reference-list.md` 与 `records/continuation-20261127/sunwukong-idle-reference-list.json`。每call前实际view_image母图，同一路径实际referenced_image_paths输入；返回同exec保存byte-identical源PNG、generation、receipt与successcall。内置image_gen；实际model/quality未披露null。无参考拼图。

唯一PRIMARY：`E:\work\lingfu-duiyi-art\classic-expansion-20261129\sunwukong-master-v1\source.png`。用途：用户已批准金猴身份、金箍无羽冠、红巾金玉甲白裤青带、画面左解剖右手一根完整红金如意棒、画面右空左手和完整卷金尾，以及道家Q版软绘风格。

1254原生RGBA只统一alpha≤8清理并加45px透明边到1344，scale1。boot-only根[637,1196]→[682,1241]为元数据；无逐帧平移、旋转、缩放、镜像、复制、反放或鞋底吸附。atlas固定单元无trim；四GIF为512/128明暗原时序预览。

实际查看native明暗contact、1:1靴底grid和交付512/128contact：True。未GUI观看原速整段，不声称原速验收；userReviewConfirmed=false，Unitynot_started，releaseReady=false。

技术核验：`qa/continuation-20261127/sunwukong-idle-final-verification.json`；精确文件和SHA：`records/continuation-20261127/sunwukong-idle-owned-files.json`。Git和总索引由主窗口统一保存/Push，本工作者未操作。

## 实际观察

实际查看原生明暗联系表：四张分别为睁眼安定、胸肩轻吸气、双眼闭合眨眼、睁眼呼气。金猴脸、圆耳、金箍无羽冠、红巾金玉甲白裤青带、单根红金如意棒、画右空左手和完整画右卷金尾均保持；吸气帧头发与胸肩略抬，不是复制或反向帧。

实际查看原生1:1靴底网格：棕金左右靴完整，native鞋底围绕母图1196/1187只出现约1px轮廓差异，未做平移、缩放或鞋底吸附。四帧有效alpha边界离画布至少36px；无可见裁切。

## 全部WARN（原值）

```json
{
  "id": "native_joint_volume_and_loop_need_originalspeed_review",
  "severity": "review_required",
  "note": "四帧原生contact/1:1grid已看；吸气肩胸与发梢略升、尾卷细节有独立笔触变化。尚未GUI观看1600ms整段，循环衔接、128游戏尺寸感知仍待用户原速审核。"
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 1,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/classic-xiyou-sunwukong/front3q/idle/source/frame-01-v1.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 2,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/classic-xiyou-sunwukong/front3q/idle/source/frame-02-v1.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 3,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/classic-xiyou-sunwukong/front3q/idle/source/frame-03-v1.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 4,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/classic-xiyou-sunwukong/front3q/idle/source/frame-04-v1.png"
  ]
}
```

