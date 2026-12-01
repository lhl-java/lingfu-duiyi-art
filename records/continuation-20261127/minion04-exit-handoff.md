# 踏云女侠 · EXIT 六帧候选交接

项目 `E:/work/lingfu-duiyi-art`。本组独占文件已完整落盘，未执行Git/index/stage/commit/push；交由项目主写入者按原分工阶段保存。原经典母图、9头像、松纹剑侍ATTACK及本角色既有其他动作包未修改。

## 入口

- `delivery/animations/collectible-f01-minion-04/front3q/exit/animation.json`
- `delivery/animations/collectible-f01-minion-04/front3q/exit/previews/index.html`（单轮播放器）
- `records/continuation-20261127/review-minion04-exit-items.json`
- `records/continuation-20261127/minion04-exit-reference-list.md` / `.json`
- `qa/continuation-20261127/minion04-exit-candidate.json`
- `qa/continuation-20261127/minion04-exit-manual-observation.json`
- `qa/continuation-20261127/minion04-exit-final-verification.json`
- `records/continuation-20261127/minion04-exit-final-audit.json`
- `records/continuation-20261127/minion04-exit-owned-files.json`（manifest自身不纳入自身SHA列表）

## 规格与保存事实

6次真实内置imagegen调用、每帧1次成功，6张1254×1254原生RGBA。所有成功均在同一个functions.exec内先native逐字节复制+generation sidecar+receipt，之后generatedImage。模型与质量未披露，记录null；无CLI/API/付费密钥/GUI/CUA/浏览器生成。

560ms，时长80/80/80/80/80/160ms，loop=false，custom:leave@400ms=第6帧开始；每帧完整可见，无淡出/云烟/FX。动作阶段为放低携剑、准备转头、自然侧步、回望空掌、收步和安静停稳。屏左解剖右手始终一把出鞘银剑，屏右解剖左手始终空掌。

交付帧1344×1344，native root[797,1202]加45px边为固定root[842,1247]。仅将alpha<=8统一清零，RGB与alpha>8保留，再统一45px透明padding；无逐帧fit/修脚/平移/缩放/旋转/镜像/变形/复制/倒播。4080×2720图集3×2、外边8px/格间16px，无trim/rotation。atlas/map/animation、4份明暗512/128原速GIF、单轮HTML、明暗512/128联系表、native联系表和1:1脚网格齐全。

已实际打开匹配native母图+卡图；每call均重新view同角色已验收native并以referenced_image_paths绝对路径真实输入。源图、cache、prompt、参考、receipt、图集切片、交付RGB/alpha规则、四GIF精确时序和HTML链接均独立核对。实看native及交付512/128明暗联系表和footgrid；未做GUI/浏览器或Unity运行时验证。

## 参考图

6张成图逐张实际输入均为 `E:/work/lingfu-duiyi-art/art/characters/collectible-f01-minion-04-master-v1.png`，SHA `e9cfa58257bea6cf18991196de040263961176dc65331c3e432d116be4c3cd93`。用途：本角色已验收道家Q女性身份、头身体积、高马尾蓝黑发、金玉白花冠、绿白金裙靴、屏左单银剑/屏右空掌持侧、暖光、front3q镜头和绘画材质。没有拼图、未验收动作辅参或其他角色输入。

正式母图 `E:/work/lingfu-duiyi-art/delivery/characters/collectible-f01-minion-04/master.png`，SHA `80300feebac6044dfe7919120a58d9eb548d49a8e0bd7ebb7601521437b021c2`。仅计划前身份交叉核对、未传给imagegen的卡图：`E:/work/lingfu-duiyi-art/art/cards/collectible-f01-minion-04-v1.png`。六张成图的绝对路径与实传参考用途逐张见reference-list.md。

## 验收边界

本组状态candidate_pending_user_review，userReviewConfirmed=false，Unity=not_started，未增加accepted动作，不表示整款游戏终版完成。源静态母图既有用户接受状态不变。

脚网格实测：左支撑底7px代理x628.5..683.5（span55px）、sole y1202..1219（span17px）；右侧步代理x889..1003（span114px）、sole y1175..1206（span31px）。第3帧右脚明确抬起，属于设计动作；左支撑变化、回望落脚、frame5收步到frame6再展开需原速人审。头身/头发/袖裙、银剑长宽/角度、握柄手指与空掌、开闭嘴衔接仍待审核。

源图均无ICC/sRGB标签，极低alpha触边原始事实保留，交付只按规则清alpha<=8。所有18条已发布QA警告完整原文如下，不得称全部验收通过。

```json
[
  {
    "id": "viewer_left_support_boot_support_variation",
    "value": {
      "bottom7pxSupportXProxyRangeNativePx": [
        628.5,
        683.5
      ],
      "xSpanNativePx": 55.0,
      "soleBottomYExclusiveRangeNativePx": [
        1202,
        1219
      ],
      "ySpanNativePx": 17,
      "soleOffsetFromAcceptedNativeMasterPx": [
        0,
        17
      ]
    },
    "threshold": "Exit intentionally steps/lifts the viewer-right foot. The viewer-left support also varies visibly. Bottom7px contour proxy is observational, not proof of whole-foot sliding or a stability PASS. Human original-speed review of footfall and collect-to-settle required.",
    "files": [
      "animations/collectible-f01-minion-04/front3q/exit/source/frame-01-v1.png",
      "animations/collectible-f01-minion-04/front3q/exit/source/frame-02-v1.png",
      "animations/collectible-f01-minion-04/front3q/exit/source/frame-03-v1.png",
      "animations/collectible-f01-minion-04/front3q/exit/source/frame-04-v1.png",
      "animations/collectible-f01-minion-04/front3q/exit/source/frame-05-v1.png",
      "animations/collectible-f01-minion-04/front3q/exit/source/frame-06-v1.png"
    ]
  },
  {
    "id": "viewer_right_step_boot_support_variation",
    "value": {
      "bottom7pxSupportXProxyRangeNativePx": [
        889.0,
        1003.0
      ],
      "xSpanNativePx": 114.0,
      "soleBottomYExclusiveRangeNativePx": [
        1175,
        1206
      ],
      "ySpanNativePx": 31,
      "soleOffsetFromAcceptedNativeMasterPx": [
        -15,
        16
      ]
    },
    "threshold": "Exit intentionally steps/lifts the viewer-right foot. The viewer-left support also varies visibly. Bottom7px contour proxy is observational, not proof of whole-foot sliding or a stability PASS. Human original-speed review of footfall and collect-to-settle required.",
    "files": [
      "animations/collectible-f01-minion-04/front3q/exit/source/frame-01-v1.png",
      "animations/collectible-f01-minion-04/front3q/exit/source/frame-02-v1.png",
      "animations/collectible-f01-minion-04/front3q/exit/source/frame-03-v1.png",
      "animations/collectible-f01-minion-04/front3q/exit/source/frame-04-v1.png",
      "animations/collectible-f01-minion-04/front3q/exit/source/frame-05-v1.png",
      "animations/collectible-f01-minion-04/front3q/exit/source/frame-06-v1.png"
    ]
  },
  {
    "id": "head_body_hair_and_costume_volume_continuity_pending",
    "value": "Same youthful Daoist swordswoman,crown/white flowers,deep blue-black ponytail,green ivory gold dress and white boots remain. Neck/face turn,head apparent shape,hair mass,sleeves,skirt hem and ribbons vary across independent drawings; frame2 slight head turn and frame4 lookback are visible.",
    "threshold": "User complete560ms action approval must judge camera/head/body volume and cloth/hair continuity; no automatic art PASS.",
    "files": [
      "animations/collectible-f01-minion-04/front3q/exit/source/frame-01-v1.png",
      "animations/collectible-f01-minion-04/front3q/exit/source/frame-02-v1.png",
      "animations/collectible-f01-minion-04/front3q/exit/source/frame-03-v1.png",
      "animations/collectible-f01-minion-04/front3q/exit/source/frame-04-v1.png",
      "animations/collectible-f01-minion-04/front3q/exit/source/frame-05-v1.png",
      "animations/collectible-f01-minion-04/front3q/exit/source/frame-06-v1.png"
    ]
  },
  {
    "id": "single_silver_sword_grip_and_empty_palm_continuity_pending",
    "value": "All six show one drawn silver sword with gold/jade guard and red tassel held by anatomical RIGHT hand at viewer-left. Anatomical LEFT hand viewer-right is empty open palm. Low diagonal blade angle,apparent blade width/length,guard detail,finger wrapping and palm shapes vary.",
    "threshold": "Human original-speed review must confirm hand anatomy,grip ownership,sword geometry and safe carry continuity; no prop approval.",
    "files": [
      "animations/collectible-f01-minion-04/front3q/exit/source/frame-01-v1.png",
      "animations/collectible-f01-minion-04/front3q/exit/source/frame-02-v1.png",
      "animations/collectible-f01-minion-04/front3q/exit/source/frame-03-v1.png",
      "animations/collectible-f01-minion-04/front3q/exit/source/frame-04-v1.png",
      "animations/collectible-f01-minion-04/front3q/exit/source/frame-05-v1.png",
      "animations/collectible-f01-minion-04/front3q/exit/source/frame-06-v1.png"
    ]
  },
  {
    "id": "exit_step_expression_and_recovery_pacing_pending",
    "value": "80/80/80/80/80/160ms=560ms;leave400ms at frame6 start. Frame3 visibly lifts/extends viewer-right boot;frame4 returns it to ground and raises empty palm;frame5 collects feet and lowers palm;frame6 reopens stance near master. Frames2/3/5 have open smiles versus closed-mouth frames1/4/6. Right boot shifts from collected frame5 back outward to frame6.",
    "threshold": "Exact contract timing is met, but one-shot weight,footfall,lookback,expression transitions and collect-to-settle need human original-speed approval. All six remain visible; runtime removal and FX separate.",
    "files": [
      "animations/collectible-f01-minion-04/front3q/exit/source/frame-01-v1.png",
      "animations/collectible-f01-minion-04/front3q/exit/source/frame-02-v1.png",
      "animations/collectible-f01-minion-04/front3q/exit/source/frame-03-v1.png",
      "animations/collectible-f01-minion-04/front3q/exit/source/frame-04-v1.png",
      "animations/collectible-f01-minion-04/front3q/exit/source/frame-05-v1.png",
      "animations/collectible-f01-minion-04/front3q/exit/source/frame-06-v1.png"
    ]
  },
  {
    "id": "source_color_encoding_unverified",
    "frame": 1,
    "value": "No ICC profile or sRGB tag in native PNG.",
    "threshold": "Color encoding should be documented; no sRGB verification claimed.",
    "files": [
      "animations/collectible-f01-minion-04/front3q/exit/source/frame-01-v1.png"
    ]
  },
  {
    "id": "faint_native_alpha_edge",
    "frame": 1,
    "value": {
      "rawNonzeroAlphaBBox": [
        0,
        39,
        1206,
        1234
      ],
      "visibleMargins": [
        146,
        62,
        114,
        52
      ],
      "alpha1To8Pixels": 60609
    },
    "threshold": "Visible alpha>8 stays at least4px inside; only alpha<=8 is cleared uniformly in delivery. Raw native retained.",
    "files": [
      "animations/collectible-f01-minion-04/front3q/exit/source/frame-01-v1.png"
    ]
  },
  {
    "id": "source_color_encoding_unverified",
    "frame": 2,
    "value": "No ICC profile or sRGB tag in native PNG.",
    "threshold": "Color encoding should be documented; no sRGB verification claimed.",
    "files": [
      "animations/collectible-f01-minion-04/front3q/exit/source/frame-02-v1.png"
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
        110,
        51,
        117,
        35
      ],
      "alpha1To8Pixels": 78111
    },
    "threshold": "Visible alpha>8 stays at least4px inside; only alpha<=8 is cleared uniformly in delivery. Raw native retained.",
    "files": [
      "animations/collectible-f01-minion-04/front3q/exit/source/frame-02-v1.png"
    ]
  },
  {
    "id": "source_color_encoding_unverified",
    "frame": 3,
    "value": "No ICC profile or sRGB tag in native PNG.",
    "threshold": "Color encoding should be documented; no sRGB verification claimed.",
    "files": [
      "animations/collectible-f01-minion-04/front3q/exit/source/frame-03-v1.png"
    ]
  },
  {
    "id": "faint_native_alpha_edge",
    "frame": 3,
    "value": {
      "rawNonzeroAlphaBBox": [
        0,
        17,
        1240,
        1254
      ],
      "visibleMargins": [
        66,
        66,
        77,
        48
      ],
      "alpha1To8Pixels": 113917
    },
    "threshold": "Visible alpha>8 stays at least4px inside; only alpha<=8 is cleared uniformly in delivery. Raw native retained.",
    "files": [
      "animations/collectible-f01-minion-04/front3q/exit/source/frame-03-v1.png"
    ]
  },
  {
    "id": "source_color_encoding_unverified",
    "frame": 4,
    "value": "No ICC profile or sRGB tag in native PNG.",
    "threshold": "Color encoding should be documented; no sRGB verification claimed.",
    "files": [
      "animations/collectible-f01-minion-04/front3q/exit/source/frame-04-v1.png"
    ]
  },
  {
    "id": "faint_native_alpha_edge",
    "frame": 4,
    "value": {
      "rawNonzeroAlphaBBox": [
        0,
        19,
        1224,
        1238
      ],
      "visibleMargins": [
        99,
        67,
        108,
        45
      ],
      "alpha1To8Pixels": 63619
    },
    "threshold": "Visible alpha>8 stays at least4px inside; only alpha<=8 is cleared uniformly in delivery. Raw native retained.",
    "files": [
      "animations/collectible-f01-minion-04/front3q/exit/source/frame-04-v1.png"
    ]
  },
  {
    "id": "source_color_encoding_unverified",
    "frame": 5,
    "value": "No ICC profile or sRGB tag in native PNG.",
    "threshold": "Color encoding should be documented; no sRGB verification claimed.",
    "files": [
      "animations/collectible-f01-minion-04/front3q/exit/source/frame-05-v1.png"
    ]
  },
  {
    "id": "faint_native_alpha_edge",
    "frame": 5,
    "value": {
      "rawNonzeroAlphaBBox": [
        0,
        19,
        1222,
        1254
      ],
      "visibleMargins": [
        108,
        62,
        124,
        44
      ],
      "alpha1To8Pixels": 85483
    },
    "threshold": "Visible alpha>8 stays at least4px inside; only alpha<=8 is cleared uniformly in delivery. Raw native retained.",
    "files": [
      "animations/collectible-f01-minion-04/front3q/exit/source/frame-05-v1.png"
    ]
  },
  {
    "id": "source_color_encoding_unverified",
    "frame": 6,
    "value": "No ICC profile or sRGB tag in native PNG.",
    "threshold": "Color encoding should be documented; no sRGB verification claimed.",
    "files": [
      "animations/collectible-f01-minion-04/front3q/exit/source/frame-06-v1.png"
    ]
  },
  {
    "id": "faint_native_alpha_edge",
    "frame": 6,
    "value": {
      "rawNonzeroAlphaBBox": [
        19,
        33,
        1244,
        1254
      ],
      "visibleMargins": [
        143,
        60,
        118,
        50
      ],
      "alpha1To8Pixels": 65381
    },
    "threshold": "Visible alpha>8 stays at least4px inside; only alpha<=8 is cleared uniformly in delivery. Raw native retained.",
    "files": [
      "animations/collectible-f01-minion-04/front3q/exit/source/frame-06-v1.png"
    ]
  },
  {
    "id": "atlas_filtering_unverified",
    "value": "4080x2720 untrimmed3x2 atlas,8px outer padding,16px gaps,no extrusion.",
    "threshold": "Unity filtering/compression and runtime import remain not_started.",
    "files": [
      "delivery/animations/collectible-f01-minion-04/front3q/exit/atlas.png"
    ]
  }
]
```
