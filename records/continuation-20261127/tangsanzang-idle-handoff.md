# 唐三藏 idle 完整候选接续

完整包：`delivery/animations/classic-xiyou-tangsanzang/front3q/idle/animation.json`；审核：`delivery/animations/classic-xiyou-tangsanzang/front3q/idle/previews/index.html`。实际新源图5张，runtime选4张，时序[500, 420, 180, 500]ms，总1600ms；loop=True，事件[]。

逐成图实际参考绝对路径及用途：`records/continuation-20261127/tangsanzang-idle-reference-list.md` 与 `records/continuation-20261127/tangsanzang-idle-reference-list.json`。每次生成前实际tools.view_image打开全部选定输入并真正传入referenced_image_paths；默认approved唐三藏native为唯一PRIMARY，必要一次精准edit才加本动作问题帧为SECONDARY并逐帧记实。无参考拼图、其他角色或API Key；宿主image_gen实际model/quality未披露null。

PRIMARY：`E:\work\lingfu-duiyi-art\classic-expansion-20261129\tangsanzang-master-v1\source.png`；用途：已批准清秀温和青年无须和尚、红金莲冠玉饰/象牙头巾飘带、红金格袈裟象牙袍金鞋、画面左解剖右手完整直木杆金莲圆环挂环佛杖、画面右左手单手祝福与木念珠及道家Q版绘画材质。风格不改变和尚身份。

原生1254RGBA，统一alpha≤8清理且每边45px透明补到1344，scale1；独立boot-only根[639.75,1206]→[684.75,1251]仅元数据，佛杖底和衣摆不是地面。禁止逐帧平移/fit/缩放/镜像/复制。2720×2720固定2×2atlas无trim无旋转，4使用单元；四GIF为512/128明暗真时序预览。

已实际查看原生明暗contact、1:1靴底grid及交付512/128contacts：True。未GUI观看原速整段，不声称原速验收。用户尚未验收／待审核，Unitynot_started，releaseReady=false。

像素/来源/时序技术验证：`qa/continuation-20261127/tangsanzang-idle-final-verification.json`，不代替视觉验收。源PNG/generation/receipt立即落盘，birth-plan不改写；必要修图另存v2和runtime选帧plan。

本工作者不操作Git/index/HEAD、总索引、README或其他角色。精确拥有文件：`records/continuation-20261127/tangsanzang-idle-owned-files.json`，交主窗口统一保存和push。

## 实际观察

Four independently generated drawings selected: warm open-eye rest -> subtle raised chest/head inhale -> closed eyes brief blink with tiny lower shoulder shift -> eyes reopen and chest/head soften exhale. Full red-gold lotus crown/jade,ivory streamers,red-gold grid kasaya/ivory cloud robe/shoes,clean-shaven youthful face and both proper hands persist. Anatomical right viewer-left holds one straight complete gold lotus/round ring dark-wood Buddhist staff, left viewer-right single prayer hand with wood rosary. Motion amplitude deliberately small and face/cloth/streamer detail continuity must be judged in actual1600ms loop. First exhale4-v1 had low-alpha backdrop reaching top edge; one real correction4-v2 removed it while preserving silhouette and pose,selected via immutable runtime-v2; no second correction.

Actual native1:1 boots inspected. Master measured proxy496.5/784 with soles1206/1204; frozen authoritative registration preserves own root639.75/1206 and plan proxies496/783.5. Selected frame left soles1206/1206/1205/1205,right1204/1205/1202/1203; lower7 proxies left496.5/495.5/496.5/496.5,right782.5/787.5/783.5/783.5. Small contour changes only; boots remain planted near original supports with no final inward jump. Staff ferrule stays outside shoe ROIs. Metadata root unchanged; no alignment,transform or snapping.

## 全部发布 WARN（原样值）

```json
{
  "id": "whole_action_user_review_pending",
  "severity": "review_required",
  "value": "Native light/dark contact and1:1 boot grid truly viewed. Actual1600ms breathing/blink loop remains user-review pending; no GUI playback claim."
}
```

```json
{
  "id": "idle_small_amplitude_face_cloth_and_crown_continuity",
  "severity": "review_required",
  "value": "Breathing is subtle,blink frame3 readable. Crown/eye/head contours,red kasaya folds,ivory streamer and rosary detail change across fresh drawings; review actual1600ms cycle at512 and128."
}
```

```json
{
  "id": "exhale_single_true_alpha_correction",
  "severity": "review_required",
  "frame": 4,
  "value": "Original4-v1 retained as unselected WIP with translucent backdrop at top. One actual image edit using native master+target produced4-v2; halo removed in actual native view, runtime selectsv2. No procedural masking beyond standardalphaLE8."
}
```

```json
{
  "id": "unity_atlas_runtime_unverified",
  "severity": "review_required",
  "value": "2x2 atlas2720x2720,8px outerpadding/16px gaps,noextrusion; Unity import/filter/compression and loop1600ms not_started."
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 1,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/classic-xiyou-tangsanzang/front3q/idle/source/frame-01-v1.png"
  ]
}
```

```json
{
  "id": "native_visible_margin_below_requested24",
  "frame": 2,
  "severity": "review_required",
  "value": [
    209,
    19,
    244,
    48
  ],
  "files": [
    "animations/classic-xiyou-tangsanzang/front3q/idle/source/frame-02-v1.png"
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
    "animations/classic-xiyou-tangsanzang/front3q/idle/source/frame-02-v1.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 3,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/classic-xiyou-tangsanzang/front3q/idle/source/frame-03-v1.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 4,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/classic-xiyou-tangsanzang/front3q/idle/source/frame-04-v2.png"
  ]
}
```


## 原生选帧

实际新源图5张，交付4帧。仅frame04使用一次真实图像编辑，以母图和原问题frame04-v1作为实际输入清除半透明背景。runtime-v2选择frame04-v2，birth-plan及v1均保留；未选v1参考另列在逐图参考MD/JSON。
