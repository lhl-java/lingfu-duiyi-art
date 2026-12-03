# 唐三藏 exit 完整候选接续

完整包：`delivery/animations/classic-xiyou-tangsanzang/front3q/exit/animation.json`；审核：`delivery/animations/classic-xiyou-tangsanzang/front3q/exit/previews/index.html`。实际新源图6张，runtime选6张，时序[80, 80, 80, 80, 80, 160]ms，总560ms；loop=False，事件[{"name": "custom:leave", "atMs": 400}]。

逐成图实际参考绝对路径及用途：`records/continuation-20261127/tangsanzang-exit-reference-list.md` 与 `records/continuation-20261127/tangsanzang-exit-reference-list.json`。每次生成前实际tools.view_image打开全部选定输入并真正传入referenced_image_paths；默认approved唐三藏native为唯一PRIMARY，必要一次精准edit才加本动作问题帧为SECONDARY并逐帧记实。无参考拼图、其他角色或API Key；宿主image_gen实际model/quality未披露null。

PRIMARY：`E:\work\lingfu-duiyi-art\classic-expansion-20261129\tangsanzang-master-v1\source.png`；用途：已批准清秀温和青年无须和尚、红金莲冠玉饰/象牙头巾飘带、红金格袈裟象牙袍金鞋、画面左解剖右手完整直木杆金莲圆环挂环佛杖、画面右左手单手祝福与木念珠及道家Q版绘画材质。风格不改变和尚身份。

原生1254RGBA，统一alpha≤8清理且每边45px透明补到1344，scale1；独立boot-only根[639.75,1206]→[684.75,1251]仅元数据，佛杖底和衣摆不是地面。禁止逐帧平移/fit/缩放/镜像/复制。4080×2720固定3×2atlas无trim无旋转，6使用单元；四GIF为512/128明暗真时序预览。

已实际查看原生明暗contact、1:1靴底grid及交付512/128contacts：True。未GUI观看原速整段，不声称原速验收。用户尚未验收／待审核，Unitynot_started，releaseReady=false。

像素/来源/时序技术验证：`qa/continuation-20261127/tangsanzang-exit-final-verification.json`，不代替视觉验收。源PNG/generation/receipt立即落盘，birth-plan不改写；必要修图另存v2和runtime选帧plan。

本工作者不操作Git/index/HEAD、总索引、README或其他角色。精确拥有文件：`records/continuation-20261127/tangsanzang-exit-owned-files.json`，交主窗口统一保存和push。

## 实际观察

Six independently generated original native drawings: soft lowered gaze and small head dip, left hand gathers a little nearer chest, closed-eye acknowledgement, eyes reopen into single-hand blessing farewell, small palm collection with lowered gaze, eyes open and serene balanced settle. This remains a subtle upright monk farewell/nod with limited left-palm travel, not a walk or disappearance. Right hand viewer-left retains complete straight dark wood gold lotus/round-ring Buddhist staff, left hand viewer-right retains brown rosary throughout. Full clean-shaven youthful monk,crown/jade,ivory head covering/streamers,red-gold grid kasaya/cloud robe and shoes preserved. Native contact was actually inspected; eye openings at4→lowered5→open6 and small hand amplitude need full560ms user review.

Actually inspected1:1 shoe-only boot grid against master. Master soles1206/1204 and lower7 proxies496.5/784. Frames1–6 left soles1206/1206/1205/1206/1206/1206,right1205/1204/1204/1205/1204/1205. Left lower7 proxies498.5/496.5/495.5/496/495.5/498,right782.5/779/784.5/785.5/785/780.5. Shoes stay close to own master supports with small contour redraw differences; no large foot relocation seen. Staff ferrule/robe hem excluded as ground. Frozen root639.75/1206→684.75/1251 is only metadata and remains unchanged. Source2 bottomline speck measured alpha at most1 and removed by same uniformalphaLE8 policy; no nonstandard pixel edit,per-frame alignment,scale,warp,mirror,snapping or duplicated native art.

## 全部发布 WARN（原样值）

```json
{
  "id": "whole_action_user_review_pending",
  "severity": "review_required",
  "value": "Native light/dark contact and1:1 boot grid truly inspected;560ms farewell with custom:leave@400ms remains user original-speed review pending. No GUI playback claim."
}
```

```json
{
  "id": "exit_subtle_nod_eye_and_palm_continuity",
  "severity": "review_required",
  "value": "Farewell is mainly gentle head/eye nod and small left-palm gather, no walking/disappearance baked into art. Eyes reopen at4,lower at5 and open at6; assess whether this double nod and limited palm travel read naturally in560ms at512/128. Crown/face/robe/streamer details vary across true drawings."
}
```

```json
{
  "id": "exit_shoe_contour_read",
  "severity": "review_required",
  "value": "Actual native grid shows shoes near master supports; right lower7 contour proxy ranges779–785.5 versus master784. No transforms applied; original-speed foot stability needs user confirmation."
}
```

```json
{
  "id": "unity_atlas_runtime_unverified",
  "severity": "review_required",
  "value": "3x2atlas4080x2720,8px outerpadding/16px gaps,noextrusion;Unity import/filter/compression,560ms one-shot and leave callback not_started."
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 1,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/classic-xiyou-tangsanzang/front3q/exit/source/frame-01-v1.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 2,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/classic-xiyou-tangsanzang/front3q/exit/source/frame-02-v1.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 3,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/classic-xiyou-tangsanzang/front3q/exit/source/frame-03-v1.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 4,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/classic-xiyou-tangsanzang/front3q/exit/source/frame-04-v1.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 5,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/classic-xiyou-tangsanzang/front3q/exit/source/frame-05-v1.png"
  ]
}
```

```json
{
  "id": "native_visible_margin_below_requested24",
  "frame": 6,
  "severity": "review_required",
  "value": [
    208,
    23,
    252,
    48
  ],
  "files": [
    "animations/classic-xiyou-tangsanzang/front3q/exit/source/frame-06-v1.png"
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
    "animations/classic-xiyou-tangsanzang/front3q/exit/source/frame-06-v1.png"
  ]
}
```

