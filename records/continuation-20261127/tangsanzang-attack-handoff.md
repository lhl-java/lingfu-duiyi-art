# 唐三藏 attack 完整候选接续

完整包：`delivery/animations/classic-xiyou-tangsanzang/front3q/attack/animation.json`；审核：`delivery/animations/classic-xiyou-tangsanzang/front3q/attack/previews/index.html`。实际新源图6张，runtime选6张，时序[100, 140, 70, 90, 100, 140]ms，总640ms；loop=False，事件[{"name": "hit", "atMs": 240}]。

逐成图实际参考绝对路径及用途：`records/continuation-20261127/tangsanzang-attack-reference-list.md` 与 `records/continuation-20261127/tangsanzang-attack-reference-list.json`。每次生成前实际tools.view_image打开全部选定输入并真正传入referenced_image_paths；默认approved唐三藏native为唯一PRIMARY，必要一次精准edit才加本动作问题帧为SECONDARY并逐帧记实。无参考拼图、其他角色或API Key；宿主image_gen实际model/quality未披露null。

PRIMARY：`E:\work\lingfu-duiyi-art\classic-expansion-20261129\tangsanzang-master-v1\source.png`；用途：已批准清秀温和青年无须和尚、红金莲冠玉饰/象牙头巾飘带、红金格袈裟象牙袍金鞋、画面左解剖右手完整直木杆金莲圆环挂环佛杖、画面右左手单手祝福与木念珠及道家Q版绘画材质。风格不改变和尚身份。

原生1254RGBA，统一alpha≤8清理且每边45px透明补到1344，scale1；独立boot-only根[639.75,1206]→[684.75,1251]仅元数据，佛杖底和衣摆不是地面。禁止逐帧平移/fit/缩放/镜像/复制。4080×2720固定3×2atlas无trim无旋转，6使用单元；四GIF为512/128明暗真时序预览。

已实际查看原生明暗contact、1:1靴底grid及交付512/128contacts：True。未GUI观看原速整段，不声称原速验收。用户尚未验收／待审核，Unitynot_started，releaseReady=false。

像素/来源/时序技术验证：`qa/continuation-20261127/tangsanzang-attack-final-verification.json`，不代替视觉验收。源PNG/generation/receipt立即落盘，birth-plan不改写；必要修图另存v2和runtime选帧plan。

本工作者不操作Git/index/HEAD、总索引、README或其他角色。精确拥有文件：`records/continuation-20261127/tangsanzang-attack-owned-files.json`，交主窗口统一保存和push。

## 实际观察

Six true independent original drawings read ready→left-elbow/palm preparation→controlled forward left-palm warding seal at hit240ms→further palm/sleeve followthrough→palm retracts to chest→serene one-handed rest. Full youthful clean-shaven monk face,crown/jade,ivory head covering/streamers,red-gold grid kasaya,cloud robe and shoes remain. Right hand viewer-left holds one complete upright straight dark-wood gold lotus/round-ring Buddhist staff throughout; left hand keeps brown rosary. No detached effect,extra weapon or copied phase. Native contact actually inspected. The sleeve/robe and face detail continuity during full640ms one-shot still requires original-speed user judgement.

Native1:1 shoe grid actually inspected. Master left/right sole1206/1204 and lower7 proxies496.5/784. Frames1–6 left soles1206/1207/1204/1205/1207/1205,right1206/1206/1204/1205/1205/1203; left lower7 proxies498/489/495/495/496.5/495.5,right785.5/786/786/785/782.5/782.5. Small hand-drawn sole contour variation including frame2 left shoe, no large whole-foot relocation visible in grid. Both shoes retain native scale and support near master; staff finial/robe excluded from foot measurement. Fixed own metadata root639.75/1206→684.75/1251 only, no per-frame translation/scale/fit/warp/mirror/snapping. Low-alpha speck near frame6 ear measured maximum alpha1 and is removed only by uniform allowed alphaLE8 cleanup; no new pixel masking.

## 全部发布 WARN（原样值）

```json
{
  "id": "whole_action_user_review_pending",
  "severity": "review_required",
  "value": "Native contact and1:1 boot grid truly inspected; whole640ms attack including hit@240ms remains user original-speed review pending. No GUI playback claim."
}
```

```json
{
  "id": "attack_forward_palm_sleeve_and_detail_continuity",
  "severity": "review_required",
  "value": "Pose sequence is readable in actual contacts, but newly drawn head/crown/face/robe-fold/streamer/rosary contours change. Left palm expands and sleeve opens through frames2–4 then retracts briskly at5; assess640ms at512/128."
}
```

```json
{
  "id": "attack_native_shoe_contour_variation",
  "severity": "review_required",
  "value": "Frame2 lower7 left sole proxy489 differs from master496.5; soles across6 drawings remain around1203–1207. Native shoe-only grid reviewed, no pixel realignment; original-speed planted-foot stability still needs user review."
}
```

```json
{
  "id": "unity_atlas_runtime_unverified",
  "severity": "review_required",
  "value": "3x2atlas4080x2720,8px outerpadding/16px gap,noextrusion; Unity import/filter/compression and640ms one-shot not_started."
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 1,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/classic-xiyou-tangsanzang/front3q/attack/source/frame-01-v1.png"
  ]
}
```

```json
{
  "id": "native_visible_margin_below_requested24",
  "frame": 2,
  "severity": "review_required",
  "value": [
    215,
    23,
    171,
    47
  ],
  "files": [
    "animations/classic-xiyou-tangsanzang/front3q/attack/source/frame-02-v1.png"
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
    "animations/classic-xiyou-tangsanzang/front3q/attack/source/frame-02-v1.png"
  ]
}
```

```json
{
  "id": "native_visible_margin_below_requested24",
  "frame": 3,
  "severity": "review_required",
  "value": [
    209,
    20,
    192,
    50
  ],
  "files": [
    "animations/classic-xiyou-tangsanzang/front3q/attack/source/frame-03-v1.png"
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
    "animations/classic-xiyou-tangsanzang/front3q/attack/source/frame-03-v1.png"
  ]
}
```

```json
{
  "id": "native_visible_margin_below_requested24",
  "frame": 4,
  "severity": "review_required",
  "value": [
    204,
    16,
    128,
    49
  ],
  "files": [
    "animations/classic-xiyou-tangsanzang/front3q/attack/source/frame-04-v1.png"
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
    "animations/classic-xiyou-tangsanzang/front3q/attack/source/frame-04-v1.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 5,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/classic-xiyou-tangsanzang/front3q/attack/source/frame-05-v1.png"
  ]
}
```

```json
{
  "id": "native_visible_margin_below_requested24",
  "frame": 6,
  "severity": "review_required",
  "value": [
    202,
    21,
    243,
    49
  ],
  "files": [
    "animations/classic-xiyou-tangsanzang/front3q/attack/source/frame-06-v1.png"
  ],
  "note": "Raw source retained. Padding does not restore any off-canvas weapon or body pixels. No art acceptance."
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 6,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/classic-xiyou-tangsanzang/front3q/attack/source/frame-06-v1.png"
  ]
}
```

