# 鲁智深 attack 完整候选接续

完整包：`delivery/animations/classic-shuihu-luzhishen/front3q/attack/animation.json`；审核：`delivery/animations/classic-shuihu-luzhishen/front3q/attack/previews/index.html`。实际新源图7张，runtime选6张，时序[100, 140, 70, 90, 100, 140]ms，总640ms；loop=False，事件[{"name": "hit", "atMs": 240}]。

逐成图实际参考绝对路径及用途：`records/continuation-20261127/luzhishen-attack-reference-list.md` 与 `records/continuation-20261127/luzhishen-attack-reference-list.json`。每次生成前实际tools.view_image打开全部选定输入并真正传入referenced_image_paths；默认approved鲁智深native为唯一PRIMARY，必要一次精准edit才加本动作问题帧为SECONDARY并逐帧记实。无参考拼图、其他角色或API Key；宿主image_gen实际model/quality未披露null。

PRIMARY：`E:\work\lingfu-duiyi-art\classic-expansion-20261129\luzhishen-master-v1\source.png`；用途：已批准光头大须壮实体型和尚、青绿僧袍白牡丹/象牙裤、大木佛珠玉扣、画面左解剖右手完整直木杆月牙三组吊环禅杖、画面右空左手及道家Q版绘画材质。风格不改变和尚身份。

原生1254RGBA，统一alpha≤8清理且每边45px透明补到1344，scale1；独立boot-only根[640.5,1224]→[685.5,1269]仅元数据，杖底和衣摆不是地面。禁止逐帧平移/fit/缩放/镜像/复制。4080×2720固定3×2atlas无trim无旋转，6使用单元；四GIF为512/128明暗真时序预览。

已实际查看原生明暗contact、1:1靴底grid及交付512/128contacts：True。未GUI观看原速整段，不声称原速验收。用户尚未验收／待审核，Unitynot_started，releaseReady=false。

像素/来源/时序技术验证：`qa/continuation-20261127/luzhishen-attack-final-verification.json`，不代替视觉验收。源PNG/generation/receipt立即落盘，birth-plan不改写；必要修图另存v2和runtime选帧plan。

本工作者不操作Git/index/HEAD、总索引、README或其他角色。精确拥有文件：`records/continuation-20261127/luzhishen-attack-owned-files.json`，交主窗口统一保存和push。

## 实际观察

Fresh six native drawings selected: compact ready/open left palm -> lowered broad windup with raised empty palm -> forward right-arm staff beat with wider empty left palm -> earlier upright followthrough -> collected upright staff -> warm guard. Identity, bald head/dense full beard, stocky round torso, green-gold peony robe, ivory trousers/boots, diagonal wood beads and jade trim persist. One full straight wooden upward-crescent staff with three hanging ring groups remains in anatomical right viewer-left hand. Frames2/3 stance widening and frame3→4 fast rise/left-palm withdrawal are visible continuity issues for original-speed review. Single frame03-v2 true redraw restored boot width but visibly bent/kinked shaft; it is retained unselected, not a successful repair. Runtime v3 selects original straight-shaft frame03-v1 and preserves both generation plans.

Frozen boot-only native root[640.5,1224]→padded[685.5,1269] remains metadata. Actual native1:1 grid shows frame1 left boot modestly outward and right widened; frames2/3 left boot extends far viewer-left beyond ROI330, and frame2 right boot broadens right. Partial lower7px proxies must not imply full foot/root position. Frame3 gold staff finial enters left boot ROI and reaches its bottom, contaminating its recorded sole/proxy; actual left shoe visibly separate and higher than finial. Frame4 returns stance inward, frame5/6 close to master. No artwork translated, fitted, mirrored, scaled or snapped.

## 全部发布 WARN（原样值）

```json
{
  "id": "whole_action_user_review_pending",
  "severity": "review_required",
  "value": "Native light/dark contact and native1:1 boot grid actually viewed. Original-speed640ms attack/hit240ms remains pending; no GUI playback claimed."
}
```

```json
{
  "id": "attack_widened_stance_and_fast_followthrough_review",
  "severity": "review_required",
  "frames": [
    2,
    3,
    4
  ],
  "value": "Frames2/3 move left boot far viewer-left; frame2 widens right boot. Strike3 to followthrough4 rises and retracts empty palm quickly. Frozen-root metadata cannot remove this visible stance/volume/motion change. Review actual640ms sequence."
}
```

```json
{
  "id": "strike_staff_finial_contaminates_boot_roi",
  "severity": "review_required",
  "frame": 3,
  "value": "Selected frame03-v1 straight staff gold bottom finial enters fixed left boot ROI330..560 and determines ROI lower contour. Reported left1225/proxy412.5 is not pure shoe support; actual boot sole and finial viewed separately. No root correction inferred."
}
```

```json
{
  "id": "single_redraw_rejected_curved_staff",
  "severity": "review_required",
  "frame": 3,
  "value": "frame03-v2 is a genuinely newly drawn correction but introduces visible curved/kinked wooden pole despite restoring foot width. Preserved as unselected WIP; package-selection-v3 selects straight-staff v1. One correction used; no further call."
}
```

```json
{
  "id": "unity_atlas_runtime_unverified",
  "severity": "review_required",
  "value": "3x2 atlas4080x2720,8px outer padding/16px gaps,no extrusion; Unity import/filter/compression and hit240ms not_started."
}
```

```json
{
  "id": "native_visible_margin_below_requested24",
  "frame": 1,
  "severity": "review_required",
  "value": [
    131,
    22,
    140,
    27
  ],
  "files": [
    "animations/classic-shuihu-luzhishen/front3q/attack/source/frame-01-v1.png"
  ],
  "note": "Raw source retained. Padding does not restore any off-canvas weapon or body pixels. No art acceptance."
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 1,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/classic-shuihu-luzhishen/front3q/attack/source/frame-01-v1.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 2,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/classic-shuihu-luzhishen/front3q/attack/source/frame-02-v1.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 3,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/classic-shuihu-luzhishen/front3q/attack/source/frame-03-v1.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 4,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/classic-shuihu-luzhishen/front3q/attack/source/frame-04-v1.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 5,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/classic-shuihu-luzhishen/front3q/attack/source/frame-05-v1.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 6,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "files": [
    "animations/classic-shuihu-luzhishen/front3q/attack/source/frame-06-v1.png"
  ]
}
```


## 选帧事实

实际7张新源图（6首版＋1真实重绘）；交付仍为6帧。frame03-v2木杆弯曲，未选且不作修复成功；package-selection-v3选回直杆frame03-v1。不可变birth-plan和runtime-v2生成计划都保留。逐图参考MD/JSON追加了未选成图的两个实际输入。
