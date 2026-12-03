# 唐三藏 enter 完整候选接续

完整包：`delivery/animations/classic-xiyou-tangsanzang/front3q/enter/animation.json`；审核：`delivery/animations/classic-xiyou-tangsanzang/front3q/enter/previews/index.html`。实际新源图6张，runtime选6张，时序[80, 80, 80, 120, 100, 100]ms，总560ms；loop=False，事件[{"name": "custom:reveal", "atMs": 240}]。

逐成图实际参考绝对路径及用途：`records/continuation-20261127/tangsanzang-enter-reference-list.md` 与 `records/continuation-20261127/tangsanzang-enter-reference-list.json`。每次生成前实际tools.view_image打开全部选定输入并真正传入referenced_image_paths；默认approved唐三藏native为唯一PRIMARY，必要一次精准edit才加本动作问题帧为SECONDARY并逐帧记实。无参考拼图、其他角色或API Key；宿主image_gen实际model/quality未披露null。

PRIMARY：`E:\work\lingfu-duiyi-art\classic-expansion-20261129\tangsanzang-master-v1\source.png`；用途：已批准清秀温和青年无须和尚、红金莲冠玉饰/象牙头巾飘带、红金格袈裟象牙袍金鞋、画面左解剖右手完整直木杆金莲圆环挂环佛杖、画面右左手单手祝福与木念珠及道家Q版绘画材质。风格不改变和尚身份。

原生1254RGBA，统一alpha≤8清理且每边45px透明补到1344，scale1；独立boot-only根[639.75,1206]→[684.75,1251]仅元数据，佛杖底和衣摆不是地面。禁止逐帧平移/fit/缩放/镜像/复制。4080×2720固定3×2atlas无trim无旋转，6使用单元；四GIF为512/128明暗真时序预览。

已实际查看原生明暗contact、1:1靴底grid及交付512/128contacts：True。未GUI观看原速整段，不声称原速验收。用户尚未验收／待审核，Unitynot_started，releaseReady=false。

像素/来源/时序技术验证：`qa/continuation-20261127/tangsanzang-enter-final-verification.json`，不代替视觉验收。源PNG/generation/receipt按逐帧真实时间保存；enter02生成exec先写回执，路径解析异常后于后续exec原字节恢复，详见独立incident；不能声称该帧源PNG同exec落盘。birth-plan不改写；必要修图另存v2和runtime选帧plan。

本工作者不操作Git/index/HEAD、总索引、README或其他角色。精确拥有文件：`records/continuation-20261127/tangsanzang-enter-owned-files.json`，交主窗口统一保存和push。

## 实际观察

Six independently generated keyframes: small knee/neck gather, left palm turns outward from chest, open palm presented, serene reveal hold at custom:reveal240ms, palm returns upright, balanced one-handed blessing rest. Full youthful clean-shaven monk identity, red-gold lotus crown/jade, ivory head covering/streamers, red-gold grid kasaya/ivory cloud robe and gold-rim shoes preserved. Anatomical right viewer-left keeps the complete straight wood/gold lotus round-ring Buddhist staff throughout; left viewer-right keeps the rosary. The entry is a calm card-game greeting, no spatial disappearance or new FX. Pose amplitude is small; exact560ms playback remains for user review.

Actually inspected native light/dark contact and1:1 boot grid. Master shoe proxies496.5/784, soles1206/1204. Frames1–6 left soles1207/1205/1205/1206/1206/1205, right1206/1211/1205/1205/1204/1204. Left lower7 proxies490.5/486/497/494/500/495.5, right783.5/776/779.5/788.5/779/784. Frame2 shows a slightly more angled right shoe and contour shifts, not a whole-body spatial step; original grid retained and user must judge original-speed foot stability. Staff finial remains outside shoe ROIs. Frozen metadata root639.75/1206→684.75/1251 unchanged; no pixel snapping,translation,scale,warp,mirror or copied frame.

## 全部发布 WARN（原样值）

```json
{
  "id": "whole_action_user_review_pending",
  "severity": "review_required",
  "value": "Native light/dark contact and1:1 boot grid truly inspected; whole560ms entry greeting with custom:reveal@240ms still needs user original-speed review. No GUI playback claim."
}
```

```json
{
  "id": "entry_face_robe_streamer_and_small_amplitude_continuity",
  "severity": "review_required",
  "value": "Fresh drawings show face/crown/robe-fold/streamer detail changes and small gesture amplitude. Review full560ms at512/128; no user acceptance inferred."
}
```

```json
{
  "id": "entry_frame02_native_shoe_contour_variation",
  "severity": "review_required",
  "frame": 2,
  "value": "Native right shoe angles differently with sole1211 (master1204) and lower7 proxy776 (master784); left proxy486 (master496.5). Shoe-only grid actually viewed; no geometry correction or alignment applied. Original-speed planted-foot read needs user review."
}
```

```json
{
  "id": "entry_frame02_native_save_recovery",
  "severity": "provenance_note",
  "frame": 2,
  "value": "Real builtin generation returned; receipt initially saved in generating exec. Cache-path regex included directory/as text, source-copy assertion failed. Same returned native PNG recovered unchanged in following exec, captureSameExec=false/recoveredInFollowingExec=true. Original mistaken receipt, old prepared call/ref and post-recovery call/ref snapshots retained; call02 pre-success raw bytes were not separately archived. Incident whitelist verifies source/cache/prompt/reference hashes. No extra generation and no service-failure claim.",
  "incident": "records/continuation-20261127/tangsanzang-enter-native-frame-02-save-incident.json"
}
```

```json
{
  "id": "unity_atlas_runtime_unverified",
  "severity": "review_required",
  "value": "3x2atlas4080x2720,8px outerpadding/16px gaps,noextrusion; Unity import/filter/compression and one-shot560ms playback not_started."
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 1,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/classic-xiyou-tangsanzang/front3q/enter/source/frame-01-v1.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 2,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/classic-xiyou-tangsanzang/front3q/enter/source/frame-02-v1.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 3,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/classic-xiyou-tangsanzang/front3q/enter/source/frame-03-v1.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 4,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/classic-xiyou-tangsanzang/front3q/enter/source/frame-04-v1.png"
  ]
}
```

```json
{
  "id": "native_visible_margin_below_requested24",
  "frame": 5,
  "severity": "review_required",
  "value": [
    208,
    23,
    239,
    48
  ],
  "files": [
    "animations/classic-xiyou-tangsanzang/front3q/enter/source/frame-05-v1.png"
  ],
  "note": "Raw source retained. Padding does not restore any off-canvas weapon or body pixels. No art acceptance."
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 5,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/classic-xiyou-tangsanzang/front3q/enter/source/frame-05-v1.png"
  ]
}
```

```json
{
  "id": "native_visible_margin_below_requested24",
  "frame": 6,
  "severity": "review_required",
  "value": [
    209,
    19,
    247,
    49
  ],
  "files": [
    "animations/classic-xiyou-tangsanzang/front3q/enter/source/frame-06-v1.png"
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
    "animations/classic-xiyou-tangsanzang/front3q/enter/source/frame-06-v1.png"
  ]
}
```

