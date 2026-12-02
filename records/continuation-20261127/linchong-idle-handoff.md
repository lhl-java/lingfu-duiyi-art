# 林冲待机四帧候选接续

完整动作：`delivery/animations/classic-shuihu-linchong/front3q/idle/animation.json`；原速预览：同目录 `previews/index.html`。

四张真实独立宿主builtin原生1254×1254 RGBA，均同exec保存原图、generation和receipt后展示。前两张已入ad9c601，后两张为接续新增。主窗口完成封装，没有新图像调用，也未改源像素、提示词、birth plan或真实输入。只统一清除alpha≤8并四周各45px补边至1344，RGB保留，scale1；没有裁切、逐帧fit、移脚、缩放、镜像或反转。

时序500/420/180/500ms，总1600ms，loop=true，无事件；2×2图集2720²，8px外边/16px内间距；四份明暗512/128原速GIF、联系表和单轮HTML齐。主窗口实际tools.view_image查看原生contact、1:1靴底网格、交付512/128明暗静态contact。GIF真实帧数/时序经过技术核对，尚未声称看过整段原速，用户动作验收和Unity仍待完成。

每帧实际参考图：`E:/work/lingfu-duiyi-art/classic-expansion-20261129/linchong-master-v1/source.png`，实际调用前均查看并作为唯一图像输入，锁定英武短须面貌、青绿象牙金服饰、武士巾/披风、完整绿杆银枪、解剖右手画面左持枪和画面右空左手、Q版比例及相机。没有拼图或其他角色输入。逐成图绝对路径及用途见 `linchong-idle-reference-list.md/json`；工具未披露实际model/quality，均记null。

根点native[615.5,1195]→pad[660.5,1240]来自本角色独立靴底；枪尾和衣摆不定地，轮廓代理不能证明整体位移，更不用于对齐图。顶部余量20/21/18/13px未达请求24px，但alpha>8完整无触边；未为数字美化额外重绘。其余实际WARN逐项保留如下。

`qa/continuation-20261127/linchong-idle-final-verification.json`核对真实源/引用/receipt/提示词、统一加工像素、图集切片、GIF时序及静态链接。保持candidate_pending_user_review、releaseReady=false和Unity not_started，不由静态母图通过自动推定动作通过。

## 原始WARN逐项

```json
[
  {
    "id": "whole_action_user_review_pending",
    "severity": "review_required",
    "value": "Native light/dark contact and native1:1 boot grid actually viewed; original-speed whole-action human approval pending."
  },
  {
    "id": "native_alpha_color_unverified",
    "severity": "review_required",
    "value": "Raw faint alpha<=8 residue retained. Delivery uniformly clears only alpha<=8 with RGB unchanged; native sRGB/ICC declaration unverified."
  },
  {
    "id": "spear_cap_cape_volume_continuity_review",
    "severity": "review_required",
    "value": "Complete straight spear stays in anatomical right hand viewer-left, empty left hand viewer-right. Spear apparent length/point, headscarf/cape and boot contours require original-speed continuity review, even where static framing is complete."
  },
  {
    "id": "unity_atlas_runtime_unverified",
    "severity": "review_required",
    "value": "Untrimmed2x2 2720x2720 atlas,8px outer padding/16px gaps/no extrusion; Unity import/filtering/compression and events not_started."
  },
  {
    "id": "native_visible_margin_below_requested24",
    "frame": 1,
    "severity": "review_required",
    "value": [
      284,
      20,
      244,
      58
    ],
    "files": [
      "animations/classic-shuihu-linchong/front3q/idle/source/frame-01-v1.png"
    ],
    "note": "Raw source retained. Padding does not restore any off-canvas spear pixels. No art acceptance."
  },
  {
    "id": "source_color_encoding_unverified",
    "frame": 1,
    "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
    "files": [
      "animations/classic-shuihu-linchong/front3q/idle/source/frame-01-v1.png"
    ]
  },
  {
    "id": "native_visible_margin_below_requested24",
    "frame": 2,
    "severity": "review_required",
    "value": [
      273,
      21,
      203,
      55
    ],
    "files": [
      "animations/classic-shuihu-linchong/front3q/idle/source/frame-02-v1.png"
    ],
    "note": "Raw source retained. Padding does not restore any off-canvas spear pixels. No art acceptance."
  },
  {
    "id": "source_color_encoding_unverified",
    "frame": 2,
    "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
    "files": [
      "animations/classic-shuihu-linchong/front3q/idle/source/frame-02-v1.png"
    ]
  },
  {
    "id": "native_visible_margin_below_requested24",
    "frame": 3,
    "severity": "review_required",
    "value": [
      281,
      18,
      250,
      57
    ],
    "files": [
      "animations/classic-shuihu-linchong/front3q/idle/source/frame-03-v1.png"
    ],
    "note": "Raw source retained. Padding does not restore any off-canvas spear pixels. No art acceptance."
  },
  {
    "id": "source_color_encoding_unverified",
    "frame": 3,
    "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
    "files": [
      "animations/classic-shuihu-linchong/front3q/idle/source/frame-03-v1.png"
    ]
  },
  {
    "id": "native_visible_margin_below_requested24",
    "frame": 4,
    "severity": "review_required",
    "value": [
      287,
      13,
      242,
      57
    ],
    "files": [
      "animations/classic-shuihu-linchong/front3q/idle/source/frame-04-v1.png"
    ],
    "note": "Raw source retained. Padding does not restore any off-canvas spear pixels. No art acceptance."
  },
  {
    "id": "source_color_encoding_unverified",
    "frame": 4,
    "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
    "files": [
      "animations/classic-shuihu-linchong/front3q/idle/source/frame-04-v1.png"
    ]
  }
]
```
