# 松纹剑侍 · attack 六帧候选交接

项目：`E:/work/lingfu-duiyi-art`。本组独占文件已落盘，未执行任何 Git/index/stage/commit/push 操作；由项目主写入者按原分工备份。全游戏完成状态未因此改变。

- 6 张真实独立内置 AI 绘制原生1254×1254 RGBA；每帧1次成功，无再生成、无未确认成功。
- 已验收 native 母图逐帧实际 view_image 打开并以绝对 referenced_image_paths 输入。原生来源逐字节复制、receipt、generation sidecar 与工具成功处于同一 functions.exec，先保存再 generatedImage。
- 时序100/140/70/90/100/140ms，总640ms，one-shot，hit@240ms=第3帧起点。
- delivery1344×1344，固定root[665,1261]；仅alpha<=8清零且RGB保持，统一45px padding，无逐帧fit/平移/缩放/脚吸附/旋转/镜像/变形/复制/倒播。
- 4096×2736图集+slice map+animation.json，四份512/128明暗GIF，512/128明暗联系表，原生联系表与1:1脚点网格，单轮HTML已齐。
- 已实际打开native母图与卡图、原生明暗联系表/脚网格及512/128明暗交付联系表。GUI/浏览器/Unity运行时未操作，未获得主观原速人审。
- status=`candidate_pending_user_review`，`userReviewConfirmed=false`，Unity=`not_started`，model=null，quality=null。本组未新增accepted动作。

## 入口

- 动画：`delivery/animations/collectible-f01-minion-03/front3q/attack/animation.json`
- 审阅：`delivery/animations/collectible-f01-minion-03/front3q/attack/previews/index.html`
- 待审索引：`records/continuation-20261127/review-minion03-attack-items.json`
- 逐图参考：`records/continuation-20261127/minion03-attack-reference-list.md` / `.json`
- 完整QA：`qa/continuation-20261127/minion03-attack-candidate.json`
- 最终技术审计：`records/continuation-20261127/minion03-attack-final-audit.json`
- 精确归属：`records/continuation-20261127/minion03-attack-owned-files.json`（manifest自身不纳入其SHA列表）

## 参考图

6张成图每张实际输入均为 `E:/work/lingfu-duiyi-art/art/characters/collectible-f01-minion-03-master-v1.png`，native SHA `0e065e7bb4c0ab46db07f181fee3bcfd28c8afb5cd13141a18239c2c6aac59f1`。用途：同角色已验收道家Q身份、宽厚中年短须体型、发髻/金带、松纹玉绿金袍、胸前玉璧、单把完整棕金带鞘剑、屏右解剖左手持械、光线和front3q镜头体量。未使用拼图、未验收动作辅参或其他角色。

仅策划前身份交叉核对、没有作为生成输入：`E:/work/lingfu-duiyi-art/art/cards/collectible-f01-minion-03-v1.png`。正式已验收母图：`E:/work/lingfu-duiyi-art/delivery/characters/collectible-f01-minion-03/master.png`，SHA `d9a46566ac1cd6ce8f0b69cecede87fcf40533feeea49aa7b10b1cef3ab04331`。逐张成图绝对路径与对应实传用途见参考清单。

## 待审项

左脚底7px支持代理x208.5..388（span179.5px），sole y1219..1232（span13px）；右脚局部脚趾代理x855.5..991（span135.5px），sole y1204..1223（span19px）。右侧代理非整脚中心，逐图观测框为排除剑鞘而变化，不做任何像素移动。画面可见站姿展开及第3→4帧恢复变化，不能宣称脚点稳定。

第3帧伸臂斜鞘、第4帧已近直立收式，70ms触点后恢复幅度较大；头身、袖裤和剑鞘体积、手指握柄、表情与follow/retract分离度须整段原速人审。六帧无ICC/sRGB标签；1..5原生极低alpha触边，只统一清理alpha<=8且原图保留；Unity过滤/压缩/运行时未验证。

以下17条为已发布QA警告的完整原文（id/value/threshold/files），不得概括为全部通过。

```json
[
  {
    "id": "viewer_left_boot_support_variation",
    "value": {
      "bottom7pxSupportXProxyRangeNativePx": [
        208.5,
        388.0
      ],
      "xSpanNativePx": 179.5,
      "soleBottomYExclusiveRangeNativePx": [
        1219,
        1232
      ],
      "ySpanNativePx": 13,
      "soleOffsetFromAcceptedNativeMasterPx": [
        3,
        16
      ]
    },
    "threshold": "Grounded practice feet should look stable. Visible stance changes exist, especially contact frame3 and frame3-to4 recovery. Observation boxes vary to exclude the scabbard; right toe proxy is partial and not a whole-foot centre. No foot stability approval. User original-speed whole-action review required.",
    "files": [
      "animations/collectible-f01-minion-03/front3q/attack/source/frame-01-v1.png",
      "animations/collectible-f01-minion-03/front3q/attack/source/frame-02-v1.png",
      "animations/collectible-f01-minion-03/front3q/attack/source/frame-03-v1.png",
      "animations/collectible-f01-minion-03/front3q/attack/source/frame-04-v1.png",
      "animations/collectible-f01-minion-03/front3q/attack/source/frame-05-v1.png",
      "animations/collectible-f01-minion-03/front3q/attack/source/frame-06-v1.png"
    ]
  },
  {
    "id": "viewer_right_toe_boot_support_variation",
    "value": {
      "bottom7pxSupportXProxyRangeNativePx": [
        855.5,
        991.0
      ],
      "xSpanNativePx": 135.5,
      "soleBottomYExclusiveRangeNativePx": [
        1204,
        1223
      ],
      "ySpanNativePx": 19,
      "soleOffsetFromAcceptedNativeMasterPx": [
        -1,
        18
      ]
    },
    "threshold": "Grounded practice feet should look stable. Visible stance changes exist, especially contact frame3 and frame3-to4 recovery. Observation boxes vary to exclude the scabbard; right toe proxy is partial and not a whole-foot centre. No foot stability approval. User original-speed whole-action review required.",
    "files": [
      "animations/collectible-f01-minion-03/front3q/attack/source/frame-01-v1.png",
      "animations/collectible-f01-minion-03/front3q/attack/source/frame-02-v1.png",
      "animations/collectible-f01-minion-03/front3q/attack/source/frame-03-v1.png",
      "animations/collectible-f01-minion-03/front3q/attack/source/frame-04-v1.png",
      "animations/collectible-f01-minion-03/front3q/attack/source/frame-05-v1.png",
      "animations/collectible-f01-minion-03/front3q/attack/source/frame-06-v1.png"
    ]
  },
  {
    "id": "head_body_volume_and_front3q_continuity_pending",
    "value": "Same bearded stocky Daoist identity remains. Frames1..3 have wider planted stances, frame3 torso/head turn and forearm extension, frame5 reads narrower than frames1..4; head, beard, robe/sleeve and trouser volumes vary across direct drawings.",
    "threshold": "User complete640ms action review must assess camera, apparent volume and cloth continuity. No automatic visual PASS.",
    "files": [
      "animations/collectible-f01-minion-03/front3q/attack/source/frame-01-v1.png",
      "animations/collectible-f01-minion-03/front3q/attack/source/frame-02-v1.png",
      "animations/collectible-f01-minion-03/front3q/attack/source/frame-03-v1.png",
      "animations/collectible-f01-minion-03/front3q/attack/source/frame-04-v1.png",
      "animations/collectible-f01-minion-03/front3q/attack/source/frame-05-v1.png",
      "animations/collectible-f01-minion-03/front3q/attack/source/frame-06-v1.png"
    ]
  },
  {
    "id": "single_sheathed_sword_and_grip_continuity_pending",
    "value": "Exactly one fully sheathed brown/gold sword remains on viewer-right in all six; anatomical left hand holds its handle, right fist is free. Sheath angle, apparent thickness/length, guard ornament and grip/finger spacing vary. No drawn blade or second weapon observed.",
    "threshold": "User must judge fingers, grip ownership and sheath volume at original speed. No prop/anatomy approval claimed.",
    "files": [
      "animations/collectible-f01-minion-03/front3q/attack/source/frame-01-v1.png",
      "animations/collectible-f01-minion-03/front3q/attack/source/frame-02-v1.png",
      "animations/collectible-f01-minion-03/front3q/attack/source/frame-03-v1.png",
      "animations/collectible-f01-minion-03/front3q/attack/source/frame-04-v1.png",
      "animations/collectible-f01-minion-03/front3q/attack/source/frame-05-v1.png",
      "animations/collectible-f01-minion-03/front3q/attack/source/frame-06-v1.png"
    ]
  },
  {
    "id": "contact_to_follow_recovery_and_pacing_pending",
    "value": "Frame2 gathers both elbows; frame3 extends its left hand with diagonal down-right sheathed sword and exhale. Frame4 has already brought sheath near upright and free fist near waist, with a friendly smile. This is a substantial recovery over the70ms frame3 before90ms frame4. Frame5/6 further settle; follow/retract pose separation is comparatively small.",
    "threshold": "Exact contract timing100/140/70/90/100/140ms and hit@240ms is met, but subjective attack weight, expression switch, phase separation and recovery remain pending human original-speed review.",
    "files": [
      "animations/collectible-f01-minion-03/front3q/attack/source/frame-01-v1.png",
      "animations/collectible-f01-minion-03/front3q/attack/source/frame-02-v1.png",
      "animations/collectible-f01-minion-03/front3q/attack/source/frame-03-v1.png",
      "animations/collectible-f01-minion-03/front3q/attack/source/frame-04-v1.png",
      "animations/collectible-f01-minion-03/front3q/attack/source/frame-05-v1.png",
      "animations/collectible-f01-minion-03/front3q/attack/source/frame-06-v1.png"
    ]
  },
  {
    "id": "source_color_encoding_unverified",
    "frame": 1,
    "value": "No ICC profile or sRGB tag in native PNG.",
    "threshold": "Color encoding should be documented; no sRGB verification claimed.",
    "files": [
      "animations/collectible-f01-minion-03/front3q/attack/source/frame-01-v1.png"
    ]
  },
  {
    "id": "faint_native_alpha_edge",
    "frame": 1,
    "value": {
      "rawNonzeroAlphaBBox": [
        0,
        28,
        1208,
        1224
      ],
      "visibleMargins": [
        172,
        31,
        147,
        33
      ],
      "alpha1To8Pixels": 32950
    },
    "threshold": "Visible alpha>8 stays at least4px inside; only alpha<=8 is cleared uniformly in delivery. Raw native retained.",
    "files": [
      "animations/collectible-f01-minion-03/front3q/attack/source/frame-01-v1.png"
    ]
  },
  {
    "id": "source_color_encoding_unverified",
    "frame": 2,
    "value": "No ICC profile or sRGB tag in native PNG.",
    "threshold": "Color encoding should be documented; no sRGB verification claimed.",
    "files": [
      "animations/collectible-f01-minion-03/front3q/attack/source/frame-02-v1.png"
    ]
  },
  {
    "id": "faint_native_alpha_edge",
    "frame": 2,
    "value": {
      "rawNonzeroAlphaBBox": [
        0,
        16,
        1240,
        1238
      ],
      "visibleMargins": [
        154,
        20,
        175,
        22
      ],
      "alpha1To8Pixels": 22699
    },
    "threshold": "Visible alpha>8 stays at least4px inside; only alpha<=8 is cleared uniformly in delivery. Raw native retained.",
    "files": [
      "animations/collectible-f01-minion-03/front3q/attack/source/frame-02-v1.png"
    ]
  },
  {
    "id": "source_color_encoding_unverified",
    "frame": 3,
    "value": "No ICC profile or sRGB tag in native PNG.",
    "threshold": "Color encoding should be documented; no sRGB verification claimed.",
    "files": [
      "animations/collectible-f01-minion-03/front3q/attack/source/frame-03-v1.png"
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
        81,
        26,
        44,
        23
      ],
      "alpha1To8Pixels": 40450
    },
    "threshold": "Visible alpha>8 stays at least4px inside; only alpha<=8 is cleared uniformly in delivery. Raw native retained.",
    "files": [
      "animations/collectible-f01-minion-03/front3q/attack/source/frame-03-v1.png"
    ]
  },
  {
    "id": "source_color_encoding_unverified",
    "frame": 4,
    "value": "No ICC profile or sRGB tag in native PNG.",
    "threshold": "Color encoding should be documented; no sRGB verification claimed.",
    "files": [
      "animations/collectible-f01-minion-03/front3q/attack/source/frame-04-v1.png"
    ]
  },
  {
    "id": "faint_native_alpha_edge",
    "frame": 4,
    "value": {
      "rawNonzeroAlphaBBox": [
        0,
        18,
        1222,
        1232
      ],
      "visibleMargins": [
        163,
        20,
        94,
        33
      ],
      "alpha1To8Pixels": 37506
    },
    "threshold": "Visible alpha>8 stays at least4px inside; only alpha<=8 is cleared uniformly in delivery. Raw native retained.",
    "files": [
      "animations/collectible-f01-minion-03/front3q/attack/source/frame-04-v1.png"
    ]
  },
  {
    "id": "source_color_encoding_unverified",
    "frame": 5,
    "value": "No ICC profile or sRGB tag in native PNG.",
    "threshold": "Color encoding should be documented; no sRGB verification claimed.",
    "files": [
      "animations/collectible-f01-minion-03/front3q/attack/source/frame-05-v1.png"
    ]
  },
  {
    "id": "faint_native_alpha_edge",
    "frame": 5,
    "value": {
      "rawNonzeroAlphaBBox": [
        0,
        20,
        1232,
        1224
      ],
      "visibleMargins": [
        228,
        26,
        231,
        35
      ],
      "alpha1To8Pixels": 24796
    },
    "threshold": "Visible alpha>8 stays at least4px inside; only alpha<=8 is cleared uniformly in delivery. Raw native retained.",
    "files": [
      "animations/collectible-f01-minion-03/front3q/attack/source/frame-05-v1.png"
    ]
  },
  {
    "id": "source_color_encoding_unverified",
    "frame": 6,
    "value": "No ICC profile or sRGB tag in native PNG.",
    "threshold": "Color encoding should be documented; no sRGB verification claimed.",
    "files": [
      "animations/collectible-f01-minion-03/front3q/attack/source/frame-06-v1.png"
    ]
  },
  {
    "id": "atlas_filtering_unverified",
    "value": "4096x2736 untrimmed3x2 atlas,8px outer padding,16px gaps,no extrusion.",
    "threshold": "Unity filtering/compression and runtime import remain not_started.",
    "files": [
      "delivery/animations/collectible-f01-minion-03/front3q/attack/atlas.png"
    ]
  }
]
```
