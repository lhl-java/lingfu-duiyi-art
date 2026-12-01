# 松纹剑侍 idle / hurt 候选交接

两套完整候选包已落盘，未操作 Git。仅通过宿主 builtin imagegen 生成；idle沿用4张成功原图，hurt新画4张，一次各成功。候选并非用户验收或Unity终版。

|动作|帧数|时序|循环|事件|
|---|---:|---|---|---|
|idle|4|500/420/180/500ms =1600ms|true|无|
|hurt|4|70/90/100/140ms =400ms|false|custom:recoil @160ms|

原生1254RGBA，仅alpha≤8置0且RGB保留、统一45px加边至1344；逻辑根[665,1261]；无逐帧fit、平移、缩放、旋转、镜像或倒播。Atlas2720×2720需Unity最大纹理尺寸至少4096才能避免默认缩小；不含挤边，过滤/压缩/颜色空间/导入及运行时均未验证。

## idle

- 审核预览：`E:\work\lingfu-duiyi-art\delivery\animations\collectible-f01-minion-03\front3q\idle\previews\index.html`
- 审核条目：`E:\work\lingfu-duiyi-art\records\continuation-20261127\review-minion03-idle-items.json`
- 逐图实际参考图清单：`E:\work\lingfu-duiyi-art\records\continuation-20261127\minion03-idle-reference-list.md`
- 归属文件清单：`E:\work\lingfu-duiyi-art\records\continuation-20261127\minion03-idle-owned-files.json`
- animation SHA-256：`f7d13935203d1f1c0142ce53e494f793157f3d8aad460cb32f381e906a21a04f`
- atlas SHA-256：`606402bad831fef1bb9b3c1bec8603bd9d66de48703a0e8944b85580c0a9d7e0`

全部13条警告（原样）：

```json
[
  {
    "id": "viewer_left_boot_support_variation",
    "value": {
      "xProxyRangeNativePx": [
        390.5,
        391.0
      ],
      "xSpanNativePx": 0.5,
      "soleBottomYExclusiveRangeNativePx": [
        1216,
        1217
      ],
      "ySpanNativePx": 1,
      "masterXProxy": 391.0,
      "masterSoleBottomYExclusive": 1216,
      "perFrameXProxy": [
        390.5,
        390.5,
        391.0,
        390.5
      ],
      "perFrameSoleBottomYExclusive": [
        1216,
        1216,
        1216,
        1217
      ]
    },
    "threshold": "Planted support should remain visually stable. Fixed-region bottom7px proxy is not a whole-foot translation verdict; no art or runtime correction applied. Whole-action user approval remains pending.",
    "files": [
      "animations/collectible-f01-minion-03/front3q/idle/source/frame-01-v1.png",
      "animations/collectible-f01-minion-03/front3q/idle/source/frame-02-v1.png",
      "animations/collectible-f01-minion-03/front3q/idle/source/frame-03-v1.png",
      "animations/collectible-f01-minion-03/front3q/idle/source/frame-04-v1.png"
    ]
  },
  {
    "id": "viewer_right_toe_edge_support_variation",
    "value": {
      "xProxyRangeNativePx": [
        943.5,
        944.0
      ],
      "xSpanNativePx": 0.5,
      "soleBottomYExclusiveRangeNativePx": [
        1202,
        1204
      ],
      "ySpanNativePx": 2,
      "masterXProxy": 943.0,
      "masterSoleBottomYExclusive": 1204,
      "perFrameXProxy": [
        943.5,
        944.0,
        944.0,
        943.5
      ],
      "perFrameSoleBottomYExclusive": [
        1204,
        1202,
        1204,
        1204
      ]
    },
    "threshold": "Planted support should remain visually stable. Fixed-region bottom7px proxy is not a whole-foot translation verdict; no art or runtime correction applied. Whole-action user approval remains pending.",
    "files": [
      "animations/collectible-f01-minion-03/front3q/idle/source/frame-01-v1.png",
      "animations/collectible-f01-minion-03/front3q/idle/source/frame-02-v1.png",
      "animations/collectible-f01-minion-03/front3q/idle/source/frame-03-v1.png",
      "animations/collectible-f01-minion-03/front3q/idle/source/frame-04-v1.png"
    ]
  },
  {
    "id": "idle_head_body_costume_paint_continuity_pending",
    "value": "Frame2 head/bun silhouette rises9nativepx relative to native master; small head/body, ribbon, tassel, pine embroidery and gold fitting differences remain across drawings.",
    "threshold": "User whole-action review must judge breathing amplitude, identity and painted-detail stability; static inspection does not grant acceptance.",
    "files": [
      "animations/collectible-f01-minion-03/front3q/idle/source/frame-01-v1.png",
      "animations/collectible-f01-minion-03/front3q/idle/source/frame-02-v1.png",
      "animations/collectible-f01-minion-03/front3q/idle/source/frame-03-v1.png",
      "animations/collectible-f01-minion-03/front3q/idle/source/frame-04-v1.png"
    ]
  },
  {
    "id": "idle_blink_forward_loop_pending",
    "value": "Frame3 has both eyelids closed; frame4 reopens. Loop seam4->1 and500/420/180/500ms actual-speed rhythm have not been user-approved.",
    "threshold": "Complete original-speed action approval required; no automatic seam/anatomy PASS.",
    "files": [
      "animations/collectible-f01-minion-03/front3q/idle/source/frame-01-v1.png",
      "animations/collectible-f01-minion-03/front3q/idle/source/frame-02-v1.png",
      "animations/collectible-f01-minion-03/front3q/idle/source/frame-03-v1.png",
      "animations/collectible-f01-minion-03/front3q/idle/source/frame-04-v1.png"
    ]
  },
  {
    "id": "source_color_encoding_unverified",
    "frame": 1,
    "value": "No ICC profile or sRGB tag in native PNG.",
    "threshold": "Document encoding; no sRGB verification claimed.",
    "files": [
      "animations/collectible-f01-minion-03/front3q/idle/source/frame-01-v1.png"
    ]
  },
  {
    "id": "faint_native_alpha_edge",
    "frame": 1,
    "value": {
      "rawNonzeroAlphaBBox": [
        0,
        32,
        1214,
        1224
      ],
      "visibleMargins": [
        219,
        34,
        165,
        38
      ],
      "alpha1To8Pixels": 23323
    },
    "threshold": "Visible alpha>8 stays at least4px inside; delivery uniformly clears only alpha<=8; native retained.",
    "files": [
      "animations/collectible-f01-minion-03/front3q/idle/source/frame-01-v1.png"
    ]
  },
  {
    "id": "source_color_encoding_unverified",
    "frame": 2,
    "value": "No ICC profile or sRGB tag in native PNG.",
    "threshold": "Document encoding; no sRGB verification claimed.",
    "files": [
      "animations/collectible-f01-minion-03/front3q/idle/source/frame-02-v1.png"
    ]
  },
  {
    "id": "faint_native_alpha_edge",
    "frame": 2,
    "value": {
      "rawNonzeroAlphaBBox": [
        0,
        15,
        1254,
        1254
      ],
      "visibleMargins": [
        200,
        25,
        119,
        38
      ],
      "alpha1To8Pixels": 46209
    },
    "threshold": "Visible alpha>8 stays at least4px inside; delivery uniformly clears only alpha<=8; native retained.",
    "files": [
      "animations/collectible-f01-minion-03/front3q/idle/source/frame-02-v1.png"
    ]
  },
  {
    "id": "source_color_encoding_unverified",
    "frame": 3,
    "value": "No ICC profile or sRGB tag in native PNG.",
    "threshold": "Document encoding; no sRGB verification claimed.",
    "files": [
      "animations/collectible-f01-minion-03/front3q/idle/source/frame-03-v1.png"
    ]
  },
  {
    "id": "faint_native_alpha_edge",
    "frame": 3,
    "value": {
      "rawNonzeroAlphaBBox": [
        0,
        21,
        1236,
        1254
      ],
      "visibleMargins": [
        208,
        29,
        161,
        38
      ],
      "alpha1To8Pixels": 31537
    },
    "threshold": "Visible alpha>8 stays at least4px inside; delivery uniformly clears only alpha<=8; native retained.",
    "files": [
      "animations/collectible-f01-minion-03/front3q/idle/source/frame-03-v1.png"
    ]
  },
  {
    "id": "source_color_encoding_unverified",
    "frame": 4,
    "value": "No ICC profile or sRGB tag in native PNG.",
    "threshold": "Document encoding; no sRGB verification claimed.",
    "files": [
      "animations/collectible-f01-minion-03/front3q/idle/source/frame-04-v1.png"
    ]
  },
  {
    "id": "faint_native_alpha_edge",
    "frame": 4,
    "value": {
      "rawNonzeroAlphaBBox": [
        0,
        22,
        1251,
        1240
      ],
      "visibleMargins": [
        213,
        35,
        180,
        37
      ],
      "alpha1To8Pixels": 31051
    },
    "threshold": "Visible alpha>8 stays at least4px inside; delivery uniformly clears only alpha<=8; native retained.",
    "files": [
      "animations/collectible-f01-minion-03/front3q/idle/source/frame-04-v1.png"
    ]
  },
  {
    "id": "atlas_filtering_unverified",
    "value": "2720x2720 untrimmed2x2 atlas,8px outer padding,16px gaps,no extrusion.",
    "threshold": "Unity filtering/compression and runtime import remain not_started.",
    "files": [
      "delivery/animations/collectible-f01-minion-03/front3q/idle/atlas.png"
    ]
  }
]
```

## hurt

- 审核预览：`E:\work\lingfu-duiyi-art\delivery\animations\collectible-f01-minion-03\front3q\hurt\previews\index.html`
- 审核条目：`E:\work\lingfu-duiyi-art\records\continuation-20261127\review-minion03-hurt-items.json`
- 逐图实际参考图清单：`E:\work\lingfu-duiyi-art\records\continuation-20261127\minion03-hurt-reference-list.md`
- 归属文件清单：`E:\work\lingfu-duiyi-art\records\continuation-20261127\minion03-hurt-owned-files.json`
- animation SHA-256：`6c2f08aecf24b85bcf0da36a0c64f7ca29004c1d1622a126864a8decfbcefd9a`
- atlas SHA-256：`f845514724085f395cd2f92453d819a68af1e8cd46dadaed675abdeeb542e0af`

全部13条警告（原样）：

```json
[
  {
    "id": "viewer_left_boot_support_variation",
    "value": {
      "xProxyRangeNativePx": [
        356.0,
        388.5
      ],
      "xSpanNativePx": 32.5,
      "soleBottomYExclusiveRangeNativePx": [
        1216,
        1220
      ],
      "ySpanNativePx": 4,
      "masterXProxy": 391.0,
      "masterSoleBottomYExclusive": 1216,
      "perFrameXProxy": [
        378.5,
        356.0,
        388.5,
        388.5
      ],
      "perFrameSoleBottomYExclusive": [
        1220,
        1219,
        1217,
        1216
      ]
    },
    "threshold": "Planted support should remain visually stable. Fixed-region bottom7px proxy is not a whole-foot translation verdict; no art or runtime correction applied. Whole-action user approval remains pending.",
    "files": [
      "animations/collectible-f01-minion-03/front3q/hurt/source/frame-01-v1.png",
      "animations/collectible-f01-minion-03/front3q/hurt/source/frame-02-v1.png",
      "animations/collectible-f01-minion-03/front3q/hurt/source/frame-03-v1.png",
      "animations/collectible-f01-minion-03/front3q/hurt/source/frame-04-v1.png"
    ]
  },
  {
    "id": "viewer_right_toe_edge_support_variation",
    "value": {
      "xProxyRangeNativePx": [
        939.0,
        944.5
      ],
      "xSpanNativePx": 5.5,
      "soleBottomYExclusiveRangeNativePx": [
        1204,
        1205
      ],
      "ySpanNativePx": 1,
      "masterXProxy": 943.0,
      "masterSoleBottomYExclusive": 1204,
      "perFrameXProxy": [
        939.0,
        943.5,
        944.0,
        944.5
      ],
      "perFrameSoleBottomYExclusive": [
        1204,
        1205,
        1205,
        1205
      ]
    },
    "threshold": "Planted support should remain visually stable. Fixed-region bottom7px proxy is not a whole-foot translation verdict; no art or runtime correction applied. Whole-action user approval remains pending.",
    "files": [
      "animations/collectible-f01-minion-03/front3q/hurt/source/frame-01-v1.png",
      "animations/collectible-f01-minion-03/front3q/hurt/source/frame-02-v1.png",
      "animations/collectible-f01-minion-03/front3q/hurt/source/frame-03-v1.png",
      "animations/collectible-f01-minion-03/front3q/hurt/source/frame-04-v1.png"
    ]
  },
  {
    "id": "hurt_grounded_left_boot_continuity_pending",
    "value": "Native recoil left boot outline is visibly farther left than master/ready poses; bottom7px proxy356vs master391 (35px difference), and sole1219vs1216. Overall hurt left proxy span32.5px. No corrective per-frame move applied.",
    "threshold": "User original-speed review must judge support/slide acceptability; if correction is required it must be a new anatomical source edit rather than image shifting.",
    "files": [
      "animations/collectible-f01-minion-03/front3q/hurt/source/frame-01-v1.png",
      "animations/collectible-f01-minion-03/front3q/hurt/source/frame-02-v1.png",
      "animations/collectible-f01-minion-03/front3q/hurt/source/frame-03-v1.png",
      "animations/collectible-f01-minion-03/front3q/hurt/source/frame-04-v1.png"
    ]
  },
  {
    "id": "hurt_head_body_equipment_paint_continuity_pending",
    "value": "Head/backward tilt, bun/ribbon envelope, shoulder volume and embroidered/gold sheath details vary across independently drawn phases; held side and sheathed ownership are preserved.",
    "threshold": "User whole-action identity/volume/prop continuity approval required.",
    "files": [
      "animations/collectible-f01-minion-03/front3q/hurt/source/frame-01-v1.png",
      "animations/collectible-f01-minion-03/front3q/hurt/source/frame-02-v1.png",
      "animations/collectible-f01-minion-03/front3q/hurt/source/frame-03-v1.png",
      "animations/collectible-f01-minion-03/front3q/hurt/source/frame-04-v1.png"
    ]
  },
  {
    "id": "hurt_recovery_transition_pending",
    "value": "Frame3 soften already wears a slight smile and is close to ready posture. Impact70ms/recoil90ms/soften100ms/recover140ms and160ms cue need original-speed approval.",
    "threshold": "No automatic recovery-rhythm/anatomy acceptance; Unity event/runtime validation remains not_started.",
    "files": [
      "animations/collectible-f01-minion-03/front3q/hurt/source/frame-01-v1.png",
      "animations/collectible-f01-minion-03/front3q/hurt/source/frame-02-v1.png",
      "animations/collectible-f01-minion-03/front3q/hurt/source/frame-03-v1.png",
      "animations/collectible-f01-minion-03/front3q/hurt/source/frame-04-v1.png"
    ]
  },
  {
    "id": "source_color_encoding_unverified",
    "frame": 1,
    "value": "No ICC profile or sRGB tag in native PNG.",
    "threshold": "Document encoding; no sRGB verification claimed.",
    "files": [
      "animations/collectible-f01-minion-03/front3q/hurt/source/frame-01-v1.png"
    ]
  },
  {
    "id": "source_color_encoding_unverified",
    "frame": 2,
    "value": "No ICC profile or sRGB tag in native PNG.",
    "threshold": "Document encoding; no sRGB verification claimed.",
    "files": [
      "animations/collectible-f01-minion-03/front3q/hurt/source/frame-02-v1.png"
    ]
  },
  {
    "id": "faint_native_alpha_edge",
    "frame": 2,
    "value": {
      "rawNonzeroAlphaBBox": [
        0,
        19,
        1236,
        1254
      ],
      "visibleMargins": [
        114,
        70,
        93,
        35
      ],
      "alpha1To8Pixels": 31278
    },
    "threshold": "Visible alpha>8 stays at least4px inside; delivery uniformly clears only alpha<=8; native retained.",
    "files": [
      "animations/collectible-f01-minion-03/front3q/hurt/source/frame-02-v1.png"
    ]
  },
  {
    "id": "source_color_encoding_unverified",
    "frame": 3,
    "value": "No ICC profile or sRGB tag in native PNG.",
    "threshold": "Document encoding; no sRGB verification claimed.",
    "files": [
      "animations/collectible-f01-minion-03/front3q/hurt/source/frame-03-v1.png"
    ]
  },
  {
    "id": "faint_native_alpha_edge",
    "frame": 3,
    "value": {
      "rawNonzeroAlphaBBox": [
        0,
        28,
        1253,
        1234
      ],
      "visibleMargins": [
        215,
        31,
        174,
        37
      ],
      "alpha1To8Pixels": 30751
    },
    "threshold": "Visible alpha>8 stays at least4px inside; delivery uniformly clears only alpha<=8; native retained.",
    "files": [
      "animations/collectible-f01-minion-03/front3q/hurt/source/frame-03-v1.png"
    ]
  },
  {
    "id": "source_color_encoding_unverified",
    "frame": 4,
    "value": "No ICC profile or sRGB tag in native PNG.",
    "threshold": "Document encoding; no sRGB verification claimed.",
    "files": [
      "animations/collectible-f01-minion-03/front3q/hurt/source/frame-04-v1.png"
    ]
  },
  {
    "id": "faint_native_alpha_edge",
    "frame": 4,
    "value": {
      "rawNonzeroAlphaBBox": [
        0,
        18,
        1232,
        1222
      ],
      "visibleMargins": [
        213,
        20,
        170,
        38
      ],
      "alpha1To8Pixels": 23579
    },
    "threshold": "Visible alpha>8 stays at least4px inside; delivery uniformly clears only alpha<=8; native retained.",
    "files": [
      "animations/collectible-f01-minion-03/front3q/hurt/source/frame-04-v1.png"
    ]
  },
  {
    "id": "atlas_filtering_unverified",
    "value": "2720x2720 untrimmed2x2 atlas,8px outer padding,16px gaps,no extrusion.",
    "threshold": "Unity filtering/compression and runtime import remain not_started.",
    "files": [
      "delivery/animations/collectible-f01-minion-03/front3q/hurt/atlas.png"
    ]
  }
]
```

## 独立只读复核

`/root/minion03_enter_package_resume`已独立核对8张source/receipt/cache/prompt/ref、RGBA像素处理、atlas切片、时序/事件/GIF/HTML，并实际打开两张128明暗联系表。未发现具体封装技术错误；同样观察到hurt后挫左靴外摆，现有警告说明诚实。该复核没有进行用户原速整段验收，也没有Unity验证。详细证据记录于`E:\work\lingfu-duiyi-art\records\continuation-20261127\minion03-idle-hurt-final-audit.json`。

## 参考图

8张成图逐张记录均真实使用同一个本角色已验收原生母图：`E:\work\lingfu-duiyi-art\art\characters\collectible-f01-minion-03-master-v1.png`。用途为身份、道家Q版材质/比例、绿白金红服饰、松纹与玉璧、左手持单把入鞘剑、相机/体量/构图权威；未使用拼图。每次生成前实际打开并通过referenced_image_paths传入绝对路径。所有source、prompt、receipt、ref清单均可复核SHA。

继续事项：用户整段原速审核；必要时做真实关节姿势修订；Unity导入/过滤/色彩/事件/运行时验证。`candidate_pending_user_review`、`userReviewConfirmed=false`、Unity=0。
