# 踏云女侠 ATTACK 六帧完整候选交接

六次宿主builtin imagegen调用各一次成功。所有原生source/generation/receipt/逐图ref及begin/finish日志已落盘；未改旧idle/hurt或其他动作，未操作Git。

准备→蓄剑→斜下挥斩→随势→回收→归位；100/140/70/90/100/140ms=640ms；hit240正好第三帧起点；loop=false。GIF为原速循环预览，HTML只播一轮。

已齐frames、4080×2720三列两行atlas/map、逐帧毫秒/事件、512/128明暗GIF、单轮HTML、512/128联系表、原生母图+6帧明暗联系表、1:1脚网格、QA、逐帧绝对参考清单和owned。

每张原生1254RGBA，仅alpha≤8清0且RGB保留，加45px透明边至1344；固定同角色root8421247（native7971202）。无逐帧fit/缩放/平移/旋转/镜像/变形/复制倒播。

- 审核预览：`E:\work\lingfu-duiyi-art\delivery\animations\collectible-f01-minion-04\front3q\attack\previews\index.html`
- 审核条目：`E:\work\lingfu-duiyi-art\records\continuation-20261127\review-minion04-attack-items.json`
- 逐图实际参考：`E:\work\lingfu-duiyi-art\records\continuation-20261127\minion04-attack-reference-list.md`
- 精确归属：`E:\work\lingfu-duiyi-art\records\continuation-20261127\minion04-attack-owned-files.json`
- animation SHA-256：`dfc3bab2600b5e63484d2db92346e884875a905dc40693c0331a856f0db92307`
- atlas SHA-256：`3e165682c6aefde75cb52ad2a7b62a87db5648e0e694e398a5e1411b5598bfbd`

## 参考图

每张成图frame01–06生成前均重新实际tools.view_image打开并真实传入：`E:\work\lingfu-duiyi-art\art\characters\collectible-f01-minion-04-master-v1.png`。其SHA-256 `e9cfa58257bea6cf18991196de040263961176dc65331c3e432d116be4c3cd93`；用途为道家Q版身份/体型/花冠马尾/绿白金裙靴/双流苏、右手屏左单银剑和左手屏右空掌、front3q相机、柔日光与绘画材质权威。未用拼图，未把未验收idle/hurt候选传入。逐图成图、prompt、receipt、ref用途在reference-list.md/JSON完整列出。

独立只读复核：/root/minion03_enter_package_resume已核source/receipt/cache/prompt/ref/phases/attempts、RGBA像素/atlas/GIF/HTML，并实际打开128明暗联系表，未发现封装技术错误；同样观察到前3帧脚位、2/3体量和剑掌细节变化，现有警告说明诚实。该复核不是用户原速验收，也没有Unity验证。

## 全部警告（原样）

```json
[
  {
    "id": "viewer_left_boot_support_and_contour_variation",
    "value": {
      "perFrameBottom7pxXProxy": [
        606.0,
        605.5,
        611.0,
        640.0,
        640.0,
        640.0
      ],
      "perFrameSoleBottomYExclusive": [
        1207,
        1207,
        1210,
        1204,
        1204,
        1204
      ],
      "xRangeNativePx": [
        605.5,
        640.0
      ],
      "xSpanNativePx": 34.5,
      "yRangeNativePx": [
        1204,
        1210
      ],
      "ySpanNativePx": 6,
      "acceptedMasterXProxy": 639.5,
      "acceptedMasterSoleBottomYExclusive": 1202
    },
    "threshold": "Same fixed native ROI local alpha-contour measurement, not entire-foot tracking. Planted support and acceptable attack weight transfer require original-speed review; no per-frame alignment or transform correction applied.",
    "files": [
      "animations/collectible-f01-minion-04/front3q/attack/source/frame-01-v1.png",
      "animations/collectible-f01-minion-04/front3q/attack/source/frame-02-v1.png",
      "animations/collectible-f01-minion-04/front3q/attack/source/frame-03-v1.png",
      "animations/collectible-f01-minion-04/front3q/attack/source/frame-04-v1.png",
      "animations/collectible-f01-minion-04/front3q/attack/source/frame-05-v1.png",
      "animations/collectible-f01-minion-04/front3q/attack/source/frame-06-v1.png"
    ]
  },
  {
    "id": "viewer_right_boot_support_and_contour_variation",
    "value": {
      "perFrameBottom7pxXProxy": [
        976.5,
        920.0,
        941.0,
        975.5,
        975.0,
        962.0
      ],
      "perFrameSoleBottomYExclusive": [
        1192,
        1195,
        1192,
        1193,
        1192,
        1192
      ],
      "xRangeNativePx": [
        920.0,
        976.5
      ],
      "xSpanNativePx": 56.5,
      "yRangeNativePx": [
        1192,
        1195
      ],
      "ySpanNativePx": 3,
      "acceptedMasterXProxy": 954.0,
      "acceptedMasterSoleBottomYExclusive": 1190
    },
    "threshold": "Same fixed native ROI local alpha-contour measurement, not entire-foot tracking. Planted support and acceptable attack weight transfer require original-speed review; no per-frame alignment or transform correction applied.",
    "files": [
      "animations/collectible-f01-minion-04/front3q/attack/source/frame-01-v1.png",
      "animations/collectible-f01-minion-04/front3q/attack/source/frame-02-v1.png",
      "animations/collectible-f01-minion-04/front3q/attack/source/frame-03-v1.png",
      "animations/collectible-f01-minion-04/front3q/attack/source/frame-04-v1.png",
      "animations/collectible-f01-minion-04/front3q/attack/source/frame-05-v1.png",
      "animations/collectible-f01-minion-04/front3q/attack/source/frame-06-v1.png"
    ]
  },
  {
    "id": "attack_boot_footprint_continuity_pending",
    "value": "Ready/windup/strike left boot is visibly farther viewer-left than accepted master and follow/retract/recover; fixedROI bottom7px proxy606/605.5/611 versus master639.5 and latter640. Right proxy varies920..976.5 versus master954. No planted-foot or exact-footprint compliance claim.",
    "threshold": "User complete-action original-speed support/slide and weight-shift review required. Any correction must redraw source anatomy rather than shifting, scaling or fitting frames.",
    "files": [
      "animations/collectible-f01-minion-04/front3q/attack/source/frame-01-v1.png",
      "animations/collectible-f01-minion-04/front3q/attack/source/frame-02-v1.png",
      "animations/collectible-f01-minion-04/front3q/attack/source/frame-03-v1.png",
      "animations/collectible-f01-minion-04/front3q/attack/source/frame-04-v1.png",
      "animations/collectible-f01-minion-04/front3q/attack/source/frame-05-v1.png",
      "animations/collectible-f01-minion-04/front3q/attack/source/frame-06-v1.png"
    ]
  },
  {
    "id": "attack_identity_body_hair_costume_volume_pending",
    "value": "Head/face/high-ponytail and crown envelope, waist/skirt silhouette, white flowers/cloud motifs and fitting details vary across independently drawn poses, strongest when knees coil2 and chest leans3. Same metadata root does not prove stable anatomical or painted volume.",
    "threshold": "User whole-action identity, head/body volume, light/material and cloth/hair continuity approval required; silhouette extrema are pose-dependent and not3D volume.",
    "files": [
      "animations/collectible-f01-minion-04/front3q/attack/source/frame-01-v1.png",
      "animations/collectible-f01-minion-04/front3q/attack/source/frame-02-v1.png",
      "animations/collectible-f01-minion-04/front3q/attack/source/frame-03-v1.png",
      "animations/collectible-f01-minion-04/front3q/attack/source/frame-04-v1.png",
      "animations/collectible-f01-minion-04/front3q/attack/source/frame-05-v1.png",
      "animations/collectible-f01-minion-04/front3q/attack/source/frame-06-v1.png"
    ]
  },
  {
    "id": "attack_rigid_silver_sword_and_hand_continuity_pending",
    "value": "Six drawings keep one drawn silver sword in anatomical right hand viewer-left, empty left palm viewer-right. Blade angles clearly change from horizontal1 to upper-left2, down-left3/4, upper-left5 and horizontal6. Apparent blade length/width, gold/jade guard, grip and palm fingers change with independent drawings; rigid dimensions and hand anatomy are not approved.",
    "threshold": "Original-speed rigid-prop, grip/finger/wrist and actual joint-swing review required. No second sword, scabbard, swapped holding side, victim or external FX observed in actual contacts.",
    "files": [
      "animations/collectible-f01-minion-04/front3q/attack/source/frame-01-v1.png",
      "animations/collectible-f01-minion-04/front3q/attack/source/frame-02-v1.png",
      "animations/collectible-f01-minion-04/front3q/attack/source/frame-03-v1.png",
      "animations/collectible-f01-minion-04/front3q/attack/source/frame-04-v1.png",
      "animations/collectible-f01-minion-04/front3q/attack/source/frame-05-v1.png",
      "animations/collectible-f01-minion-04/front3q/attack/source/frame-06-v1.png"
    ]
  },
  {
    "id": "attack_phase_spacing_hit_and_recovery_pending",
    "value": "Six clear new joint poses show preparation, raised sword, downward cut, lower followthrough, retract and ready. Planned100/140/70/90/100/140ms=640ms;hit240 exactly starts frame3. Static contact cannot establish swing smoothness, hit timing perception or return-to-ready rhythm.",
    "threshold": "User original-speed whole-action approval and Unity hit-event/runtime validation remain pending.",
    "files": [
      "animations/collectible-f01-minion-04/front3q/attack/source/frame-01-v1.png",
      "animations/collectible-f01-minion-04/front3q/attack/source/frame-02-v1.png",
      "animations/collectible-f01-minion-04/front3q/attack/source/frame-03-v1.png",
      "animations/collectible-f01-minion-04/front3q/attack/source/frame-04-v1.png",
      "animations/collectible-f01-minion-04/front3q/attack/source/frame-05-v1.png",
      "animations/collectible-f01-minion-04/front3q/attack/source/frame-06-v1.png"
    ]
  },
  {
    "id": "source_color_encoding_unverified",
    "frame": 1,
    "value": "No ICC profile or sRGB tag in native PNG.",
    "threshold": "Color encoding should be documented; no sRGB verification claimed.",
    "files": [
      "animations/collectible-f01-minion-04/front3q/attack/source/frame-01-v1.png"
    ]
  },
  {
    "id": "faint_native_alpha_edge",
    "frame": 1,
    "value": {
      "rawNonzeroAlphaBBox": [
        0,
        6,
        1234,
        1234
      ],
      "visibleMargins": [
        42,
        65,
        89,
        47
      ],
      "alpha1To8Pixels": 79824
    },
    "threshold": "Visible alpha>8 stays at least4px inside; only alpha<=8 is cleared uniformly in delivery. Raw native retained.",
    "files": [
      "animations/collectible-f01-minion-04/front3q/attack/source/frame-01-v1.png"
    ]
  },
  {
    "id": "source_color_encoding_unverified",
    "frame": 2,
    "value": "No ICC profile or sRGB tag in native PNG.",
    "threshold": "Color encoding should be documented; no sRGB verification claimed.",
    "files": [
      "animations/collectible-f01-minion-04/front3q/attack/source/frame-02-v1.png"
    ]
  },
  {
    "id": "faint_native_alpha_edge",
    "frame": 2,
    "value": {
      "rawNonzeroAlphaBBox": [
        0,
        21,
        1235,
        1254
      ],
      "visibleMargins": [
        156,
        52,
        129,
        47
      ],
      "alpha1To8Pixels": 65605
    },
    "threshold": "Visible alpha>8 stays at least4px inside; only alpha<=8 is cleared uniformly in delivery. Raw native retained.",
    "files": [
      "animations/collectible-f01-minion-04/front3q/attack/source/frame-02-v1.png"
    ]
  },
  {
    "id": "source_color_encoding_unverified",
    "frame": 3,
    "value": "No ICC profile or sRGB tag in native PNG.",
    "threshold": "Color encoding should be documented; no sRGB verification claimed.",
    "files": [
      "animations/collectible-f01-minion-04/front3q/attack/source/frame-03-v1.png"
    ]
  },
  {
    "id": "faint_native_alpha_edge",
    "frame": 3,
    "value": {
      "rawNonzeroAlphaBBox": [
        29,
        21,
        1236,
        1254
      ],
      "visibleMargins": [
        84,
        70,
        73,
        44
      ],
      "alpha1To8Pixels": 59238
    },
    "threshold": "Visible alpha>8 stays at least4px inside; only alpha<=8 is cleared uniformly in delivery. Raw native retained.",
    "files": [
      "animations/collectible-f01-minion-04/front3q/attack/source/frame-03-v1.png"
    ]
  },
  {
    "id": "source_color_encoding_unverified",
    "frame": 4,
    "value": "No ICC profile or sRGB tag in native PNG.",
    "threshold": "Color encoding should be documented; no sRGB verification claimed.",
    "files": [
      "animations/collectible-f01-minion-04/front3q/attack/source/frame-04-v1.png"
    ]
  },
  {
    "id": "source_color_encoding_unverified",
    "frame": 5,
    "value": "No ICC profile or sRGB tag in native PNG.",
    "threshold": "Color encoding should be documented; no sRGB verification claimed.",
    "files": [
      "animations/collectible-f01-minion-04/front3q/attack/source/frame-05-v1.png"
    ]
  },
  {
    "id": "faint_native_alpha_edge",
    "frame": 5,
    "value": {
      "rawNonzeroAlphaBBox": [
        0,
        15,
        1224,
        1218
      ],
      "visibleMargins": [
        225,
        68,
        97,
        50
      ],
      "alpha1To8Pixels": 54342
    },
    "threshold": "Visible alpha>8 stays at least4px inside; only alpha<=8 is cleared uniformly in delivery. Raw native retained.",
    "files": [
      "animations/collectible-f01-minion-04/front3q/attack/source/frame-05-v1.png"
    ]
  },
  {
    "id": "source_color_encoding_unverified",
    "frame": 6,
    "value": "No ICC profile or sRGB tag in native PNG.",
    "threshold": "Color encoding should be documented; no sRGB verification claimed.",
    "files": [
      "animations/collectible-f01-minion-04/front3q/attack/source/frame-06-v1.png"
    ]
  },
  {
    "id": "faint_native_alpha_edge",
    "frame": 6,
    "value": {
      "rawNonzeroAlphaBBox": [
        0,
        23,
        1248,
        1254
      ],
      "visibleMargins": [
        48,
        62,
        95,
        50
      ],
      "alpha1To8Pixels": 93229
    },
    "threshold": "Visible alpha>8 stays at least4px inside; only alpha<=8 is cleared uniformly in delivery. Raw native retained.",
    "files": [
      "animations/collectible-f01-minion-04/front3q/attack/source/frame-06-v1.png"
    ]
  },
  {
    "id": "atlas_filtering_unverified",
    "value": "4080x2720 untrimmed3x2 atlas,8px outer padding,16px gaps,no extrusion.",
    "threshold": "Unity filtering/compression and runtime import remain not_started.",
    "files": [
      "delivery/animations/collectible-f01-minion-04/front3q/attack/atlas.png"
    ]
  }
]
```

4080atlas需Unity最大纹理≥4096，8px外边/16px间隔且无挤边；过滤、压缩、ICC/sRGB、hit事件和引擎运行时尚未验证。保持candidate、userReviewConfirmed=false、Unity=0；静态检查不等于用户整段原速验收。
