# 孙悟空 attack 完整候选接续

完整包：`delivery/animations/classic-xiyou-sunwukong/front3q/attack/runtime-v3/animation.json`；审核预览：`delivery/animations/classic-xiyou-sunwukong/front3q/attack/runtime-v3/previews/index.html`。原生独立新绘6张，时序[100, 140, 70, 90, 100, 140]ms，总640ms，loop=False，事件[{'name': 'hit', 'atMs': 240}]。

逐图实际参考图绝对路径、用途、提示词及回执：`records/continuation-20261127/sunwukong-attack-v3-reference-list.md` 与 `records/continuation-20261127/sunwukong-attack-v3-reference-list.json`。每call前实际view_image母图，同一路径实际referenced_image_paths输入；返回同exec保存byte-identical源PNG、generation、receipt与successcall。内置image_gen；实际model/quality未披露null。无参考拼图。

唯一PRIMARY：`E:\work\lingfu-duiyi-art\classic-expansion-20261129\sunwukong-master-v1\source.png`。用途：用户已批准金猴身份、金箍无羽冠、红巾金玉甲白裤青带、画面左解剖右手一根完整红金如意棒、画面右空左手和完整卷金尾，以及道家Q版软绘风格。

1254原生RGBA只统一alpha≤8清理并加45px透明边到1344，scale1。boot-only根[637,1196]→[682,1241]为元数据；无逐帧平移、旋转、缩放、镜像、复制、反放或鞋底吸附。atlas固定单元无trim；四GIF为512/128明暗原时序预览。

实际查看native明暗contact、1:1靴底grid和交付512/128contact：True。未GUI观看原速整段，不声称原速验收；userReviewConfirmed=false，Unitynot_started，releaseReady=false。

技术核验：`qa/continuation-20261127/sunwukong-attack-runtime-v3-final-verification.json`；精确文件和SHA：`records/continuation-20261127/sunwukong-attack-v3-owned-files.json`。Git和总索引由主窗口统一保存/Push，本工作者未操作。

## 实际观察

实际查看原生明暗contact及1:1靴底grid：ready→windup→strike→followthrough→retract→recover可区分，单一完整红金棒仅在画面左解剖右手，画面右空左手配合；金猴脸、金箍无羽冠、红巾金玉甲白裤青带及完整卷金尾保留。第1帧v2解剖重绘后，原先外跨的左脚回到身体下方。只完成静态联系表核查，未GUI观看原速整段。

冻结native根[637,1196]仅元数据。第1帧原左靴support约317.5/y1203→v2约451.5/y1191；与第2帧完整左靴约434.5/y1206的横差由117px降到17px。完整左靴观察需扩展到x180..570，第3帧左鞋部分超出冻结x400..570ROI，原自动proxy423.5并非完整鞋底中心，扩展测量约395.5；第2→3左鞋横差约39px，右鞋781→817.5约36.5px。真实轻微站姿、鞋体积及头身位置变化保留为目验WARN；未平移、缩放或鞋底吸附。

## 全部WARN（原值）

```json
{
  "id": "pending_user_full_speed_review",
  "severity": "review_required",
  "note": "待用户以512及128明暗原速预览审核整段连续性；未自授人审，Unity未验证。"
}
```

```json
{
  "id": "remaining_boot_and_body_motion_requires_review",
  "severity": "review_required",
  "frames": [
    1,
    2,
    3,
    4,
    5,
    6
  ],
  "note": "已修复原frame1→2左靴117px跳动；仍有2→3完整左靴约39px及右靴36.5px横向变化与15px以内鞋底高低变化，须原速目验，不能称固定脚位通过。"
}
```

```json
{
  "id": "fixed_left_boot_roi_partially_crops_frame3",
  "severity": "measurement_caveat",
  "frame": 3,
  "region": [
    400,
    1060,
    570,
    1245
  ],
  "supplementalBootOnlyRegion": [
    180,
    1060,
    570,
    1245
  ],
  "supplementalLeftSoleSupportXProxy": 395.5,
  "note": "冻结ROI自动proxy只观测到部分左靴；此补充来自实际查看完整靴底grid及只读扩展观测，不用于移动图像。"
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 1,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/classic-xiyou-sunwukong/front3q/attack/source/frame-01-v2.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 2,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/classic-xiyou-sunwukong/front3q/attack/source/frame-02-v1.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 3,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/classic-xiyou-sunwukong/front3q/attack/source/frame-03-v1.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 4,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/classic-xiyou-sunwukong/front3q/attack/source/frame-04-v1.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 5,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/classic-xiyou-sunwukong/front3q/attack/source/frame-05-v1.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 6,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/classic-xiyou-sunwukong/front3q/attack/source/frame-06-v1.png"
  ]
}
```


## 未选图和旧记录

未选原ready v1的实际参考图、用途、原提示与回执，及04失败/05未知历史说明：`E:\work\lingfu-duiyi-art\records\continuation-20261127\sunwukong-attack-unselected-reference-list.md`。旧PNG、generation、call和ref快照均保留；没有伪造未知旧结果。
