# 唐三藏 hurt 完整候选接续

完整包：`delivery/animations/classic-xiyou-tangsanzang/front3q/hurt/animation.json`；审核：`delivery/animations/classic-xiyou-tangsanzang/front3q/hurt/previews/index.html`。实际新源图4张，runtime选4张，时序[70, 90, 100, 140]ms，总400ms；loop=False，事件[{"name": "custom:recoil", "atMs": 160}]。

逐成图实际参考绝对路径及用途：`records/continuation-20261127/tangsanzang-hurt-reference-list.md` 与 `records/continuation-20261127/tangsanzang-hurt-reference-list.json`。每次生成前实际tools.view_image打开全部选定输入并真正传入referenced_image_paths；默认approved唐三藏native为唯一PRIMARY，必要一次精准edit才加本动作问题帧为SECONDARY并逐帧记实。无参考拼图、其他角色或API Key；宿主image_gen实际model/quality未披露null。

PRIMARY：`E:\work\lingfu-duiyi-art\classic-expansion-20261129\tangsanzang-master-v1\source.png`；用途：已批准清秀温和青年无须和尚、红金莲冠玉饰/象牙头巾飘带、红金格袈裟象牙袍金鞋、画面左解剖右手完整直木杆金莲圆环挂环佛杖、画面右左手单手祝福与木念珠及道家Q版绘画材质。风格不改变和尚身份。

原生1254RGBA，统一alpha≤8清理且每边45px透明补到1344，scale1；独立boot-only根[639.75,1206]→[684.75,1251]仅元数据，佛杖底和衣摆不是地面。禁止逐帧平移/fit/缩放/镜像/复制。2720×2720固定2×2atlas无trim无旋转，4使用单元；四GIF为512/128明暗真时序预览。

已实际查看原生明暗contact、1:1靴底grid及交付512/128contacts：True。未GUI观看原速整段，不声称原速验收。用户尚未验收／待审核，Unitynot_started，releaseReady=false。

像素/来源/时序技术验证：`qa/continuation-20261127/tangsanzang-hurt-final-verification.json`，不代替视觉验收。源PNG/generation/receipt立即落盘，birth-plan不改写；必要修图另存v2和runtime选帧plan。

本工作者不操作Git/index/HEAD、总索引、README或其他角色。精确拥有文件：`records/continuation-20261127/tangsanzang-hurt-owned-files.json`，交主窗口统一保存和push。

## 实际观察

Four fresh drawings: sudden impact with tilted crown/head,one eye shut/open mouth and small painted cheek sweat -> shoulder/joint recoil with stronger tilted complete staff -> ease with smaller mouth/less lean -> open-eyed calm recovery. Clean-shaven youthful monk identity,red-gold lotus crown/jade,ivory streamers,grid kasaya/ivory cloud robe/shoes and proper staff/rosary hands persist. First two frames shut viewer-left eye; ease3 shuts viewer-right instead,visible facial continuity issue. Staff remains one complete rigid dark wood pole with gold lotus/round ring head,hanging rings,jade collar/full ferrule. Recoil ferrule passes in front of left shoe; no new external FX or missing prop. Original400ms rhythm/cloth volume/foot lift needs user playback review.

Actually inspected native1:1 boot grid. Master left/right soles1206/1204,proxies496.5/784; selected left soles1206/1198/1205/1206 and right1204/1198/1204/1204,proxies left508.5/467/488.5/496.5,right850/814/781.5/784.5. Impact1 rotates/right-shifts right shoe, recoil2 left shoe moves viewer-left and both contour soles lift6-8px, ease3 and recover4 return near master. Recoil staff gold finial overlaps front of left shoe within ROI but ends above its lower sole,so lower7 proxy is not forced by ferrule; separate shoe/finial actually viewed. Frozen root639.75/1206→684.75/1251 only metadata,no source fitting/snapping/scale/translation.

## 全部发布 WARN（原样值）

```json
{
  "id": "whole_action_user_review_pending",
  "severity": "review_required",
  "value": "Native light/dark contact and1:1 boot grid actually viewed. Original400ms hurt/custom:recoil160ms visual review remains pending,no GUI playback claim."
}
```

```json
{
  "id": "hurt_expression_eye_side_and_cloth_continuity",
  "severity": "review_required",
  "frames": [
    1,
    2,
    3
  ],
  "value": "Viewer-left eye shuts1/2 while viewer-right shuts3;small mouth/crown angle/streamer and robe folds change before calm4. Check expression continuity and400ms rhythm."
}
```

```json
{
  "id": "hurt_recoil_boot_and_staff_overlap_review",
  "severity": "review_required",
  "frames": [
    1,
    2
  ],
  "value": "Impact1 right boot rotates outward/right with lower7proxy850vs784;recoil2 boot soles1198/1198 lift6-8px,leftproxy467vs496.5. Gold ferrule overlaps left shoe but remains above its sole. No ground snapping or full-image transform."
}
```

```json
{
  "id": "unity_atlas_runtime_unverified",
  "severity": "review_required",
  "value": "2x2 atlas2720x2720,8px outerpadding/16px gaps,noextrusion;Unity import/filter/compression andcustom:recoil160ms not_started."
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 1,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/classic-xiyou-tangsanzang/front3q/hurt/source/frame-01-v1.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 2,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/classic-xiyou-tangsanzang/front3q/hurt/source/frame-02-v1.png"
  ]
}
```

```json
{
  "id": "native_visible_margin_below_requested24",
  "frame": 3,
  "severity": "review_required",
  "value": [
    208,
    23,
    181,
    49
  ],
  "files": [
    "animations/classic-xiyou-tangsanzang/front3q/hurt/source/frame-03-v1.png"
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
    "animations/classic-xiyou-tangsanzang/front3q/hurt/source/frame-03-v1.png"
  ]
}
```

```json
{
  "id": "native_visible_margin_below_requested24",
  "frame": 4,
  "severity": "review_required",
  "value": [
    208,
    20,
    249,
    48
  ],
  "files": [
    "animations/classic-xiyou-tangsanzang/front3q/hurt/source/frame-04-v1.png"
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
    "animations/classic-xiyou-tangsanzang/front3q/hurt/source/frame-04-v1.png"
  ]
}
```

