# 鲁智深 idle 完整候选接续

完整包：`delivery/animations/classic-shuihu-luzhishen/front3q/idle/animation.json`；审核：`delivery/animations/classic-shuihu-luzhishen/front3q/idle/previews/index.html`。实际新源图4张，runtime选4张，时序[500, 420, 180, 500]ms，总1600ms；loop=True，事件[]。

逐成图实际参考绝对路径及用途：`records/continuation-20261127/luzhishen-idle-reference-list.md` 与 `records/continuation-20261127/luzhishen-idle-reference-list.json`。每次生成前实际tools.view_image打开全部选定输入并真正传入referenced_image_paths；默认approved鲁智深native为唯一PRIMARY，必要一次精准edit才加本动作问题帧为SECONDARY并逐帧记实。无参考拼图、其他角色或API Key；宿主image_gen实际model/quality未披露null。

PRIMARY：`E:\work\lingfu-duiyi-art\classic-expansion-20261129\luzhishen-master-v1\source.png`；用途：已批准光头大须壮实体型和尚、青绿僧袍白牡丹/象牙裤、大木佛珠玉扣、画面左解剖右手完整直木杆月牙三组吊环禅杖、画面右空左手及道家Q版绘画材质。风格不改变和尚身份。

原生1254RGBA，统一alpha≤8清理且每边45px透明补到1344，scale1；独立boot-only根[640.5,1224]→[685.5,1269]仅元数据，杖底和衣摆不是地面。禁止逐帧平移/fit/缩放/镜像/复制。4080×2720固定3×2atlas无trim无旋转，4使用单元；四GIF为512/128明暗真时序预览。

已实际查看原生明暗contact、1:1靴底grid及交付512/128contacts：True。未GUI观看原速整段，不声称原速验收。用户尚未验收／待审核，Unitynot_started，releaseReady=false。

像素/来源/时序技术验证：`qa/continuation-20261127/luzhishen-idle-final-verification.json`，不代替视觉验收。源PNG/generation/receipt立即落盘，birth-plan不改写；必要修图另存v2和runtime选帧plan。

本工作者不操作Git/index/HEAD、总索引、README或其他角色。精确拥有文件：`records/continuation-20261127/luzhishen-idle-owned-files.json`，交主窗口统一保存和push。

## 实际观察

Rest with open eyes and relaxed empty left palm -> real inhale with small chest/chin rise and more open fingers -> both eyes visibly closed in happy blink and empty hand softly curled -> reopened eyes/exhale with relaxed empty left fingers. Bald scalp, dense full beard, broad round monk torso, green peony robe/ivory trousers, diagonal brown wood prayer beads and jade belt retained. Right hand viewer-left holds one full straight dark wooden crescent staff with three attached ring groups throughout; left hand viewer-right stays empty. Small surface/finger/robe/breath differences are genuinely drawn, not static-image transforms.

Own frozen LuZhiShen boot-only root[640.5,1224] retained. Staff gold finial and robe hem never ground; actually viewed native1:1 grid shows both full boots stable. Four left soles1225, right soles1225/1225/1225/1224 vs master1224/1223; bottom7px contour proxies remain near414/867. These proxies are observations, not whole-body translations; no fit/snap/move.

## 全部发布 WARN（原样值）

```json
{
  "id": "whole_action_user_review_pending",
  "severity": "review_required",
  "value": "Native master, four-frame cleaned light/dark contact and native1:1 boot grid actually viewed with tools.view_image. Original-speed1600ms whole loop still awaits user visual review; no GUI used."
}
```

```json
{
  "id": "idle_breath_beard_beads_and_loop_continuity_review",
  "severity": "review_required",
  "value": "Head/chest, moustache and beard surface, prayer-bead spacing, open smile and empty-hand fingers vary gently across rest/inhale/blink/exhale. Closed-eye blink is visible. Native boot contacts stable; original-speed head/body volume and exhale-to-rest seam require user review."
}
```

```json
{
  "id": "unity_sparse_atlas_runtime_unverified",
  "severity": "review_required",
  "value": "Fixed3x2 4080x2720 atlas has four used1344 cells and two unused transparent slots,8px outer padding/16px gaps,no extrusion. Unity import/filter/compression and1600ms cycle not_started."
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 1,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/classic-shuihu-luzhishen/front3q/idle/source/frame-01-v1.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 2,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/classic-shuihu-luzhishen/front3q/idle/source/frame-02-v1.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 3,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/classic-shuihu-luzhishen/front3q/idle/source/frame-03-v1.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 4,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/classic-shuihu-luzhishen/front3q/idle/source/frame-04-v1.png"
  ]
}
```

