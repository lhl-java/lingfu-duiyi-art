# 鲁智深 exit 完整候选接续

完整包：`delivery/animations/classic-shuihu-luzhishen/front3q/exit/animation.json`；审核：`delivery/animations/classic-shuihu-luzhishen/front3q/exit/previews/index.html`。实际新源图6张，runtime选6张，时序[80, 80, 80, 80, 80, 160]ms，总560ms；loop=False，事件[{"name": "custom:leave", "atMs": 400}]。

逐成图实际参考绝对路径及用途：`records/continuation-20261127/luzhishen-exit-reference-list.md` 与 `records/continuation-20261127/luzhishen-exit-reference-list.json`。每次生成前实际tools.view_image打开全部选定输入并真正传入referenced_image_paths；默认approved鲁智深native为唯一PRIMARY，必要一次精准edit才加本动作问题帧为SECONDARY并逐帧记实。无参考拼图、其他角色或API Key；宿主image_gen实际model/quality未披露null。

PRIMARY：`E:\work\lingfu-duiyi-art\classic-expansion-20261129\luzhishen-master-v1\source.png`；用途：已批准光头大须壮实体型和尚、青绿僧袍白牡丹/象牙裤、大木佛珠玉扣、画面左解剖右手完整直木杆月牙三组吊环禅杖、画面右空左手及道家Q版绘画材质。风格不改变和尚身份。

原生1254RGBA，统一alpha≤8清理且每边45px透明补到1344，scale1；独立boot-only根[640.5,1224]→[685.5,1269]仅元数据，杖底和衣摆不是地面。禁止逐帧平移/fit/缩放/镜像/复制。4080×2720固定3×2atlas无trim无旋转，6使用单元；四GIF为512/128明暗真时序预览。

已实际查看原生明暗contact、1:1靴底grid及交付512/128contacts：True。未GUI观看原速整段，不声称原速验收。用户尚未验收／待审核，Unitynot_started，releaseReady=false。

像素/来源/时序技术验证：`qa/continuation-20261127/luzhishen-exit-final-verification.json`，不代替视觉验收。源PNG/generation/receipt立即落盘，birth-plan不改写；必要修图另存v2和runtime选帧plan。

本工作者不操作Git/index/HEAD、总索引、README或其他角色。精确拥有文件：`records/continuation-20261127/luzhishen-exit-owned-files.json`，交主窗口统一保存和push。

## 实际观察

Six fresh drawings: lowered relaxed chin -> small nod and raised empty left palm with closer staff -> warm outward open-palm farewell -> left palm lowers and staff collects -> relaxed quiet guard -> gently raised chin respectful final pause. Bald scalp, thick dark beard/brows, round burly torso, green gold white-peony robe, ivory trousers and wood beads/jade trim persist. Anatomical right viewer-left is sole holder of complete straight wood crescent staff, three attached ring groups; anatomical left viewer-right stays empty. Frame2/4 collect staff inward whereas1/3/5/6 return outer position; head/shoulder volume and ring motion need original-speed560ms review. No extra opacity fade, whole-body exit or particle effect; leave event400ms delegated runtime.

Actually viewed native1:1 lower crops. Master left/right soles1224/1223; exit frame soles left1225/1223/1224/1225/1225/1225 and right1224/1223/1223/1224/1225/1224. Fixed lower7px proxies left413.5/440/415/414.5/413.5/415 vs master414; right867.5/880/869.5/869/873.5/869 vs master867. Frame2 left boot visibly moves modestly inward and frame3 returns; no sudden final inner jump. Staff gold finial remains separate from actual boot soles. Shared root[640.5,1224]→[685.5,1269] only metadata, no source alignment/translation/fitting/scale.

## 全部发布 WARN（原样值）

```json
{
  "id": "whole_action_user_review_pending",
  "severity": "review_required",
  "value": "Actual native light/dark contact and1:1 boot grid viewed. Original-speed560ms exit/custom:leave400ms remains pending; no GUI playback claimed."
}
```

```json
{
  "id": "exit_staff_collect_head_and_palm_continuity_review",
  "severity": "review_required",
  "frames": [
    2,
    3,
    4
  ],
  "value": "Frames2/4 draw full staff inward; frames1/3/5/6 hold farther left. Nod/palm opening/collect and head-shoulder volume/ring motion require original-speed review."
}
```

```json
{
  "id": "exit_prepare_boot_contour_variation",
  "severity": "review_required",
  "frame": 2,
  "value": "Actual boot crop shows modest inward left boot shift then frame3 return; lower7px proxy440 vs master414, right880 vs867. Soles1223/1223. Metadata stays frozen; no snapping or corrective transform applied."
}
```

```json
{
  "id": "unity_atlas_runtime_unverified",
  "severity": "review_required",
  "value": "Fixed3x2 atlas4080x2720,8px outer padding/16px gaps,no extrusion. Unity import/filter/compression/custom:leave400ms not_started."
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 1,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/classic-shuihu-luzhishen/front3q/exit/source/frame-01-v1.png"
  ]
}
```

```json
{
  "id": "native_visible_margin_below_requested24",
  "frame": 2,
  "severity": "review_required",
  "value": [
    198,
    15,
    182,
    31
  ],
  "files": [
    "animations/classic-shuihu-luzhishen/front3q/exit/source/frame-02-v1.png"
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
    "animations/classic-shuihu-luzhishen/front3q/exit/source/frame-02-v1.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 3,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/classic-shuihu-luzhishen/front3q/exit/source/frame-03-v1.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 4,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/classic-shuihu-luzhishen/front3q/exit/source/frame-04-v1.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 5,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/classic-shuihu-luzhishen/front3q/exit/source/frame-05-v1.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 6,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/classic-shuihu-luzhishen/front3q/exit/source/frame-06-v1.png"
  ]
}
```

