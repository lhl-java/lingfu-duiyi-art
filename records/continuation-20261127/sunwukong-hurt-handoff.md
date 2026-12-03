# 孙悟空 hurt 完整候选接续

完整包：`delivery/animations/classic-xiyou-sunwukong/front3q/hurt/animation.json`；审核预览：`delivery/animations/classic-xiyou-sunwukong/front3q/hurt/previews/index.html`。原生独立新绘4张，时序[70, 90, 100, 140]ms，总400ms，loop=False，事件[{'name': 'custom:recoil', 'atMs': 160}]。

逐图实际参考图绝对路径、用途、提示词及回执：`records/continuation-20261127/sunwukong-hurt-reference-list.md` 与 `records/continuation-20261127/sunwukong-hurt-reference-list.json`。每call前实际view_image母图，同一路径实际referenced_image_paths输入；返回同exec保存byte-identical源PNG、generation、receipt与successcall。内置image_gen；实际model/quality未披露null。无参考拼图。

唯一PRIMARY：`E:\work\lingfu-duiyi-art\classic-expansion-20261129\sunwukong-master-v1\source.png`。用途：用户已批准金猴身份、金箍无羽冠、红巾金玉甲白裤青带、画面左解剖右手一根完整红金如意棒、画面右空左手和完整卷金尾，以及道家Q版软绘风格。

1254原生RGBA只统一alpha≤8清理并加45px透明边到1344，scale1。boot-only根[637,1196]→[682,1241]为元数据；无逐帧平移、旋转、缩放、镜像、复制、反放或鞋底吸附。atlas固定单元无trim；四GIF为512/128明暗原时序预览。

实际查看native明暗contact、1:1靴底grid和交付512/128contact：True。未GUI观看原速整段，不声称原速验收；userReviewConfirmed=false，Unitynot_started，releaseReady=false。

技术核验：`qa/continuation-20261127/sunwukong-hurt-runtime-v2-final-verification.json`；精确文件和SHA：`records/continuation-20261127/sunwukong-hurt-owned-files.json`。Git和总索引由主窗口统一保存/Push，本工作者未操作。

## 实际观察

实际查看runtime-v2原生明暗联系表：impact闭眼咬牙、recoil闭眼张口后仰、ease单眼张开缓冲、recover重回睁眼笑脸。猴脸/圆耳/金箍无羽冠、红巾金玉甲白裤青带、单根红金棒和画右完整卷金尾保持，未复制/镜像/反放。唯一一次精准重绘为frame01-v2下肢，原v1与birthplan保留；v2实际母图+v1双输入均先打开。

实际查看runtime-v2原生1:1靴底grid。原frame1-v1右靴支撑880到frame2 773的107px跳变，经一次重绘后frame1-v2为781，前两帧差8px。仍有frame2 773到ease814.5的41.5px真实脚位恢复、左右靴轮廓数px变化，未进行程序位移/缩放/鞋底吸附。v2对母图817附近目标仍约35.5px偏左，不能声称根点锁定已验收。

## 全部WARN（原值）

```json
{
  "id": "hurt_boot_support_recovery_drift",
  "severity": "review_required",
  "frames": [
    1,
    2,
    3
  ],
  "rightBootProxyX": [
    781,
    773,
    814.5
  ],
  "masterRightBootProxyX": 816.5,
  "note": "单次真实重绘已消除原107px前两帧横跳，但前两帧右靴仍较母图偏左35.5/43.5px，ease恢复41.5px；需原速和游戏背景审核脚滑。未程序对齐，未自授通过。"
}
```

```json
{
  "id": "originalspeed_hurt_action_not_visually_reviewed",
  "severity": "review_required",
  "note": "400ms原时序四GIF技术验证不替代GUI观看/用户验收。custom:recoil按contract在160ms即ease起始，事件未擅改。"
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 1,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/classic-xiyou-sunwukong/front3q/hurt/source/frame-01-v2.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 2,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/classic-xiyou-sunwukong/front3q/hurt/source/frame-02-v1.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 3,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/classic-xiyou-sunwukong/front3q/hurt/source/frame-03-v1.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 4,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/classic-xiyou-sunwukong/front3q/hurt/source/frame-04-v1.png"
  ]
}
```

