# 孙悟空 exit 完整候选接续

完整包：`delivery/animations/classic-xiyou-sunwukong/front3q/exit/animation.json`；审核预览：`delivery/animations/classic-xiyou-sunwukong/front3q/exit/previews/index.html`。原生独立新绘6张，时序[80, 80, 80, 80, 80, 160]ms，总560ms，loop=False，事件[{'name': 'custom:leave', 'atMs': 400}]。

逐图实际参考图绝对路径、用途、提示词及回执：`records/continuation-20261127/sunwukong-exit-reference-list.md` 与 `records/continuation-20261127/sunwukong-exit-reference-list.json`。每call前实际view_image母图，同一路径实际referenced_image_paths输入；返回同exec保存byte-identical源PNG、generation、receipt与successcall。内置image_gen；实际model/quality未披露null。无参考拼图。

唯一PRIMARY：`E:\work\lingfu-duiyi-art\classic-expansion-20261129\sunwukong-master-v1\source.png`。用途：用户已批准金猴身份、金箍无羽冠、红巾金玉甲白裤青带、画面左解剖右手一根完整红金如意棒、画面右空左手和完整卷金尾，以及道家Q版软绘风格。

1254原生RGBA只统一alpha≤8清理并加45px透明边到1344，scale1。boot-only根[637,1196]→[682,1241]为元数据；无逐帧平移、旋转、缩放、镜像、复制、反放或鞋底吸附。atlas固定单元无trim；四GIF为512/128明暗原时序预览。

实际查看native明暗contact、1:1靴底grid和交付512/128contact：True。未GUI观看原速整段，不声称原速验收；userReviewConfirmed=false，Unitynot_started，releaseReady=false。

技术核验：`qa/continuation-20261127/sunwukong-exit-runtime-v2-final-verification.json`；精确文件和SHA：`records/continuation-20261127/sunwukong-exit-owned-files.json`。Git和总索引由主窗口统一保存/Push，本工作者未操作。

## 实际观察

已实际查看native明暗contact与1:1靴底grid：六帧依次为收神、抬空左手、掌心致意、小挥手峰值、收手、结束；姿势独立，单一完整红金如意棒始终在画面左解剖右手，画面右解剖左手为空。金猴脸、圆耳金箍无羽冠、红巾金玉甲白裤青带与完整附着卷金尾保留。没有用静态图平移、缩放、镜像、反放或伪动作。

冻结native根[637,1196]→padding后[682,1241]只是元数据。原尺寸靴底grid观察：左靴support458..461（母458.5），sole1196..1198（母1196）；右靴support810.5..819（母816.5），sole1187..1190（母1187）。完整双靴位置基本稳定，真实轮廓差保留；未做鞋底吸附。头发上缘、面部表情和卷尾略有逐帧体积变化，须512/128原速目验。

## 全部WARN（原值）

```json
{
  "id": "pending_user_full_speed_review",
  "severity": "review_required",
  "note": "待用户以512及128明暗原速预览审核整段；只完成静态contact与靴底grid实际检查，未GUI播放，0自授人审，Unity未验证。"
}
```

```json
{
  "id": "native_head_fur_tail_volume_requires_playback_review",
  "severity": "review_required",
  "frames": [
    1,
    2,
    3,
    4,
    5,
    6
  ],
  "note": "挥手期间头发上缘与卷尾轮廓有真实绘制差异；双靴稳定，仍须确认原速头身体积及挥手/收手衔接。"
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 1,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/classic-xiyou-sunwukong/front3q/exit/source/frame-01-v1.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 2,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/classic-xiyou-sunwukong/front3q/exit/source/frame-02-v1.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 3,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/classic-xiyou-sunwukong/front3q/exit/source/frame-03-v1.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 4,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/classic-xiyou-sunwukong/front3q/exit/source/frame-04-v1.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 5,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/classic-xiyou-sunwukong/front3q/exit/source/frame-05-v1.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 6,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/classic-xiyou-sunwukong/front3q/exit/source/frame-06-v1.png"
  ]
}
```


## 成图与未选图

本批退场六帧均为独立真实生成且全部入选候选包，没有未选成图、失败调用或参考拼图。逐图实际绝对参考路径与用途已完整列于reference-list.md/json。
