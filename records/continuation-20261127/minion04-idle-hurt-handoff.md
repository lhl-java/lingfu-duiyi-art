# 踏云女侠 idle / hurt 完整候选交接

本组8张原生帧均通过宿主builtin imagegen真实生成，一次各成功；已逐张保存source/generation/receipt/refinput及begin/finish日志。没有API/CLI付费路径，没有Git操作。全部为待用户整段原速审核候选，不能称作整款终版。

|动作|帧数|时序|循环|事件|
|---|---:|---|---|---|
|idle|4|500/420/180/500ms =1600ms|true|无|
|hurt|4|70/90/100/140ms =400ms|false|custom:recoil @160ms|

已齐：1344RGBA frames、2720atlas/map、animation时序/事件、512/128明暗原速GIF、单轮HTML、512/128联系表、原生母图对照联系表和1:1脚网格、逐帧绝对路径参考清单、QA/review/owned。GIF按原速重复展示；hurt manifest仍是非循环，HTML只播一轮。

原生全部1254RGBA；仅alpha≤8置0、RGB保留，再统一45px透明加边。该角色实际独立根点原生[797,1202]→交付[842,1247]，来自自己的两靴支撑中点与较低靴底；从未沿用松纹剑侍根点。无逐帧fit、平移、缩放、旋转、镜像、变形、复制倒播。

Unity限制：2720atlas需maxTextureSize≥4096以避免默认缩小，未挤边；过滤、压缩、色彩空间、事件和运行时未验证。原PNG无ICC/sRGB标签，不冒称色彩编码已核实。

## idle

- 审核预览：`E:\work\lingfu-duiyi-art\delivery\animations\collectible-f01-minion-04\front3q\idle\previews\index.html`
- 审核条目：`E:\work\lingfu-duiyi-art\records\continuation-20261127\review-minion04-idle-items.json`
- 逐图实际参考图：`E:\work\lingfu-duiyi-art\records\continuation-20261127\minion04-idle-reference-list.md`
- 精确归属清单：`E:\work\lingfu-duiyi-art\records\continuation-20261127\minion04-idle-owned-files.json`
- animation SHA-256：`e983fa102858849478cde5438bc24039c152a2436ab7d6a43a9d2eda7a5358ae`
- atlas SHA-256：`2ef9341d4ebc08c94b018069067324a167f2c3a2d7ec2b1cbd177c64cf6125a0`

全部13条警告原样保留：

```json
[
  {
    "id": "viewer_left_boot_support_variation",
    "value": {
      "xProxyRangeNativePx": [
        639.5,
        641.5
      ],
      "xSpanNativePx": 2.0,
      "soleBottomYExclusiveRangeNativePx": [
        1203,
        1206
      ],
      "ySpanNativePx": 3,
      "masterXProxy": 639.5,
      "masterSoleBottomYExclusive": 1202,
      "perFrameXProxy": [
        641.5,
        640.0,
        641.5,
        639.5
      ],
      "perFrameSoleBottomYExclusive": [
        1206,
        1204,
        1206,
        1203
      ]
    },
    "threshold": "Planted support should remain visually stable. Bottom7px proxy is a local alpha contour measurement, not a whole-foot translation verdict. No source transform or runtime alignment correction applied; whole-action user approval remains pending.",
    "files": [
      "animations/collectible-f01-minion-04/front3q/idle/source/frame-01-v1.png",
      "animations/collectible-f01-minion-04/front3q/idle/source/frame-02-v1.png",
      "animations/collectible-f01-minion-04/front3q/idle/source/frame-03-v1.png",
      "animations/collectible-f01-minion-04/front3q/idle/source/frame-04-v1.png"
    ]
  },
  {
    "id": "viewer_right_boot_support_variation",
    "value": {
      "xProxyRangeNativePx": [
        974.0,
        975.0
      ],
      "xSpanNativePx": 1.0,
      "soleBottomYExclusiveRangeNativePx": [
        1192,
        1194
      ],
      "ySpanNativePx": 2,
      "masterXProxy": 954.0,
      "masterSoleBottomYExclusive": 1190,
      "perFrameXProxy": [
        974.5,
        975.0,
        974.0,
        975.0
      ],
      "perFrameSoleBottomYExclusive": [
        1193,
        1192,
        1194,
        1192
      ]
    },
    "threshold": "Planted support should remain visually stable. Bottom7px proxy is a local alpha contour measurement, not a whole-foot translation verdict. No source transform or runtime alignment correction applied; whole-action user approval remains pending.",
    "files": [
      "animations/collectible-f01-minion-04/front3q/idle/source/frame-01-v1.png",
      "animations/collectible-f01-minion-04/front3q/idle/source/frame-02-v1.png",
      "animations/collectible-f01-minion-04/front3q/idle/source/frame-03-v1.png",
      "animations/collectible-f01-minion-04/front3q/idle/source/frame-04-v1.png"
    ]
  },
  {
    "id": "idle_identity_volume_hair_sword_paint_continuity_pending",
    "value": "Loose-hair silhouette top65/62/53/68 vs master68; slight head/body, long ponytail/ribbon, white flowers, sword guard/blade shading, cuff and gold-cloud motif variations between independently drawn poses.",
    "threshold": "User whole-action review must judge identity, body volume, rigid silver sword and painted-detail stability. Silhouette extrema are not anatomy measurements.",
    "files": [
      "animations/collectible-f01-minion-04/front3q/idle/source/frame-01-v1.png",
      "animations/collectible-f01-minion-04/front3q/idle/source/frame-02-v1.png",
      "animations/collectible-f01-minion-04/front3q/idle/source/frame-03-v1.png",
      "animations/collectible-f01-minion-04/front3q/idle/source/frame-04-v1.png"
    ]
  },
  {
    "id": "idle_blink_forward_loop_pending",
    "value": "Frame3 closes both eyes and frame4 reopens; forward4->1 seam and500/420/180/500ms breathing rhythm have not been user-approved.",
    "threshold": "Original-speed whole-action approval required; static contact does not grant motion/anatomy acceptance.",
    "files": [
      "animations/collectible-f01-minion-04/front3q/idle/source/frame-01-v1.png",
      "animations/collectible-f01-minion-04/front3q/idle/source/frame-02-v1.png",
      "animations/collectible-f01-minion-04/front3q/idle/source/frame-03-v1.png",
      "animations/collectible-f01-minion-04/front3q/idle/source/frame-04-v1.png"
    ]
  },
  {
    "id": "source_color_encoding_unverified",
    "frame": 1,
    "value": "No ICC profile or sRGB tag in native PNG.",
    "threshold": "Document encoding; no sRGB verification claimed.",
    "files": [
      "animations/collectible-f01-minion-04/front3q/idle/source/frame-01-v1.png"
    ]
  },
  {
    "id": "faint_native_alpha_edge",
    "frame": 1,
    "value": {
      "rawNonzeroAlphaBBox": [
        45,
        26,
        1234,
        1254
      ],
      "visibleMargins": [
        48,
        65,
        93,
        48
      ],
      "alpha1To8Pixels": 65023
    },
    "threshold": "Visible alpha>8 stays at least4px inside; delivery uniformly clears only alpha<=8; native retained.",
    "files": [
      "animations/collectible-f01-minion-04/front3q/idle/source/frame-01-v1.png"
    ]
  },
  {
    "id": "source_color_encoding_unverified",
    "frame": 2,
    "value": "No ICC profile or sRGB tag in native PNG.",
    "threshold": "Document encoding; no sRGB verification claimed.",
    "files": [
      "animations/collectible-f01-minion-04/front3q/idle/source/frame-02-v1.png"
    ]
  },
  {
    "id": "faint_native_alpha_edge",
    "frame": 2,
    "value": {
      "rawNonzeroAlphaBBox": [
        0,
        17,
        1246,
        1254
      ],
      "visibleMargins": [
        48,
        62,
        87,
        50
      ],
      "alpha1To8Pixels": 99555
    },
    "threshold": "Visible alpha>8 stays at least4px inside; delivery uniformly clears only alpha<=8; native retained.",
    "files": [
      "animations/collectible-f01-minion-04/front3q/idle/source/frame-02-v1.png"
    ]
  },
  {
    "id": "source_color_encoding_unverified",
    "frame": 3,
    "value": "No ICC profile or sRGB tag in native PNG.",
    "threshold": "Document encoding; no sRGB verification claimed.",
    "files": [
      "animations/collectible-f01-minion-04/front3q/idle/source/frame-03-v1.png"
    ]
  },
  {
    "id": "faint_native_alpha_edge",
    "frame": 3,
    "value": {
      "rawNonzeroAlphaBBox": [
        0,
        0,
        1254,
        1254
      ],
      "visibleMargins": [
        41,
        53,
        96,
        48
      ],
      "alpha1To8Pixels": 518127
    },
    "threshold": "Visible alpha>8 stays at least4px inside; delivery uniformly clears only alpha<=8; native retained.",
    "files": [
      "animations/collectible-f01-minion-04/front3q/idle/source/frame-03-v1.png"
    ]
  },
  {
    "id": "source_color_encoding_unverified",
    "frame": 4,
    "value": "No ICC profile or sRGB tag in native PNG.",
    "threshold": "Document encoding; no sRGB verification claimed.",
    "files": [
      "animations/collectible-f01-minion-04/front3q/idle/source/frame-04-v1.png"
    ]
  },
  {
    "id": "faint_native_alpha_edge",
    "frame": 4,
    "value": {
      "rawNonzeroAlphaBBox": [
        0,
        19,
        1232,
        1254
      ],
      "visibleMargins": [
        48,
        68,
        93,
        51
      ],
      "alpha1To8Pixels": 84150
    },
    "threshold": "Visible alpha>8 stays at least4px inside; delivery uniformly clears only alpha<=8; native retained.",
    "files": [
      "animations/collectible-f01-minion-04/front3q/idle/source/frame-04-v1.png"
    ]
  },
  {
    "id": "atlas_filtering_unverified",
    "value": "2720x2720 untrimmed2x2 atlas,8px outer padding,16px gaps,no extrusion.",
    "threshold": "Unity filtering/compression and runtime import remain not_started.",
    "files": [
      "delivery/animations/collectible-f01-minion-04/front3q/idle/atlas.png"
    ]
  }
]
```

## hurt

- 审核预览：`E:\work\lingfu-duiyi-art\delivery\animations\collectible-f01-minion-04\front3q\hurt\previews\index.html`
- 审核条目：`E:\work\lingfu-duiyi-art\records\continuation-20261127\review-minion04-hurt-items.json`
- 逐图实际参考图：`E:\work\lingfu-duiyi-art\records\continuation-20261127\minion04-hurt-reference-list.md`
- 精确归属清单：`E:\work\lingfu-duiyi-art\records\continuation-20261127\minion04-hurt-owned-files.json`
- animation SHA-256：`08dd9c90be9be3755afebbc5e740d42d8f14b90bfaa6fbdfe8c7412812e6a247`
- atlas SHA-256：`83fd71e387e33220adf9da76cde5312227d9afeaa98d54f4f75c166574c3de75`

全部14条警告原样保留：

```json
[
  {
    "id": "viewer_left_boot_support_variation",
    "value": {
      "xProxyRangeNativePx": [
        615.0,
        640.5
      ],
      "xSpanNativePx": 25.5,
      "soleBottomYExclusiveRangeNativePx": [
        1205,
        1208
      ],
      "ySpanNativePx": 3,
      "masterXProxy": 639.5,
      "masterSoleBottomYExclusive": 1202,
      "perFrameXProxy": [
        639.0,
        615.0,
        640.0,
        640.5
      ],
      "perFrameSoleBottomYExclusive": [
        1205,
        1208,
        1205,
        1205
      ]
    },
    "threshold": "Planted support should remain visually stable. Bottom7px proxy is a local alpha contour measurement, not a whole-foot translation verdict. No source transform or runtime alignment correction applied; whole-action user approval remains pending.",
    "files": [
      "animations/collectible-f01-minion-04/front3q/hurt/source/frame-01-v1.png",
      "animations/collectible-f01-minion-04/front3q/hurt/source/frame-02-v1.png",
      "animations/collectible-f01-minion-04/front3q/hurt/source/frame-03-v1.png",
      "animations/collectible-f01-minion-04/front3q/hurt/source/frame-04-v1.png"
    ]
  },
  {
    "id": "viewer_right_boot_support_variation",
    "value": {
      "xProxyRangeNativePx": [
        944.5,
        978.0
      ],
      "xSpanNativePx": 33.5,
      "soleBottomYExclusiveRangeNativePx": [
        1191,
        1197
      ],
      "ySpanNativePx": 6,
      "masterXProxy": 954.0,
      "masterSoleBottomYExclusive": 1190,
      "perFrameXProxy": [
        978.0,
        944.5,
        952.0,
        974.0
      ],
      "perFrameSoleBottomYExclusive": [
        1193,
        1197,
        1191,
        1193
      ]
    },
    "threshold": "Planted support should remain visually stable. Bottom7px proxy is a local alpha contour measurement, not a whole-foot translation verdict. No source transform or runtime alignment correction applied; whole-action user approval remains pending.",
    "files": [
      "animations/collectible-f01-minion-04/front3q/hurt/source/frame-01-v1.png",
      "animations/collectible-f01-minion-04/front3q/hurt/source/frame-02-v1.png",
      "animations/collectible-f01-minion-04/front3q/hurt/source/frame-03-v1.png",
      "animations/collectible-f01-minion-04/front3q/hurt/source/frame-04-v1.png"
    ]
  },
  {
    "id": "hurt_planted_boot_shape_and_position_pending",
    "value": "Recoil frame2 boots visibly farther viewer-left: left bottom7px proxy615 vs master639.5, otherhurt639..640.5; right944.5 vs impact978/recover974. Soles1208/1197 vs master1202/1190. No corrective source shift applied.",
    "threshold": "Original-speed support/slide acceptance required. If corrected, redraw source anatomy instead of translating or fitting frames.",
    "files": [
      "animations/collectible-f01-minion-04/front3q/hurt/source/frame-01-v1.png",
      "animations/collectible-f01-minion-04/front3q/hurt/source/frame-02-v1.png",
      "animations/collectible-f01-minion-04/front3q/hurt/source/frame-03-v1.png",
      "animations/collectible-f01-minion-04/front3q/hurt/source/frame-04-v1.png"
    ]
  },
  {
    "id": "hurt_recoil_direction_and_volume_pending",
    "value": "Deepest reaction reads mainly as forward hunch/crouch; requested backward upper-torso articulation is not clearly confirmed. Head/ponytail/crown/skirt volume and motifs change between native drawings.",
    "threshold": "User complete-action pose-direction, anatomy and volume review required; fixed metadata root is not visual stability proof.",
    "files": [
      "animations/collectible-f01-minion-04/front3q/hurt/source/frame-01-v1.png",
      "animations/collectible-f01-minion-04/front3q/hurt/source/frame-02-v1.png",
      "animations/collectible-f01-minion-04/front3q/hurt/source/frame-03-v1.png",
      "animations/collectible-f01-minion-04/front3q/hurt/source/frame-04-v1.png"
    ]
  },
  {
    "id": "hurt_silver_sword_hand_and_recovery_continuity_pending",
    "value": "Same single silver sword held in right hand viewer-left and empty left hand viewer-right; angle/apparent blade length/guard detail vary. Frame1 empty fingers curl, frame2 palm reopens. Frame3 neutral mouth->frame4 cheerful smile and400ms recovery rhythm need whole-action review.",
    "threshold": "No automatic rigid-prop/finger/anatomy/rhythm acceptance. Original-speed user approval and Unity runtime event verification required.",
    "files": [
      "animations/collectible-f01-minion-04/front3q/hurt/source/frame-01-v1.png",
      "animations/collectible-f01-minion-04/front3q/hurt/source/frame-02-v1.png",
      "animations/collectible-f01-minion-04/front3q/hurt/source/frame-03-v1.png",
      "animations/collectible-f01-minion-04/front3q/hurt/source/frame-04-v1.png"
    ]
  },
  {
    "id": "source_color_encoding_unverified",
    "frame": 1,
    "value": "No ICC profile or sRGB tag in native PNG.",
    "threshold": "Document encoding; no sRGB verification claimed.",
    "files": [
      "animations/collectible-f01-minion-04/front3q/hurt/source/frame-01-v1.png"
    ]
  },
  {
    "id": "faint_native_alpha_edge",
    "frame": 1,
    "value": {
      "rawNonzeroAlphaBBox": [
        0,
        49,
        1224,
        1234
      ],
      "visibleMargins": [
        80,
        91,
        106,
        49
      ],
      "alpha1To8Pixels": 55917
    },
    "threshold": "Visible alpha>8 stays at least4px inside; delivery uniformly clears only alpha<=8; native retained.",
    "files": [
      "animations/collectible-f01-minion-04/front3q/hurt/source/frame-01-v1.png"
    ]
  },
  {
    "id": "source_color_encoding_unverified",
    "frame": 2,
    "value": "No ICC profile or sRGB tag in native PNG.",
    "threshold": "Document encoding; no sRGB verification claimed.",
    "files": [
      "animations/collectible-f01-minion-04/front3q/hurt/source/frame-02-v1.png"
    ]
  },
  {
    "id": "faint_native_alpha_edge",
    "frame": 2,
    "value": {
      "rawNonzeroAlphaBBox": [
        0,
        19,
        1238,
        1254
      ],
      "visibleMargins": [
        52,
        92,
        89,
        46
      ],
      "alpha1To8Pixels": 68616
    },
    "threshold": "Visible alpha>8 stays at least4px inside; delivery uniformly clears only alpha<=8; native retained.",
    "files": [
      "animations/collectible-f01-minion-04/front3q/hurt/source/frame-02-v1.png"
    ]
  },
  {
    "id": "source_color_encoding_unverified",
    "frame": 3,
    "value": "No ICC profile or sRGB tag in native PNG.",
    "threshold": "Document encoding; no sRGB verification claimed.",
    "files": [
      "animations/collectible-f01-minion-04/front3q/hurt/source/frame-03-v1.png"
    ]
  },
  {
    "id": "faint_native_alpha_edge",
    "frame": 3,
    "value": {
      "rawNonzeroAlphaBBox": [
        0,
        36,
        1232,
        1254
      ],
      "visibleMargins": [
        53,
        64,
        93,
        49
      ],
      "alpha1To8Pixels": 56928
    },
    "threshold": "Visible alpha>8 stays at least4px inside; delivery uniformly clears only alpha<=8; native retained.",
    "files": [
      "animations/collectible-f01-minion-04/front3q/hurt/source/frame-03-v1.png"
    ]
  },
  {
    "id": "source_color_encoding_unverified",
    "frame": 4,
    "value": "No ICC profile or sRGB tag in native PNG.",
    "threshold": "Document encoding; no sRGB verification claimed.",
    "files": [
      "animations/collectible-f01-minion-04/front3q/hurt/source/frame-04-v1.png"
    ]
  },
  {
    "id": "faint_native_alpha_edge",
    "frame": 4,
    "value": {
      "rawNonzeroAlphaBBox": [
        0,
        43,
        1254,
        1254
      ],
      "visibleMargins": [
        48,
        66,
        97,
        49
      ],
      "alpha1To8Pixels": 62578
    },
    "threshold": "Visible alpha>8 stays at least4px inside; delivery uniformly clears only alpha<=8; native retained.",
    "files": [
      "animations/collectible-f01-minion-04/front3q/hurt/source/frame-04-v1.png"
    ]
  },
  {
    "id": "atlas_filtering_unverified",
    "value": "2720x2720 untrimmed2x2 atlas,8px outer padding,16px gaps,no extrusion.",
    "threshold": "Unity filtering/compression and runtime import remain not_started.",
    "files": [
      "delivery/animations/collectible-f01-minion-04/front3q/hurt/atlas.png"
    ]
  }
]
```

## 每张成图实际参考图

每张source frame01–04（idle四张、hurt四张）生成前均实际打开并传入已验收原生母图：`E:\work\lingfu-duiyi-art\art\characters\collectible-f01-minion-04-master-v1.png`，SHA-256 `e9cfa58257bea6cf18991196de040263961176dc65331c3e432d116be4c3cd93`。用途为身份、道家Q版比例与绘画材质、深色高马尾/金玉白花冠、绿白金短袍/白靴、右手屏左单银剑及左手屏右张掌、相机/体量/光照/构图权威。各帧完整输出路径与参考用途在两份reference-list.md和JSON逐项列明；没有参考拼图。卡图实际打开仅作身份核对，没有传入生图。

保持`candidate_pending_user_review`、`userReviewConfirmed=false`、Unity=0。下一步是用户整段原速审核；若需修正脚点、后挫方向或刚性银剑，应修改真实关节原画。
