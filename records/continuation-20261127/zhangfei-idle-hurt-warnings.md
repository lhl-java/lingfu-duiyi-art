# 张飞待机/受击候选：完整WARN记录

以下为发布QA中的原文 id、value、threshold、files。候选未获用户整段验收，Unity未开始。

## idle · 14 WARN

```json
{
  "id": "viewer_left_boot_support_variation",
  "value": {
    "xProxyRangeNativePx": [
      463.0,
      464.0
    ],
    "xSpanNativePx": 1.0,
    "soleBottomYExclusiveRangeNativePx": [
      1187,
      1189
    ],
    "ySpanNativePx": 2,
    "masterXProxy": 464.0,
    "masterSoleBottomYExclusive": 1187,
    "perFrameXProxy": [
      463.0,
      464.0,
      463.0,
      463.5
    ],
    "perFrameSoleBottomYExclusive": [
      1189,
      1187,
      1188,
      1189
    ]
  },
  "threshold": "Grounded support should appear stable. Own fixed lower-boot bottom7px proxy is contour evidence, not complete-foot tracking. No per-frame registration correction applied; original-speed user review pending.",
  "files": [
    "animations/classic-sanguo-zhangfei/front3q/idle/source/frame-01-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/idle/source/frame-02-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/idle/source/frame-03-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/idle/source/frame-04-v1.png"
  ]
}
```

```json
{
  "id": "viewer_right_boot_support_variation",
  "value": {
    "xProxyRangeNativePx": [
      856.5,
      860.5
    ],
    "xSpanNativePx": 4.0,
    "soleBottomYExclusiveRangeNativePx": [
      1181,
      1184
    ],
    "ySpanNativePx": 3,
    "masterXProxy": 858.0,
    "masterSoleBottomYExclusive": 1180,
    "perFrameXProxy": [
      858.0,
      860.5,
      859.5,
      856.5
    ],
    "perFrameSoleBottomYExclusive": [
      1182,
      1181,
      1182,
      1184
    ]
  },
  "threshold": "Grounded support should appear stable. Own fixed lower-boot bottom7px proxy is contour evidence, not complete-foot tracking. No per-frame registration correction applied; original-speed user review pending.",
  "files": [
    "animations/classic-sanguo-zhangfei/front3q/idle/source/frame-01-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/idle/source/frame-02-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/idle/source/frame-03-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/idle/source/frame-04-v1.png"
  ]
}
```

```json
{
  "id": "idle_identity_weapon_and_detail_continuity_pending",
  "value": "Headband tail shape, bun/beard edges, cheek/shoulder shapes, belt/tassels, gold cloud embroidery and wavy spear blade/socket contours vary slightly across independently painted poses.",
  "threshold": "User complete-action original-speed review must judge consistent identity, volume, rigid snake-spear and painted details.",
  "files": [
    "animations/classic-sanguo-zhangfei/front3q/idle/source/frame-01-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/idle/source/frame-02-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/idle/source/frame-03-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/idle/source/frame-04-v1.png"
  ]
}
```

```json
{
  "id": "idle_breath_blink_loop_pending",
  "value": "Subtle inhale moves chest/shoulders and belt/robe details; frame3 closes both eyes, frame4 reopens.500/420/180/500ms forward4to1loop remains unapproved.",
  "threshold": "Whole-action original-speed user approval required; static contact inspection does not accept timing or seam.",
  "files": [
    "animations/classic-sanguo-zhangfei/front3q/idle/source/frame-01-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/idle/source/frame-02-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/idle/source/frame-03-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/idle/source/frame-04-v1.png"
  ]
}
```

```json
{
  "id": "native_capture_recovered_after_hint_parse",
  "value": "Idle01 actual successful result retained in functions.store, recovered from its exact native cache next exec without regeneration. Receipt captureSameExec:false; cache SHA bound.",
  "threshold": "Preserve truthful recovery/provenance; all later successful frames require immediate sameexec persistence.",
  "files": [
    "animations/classic-sanguo-zhangfei/front3q/idle/source/frame-01-v1.png",
    "records/continuation-20261127/zhangfei-idle-native-frame-01-imagegen-receipt.json"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 1,
  "value": "No ICC profile or sRGB tag in native PNG.",
  "threshold": "Document encoding; no sRGB verification claimed.",
  "files": [
    "animations/classic-sanguo-zhangfei/front3q/idle/source/frame-01-v1.png"
  ]
}
```

```json
{
  "id": "faint_native_alpha_edge",
  "frame": 1,
  "value": {
    "rawNonzeroAlphaBBox": [
      0,
      22,
      1226,
      1238
    ],
    "visibleMargins": [
      185,
      25,
      255,
      65
    ],
    "alpha1To8Pixels": 22455
  },
  "threshold": "Visible alpha>8 stays at least4px inside; delivery uniformly clears only alpha<=8; native retained.",
  "files": [
    "animations/classic-sanguo-zhangfei/front3q/idle/source/frame-01-v1.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 2,
  "value": "No ICC profile or sRGB tag in native PNG.",
  "threshold": "Document encoding; no sRGB verification claimed.",
  "files": [
    "animations/classic-sanguo-zhangfei/front3q/idle/source/frame-02-v1.png"
  ]
}
```

```json
{
  "id": "faint_native_alpha_edge",
  "frame": 2,
  "value": {
    "rawNonzeroAlphaBBox": [
      25,
      20,
      1232,
      1254
    ],
    "visibleMargins": [
      177,
      27,
      253,
      67
    ],
    "alpha1To8Pixels": 32995
  },
  "threshold": "Visible alpha>8 stays at least4px inside; delivery uniformly clears only alpha<=8; native retained.",
  "files": [
    "animations/classic-sanguo-zhangfei/front3q/idle/source/frame-02-v1.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 3,
  "value": "No ICC profile or sRGB tag in native PNG.",
  "threshold": "Document encoding; no sRGB verification claimed.",
  "files": [
    "animations/classic-sanguo-zhangfei/front3q/idle/source/frame-03-v1.png"
  ]
}
```

```json
{
  "id": "faint_native_alpha_edge",
  "frame": 3,
  "value": {
    "rawNonzeroAlphaBBox": [
      0,
      20,
      1218,
      1254
    ],
    "visibleMargins": [
      176,
      23,
      257,
      66
    ],
    "alpha1To8Pixels": 27898
  },
  "threshold": "Visible alpha>8 stays at least4px inside; delivery uniformly clears only alpha<=8; native retained.",
  "files": [
    "animations/classic-sanguo-zhangfei/front3q/idle/source/frame-03-v1.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 4,
  "value": "No ICC profile or sRGB tag in native PNG.",
  "threshold": "Document encoding; no sRGB verification claimed.",
  "files": [
    "animations/classic-sanguo-zhangfei/front3q/idle/source/frame-04-v1.png"
  ]
}
```

```json
{
  "id": "faint_native_alpha_edge",
  "frame": 4,
  "value": {
    "rawNonzeroAlphaBBox": [
      0,
      10,
      1212,
      1230
    ],
    "visibleMargins": [
      185,
      26,
      255,
      65
    ],
    "alpha1To8Pixels": 27864
  },
  "threshold": "Visible alpha>8 stays at least4px inside; delivery uniformly clears only alpha<=8; native retained.",
  "files": [
    "animations/classic-sanguo-zhangfei/front3q/idle/source/frame-04-v1.png"
  ]
}
```

```json
{
  "id": "atlas_filtering_unverified",
  "value": "2720x2720 untrimmed2x2 atlas,8px outer padding,16px gaps,no extrusion.",
  "threshold": "Unity filtering/compression and runtime import remain not_started.",
  "files": [
    "delivery/animations/classic-sanguo-zhangfei/front3q/idle/atlas.png"
  ]
}
```


## hurt · 14 WARN

```json
{
  "id": "viewer_left_boot_support_variation",
  "value": {
    "xProxyRangeNativePx": [
      458.0,
      464.5
    ],
    "xSpanNativePx": 6.5,
    "soleBottomYExclusiveRangeNativePx": [
      1188,
      1190
    ],
    "ySpanNativePx": 2,
    "masterXProxy": 464.0,
    "masterSoleBottomYExclusive": 1187,
    "perFrameXProxy": [
      458.0,
      463.0,
      464.0,
      464.5
    ],
    "perFrameSoleBottomYExclusive": [
      1188,
      1190,
      1188,
      1189
    ]
  },
  "threshold": "Grounded support should appear stable. Own fixed lower-boot bottom7px proxy is contour evidence, not complete-foot tracking. No per-frame registration correction applied; original-speed user review pending.",
  "files": [
    "animations/classic-sanguo-zhangfei/front3q/hurt/source/frame-01-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/hurt/source/frame-02-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/hurt/source/frame-03-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/hurt/source/frame-04-v1.png"
  ]
}
```

```json
{
  "id": "viewer_right_boot_support_variation",
  "value": {
    "xProxyRangeNativePx": [
      849.5,
      859.0
    ],
    "xSpanNativePx": 9.5,
    "soleBottomYExclusiveRangeNativePx": [
      1182,
      1185
    ],
    "ySpanNativePx": 3,
    "masterXProxy": 858.0,
    "masterSoleBottomYExclusive": 1180,
    "perFrameXProxy": [
      849.5,
      855.5,
      859.0,
      857.5
    ],
    "perFrameSoleBottomYExclusive": [
      1185,
      1182,
      1182,
      1184
    ]
  },
  "threshold": "Grounded support should appear stable. Own fixed lower-boot bottom7px proxy is contour evidence, not complete-foot tracking. No per-frame registration correction applied; original-speed user review pending.",
  "files": [
    "animations/classic-sanguo-zhangfei/front3q/hurt/source/frame-01-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/hurt/source/frame-02-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/hurt/source/frame-03-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/hurt/source/frame-04-v1.png"
  ]
}
```

```json
{
  "id": "hurt_recoil_direction_and_volume_pending",
  "value": "Frame2 shows eyes closed, chin lifted and shoulder/cloth reaction; backward upper-torso articulation is not confirmed by static contact. Body/head/bun breadth and pose volume change.",
  "threshold": "User complete-action original-speed pose-direction and volume approval required; any correction must redraw native source anatomy.",
  "files": [
    "animations/classic-sanguo-zhangfei/front3q/hurt/source/frame-01-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/hurt/source/frame-02-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/hurt/source/frame-03-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/hurt/source/frame-04-v1.png"
  ]
}
```

```json
{
  "id": "hurt_identity_snake_spear_cloth_continuity_pending",
  "value": "Face/bun/headband envelope, shoulder gold cloud patterns, robe motifs, left-empty-hand fingers, belt/tassels and wavy spear/socket/ferrule contours vary. One right-hand viewer-left spear ownership is retained.",
  "threshold": "User whole-action identity, hands, rigid prop and costume continuity approval required.",
  "files": [
    "animations/classic-sanguo-zhangfei/front3q/hurt/source/frame-01-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/hurt/source/frame-02-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/hurt/source/frame-03-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/hurt/source/frame-04-v1.png"
  ]
}
```

```json
{
  "id": "hurt_recovery_timing_event_pending",
  "value": "Frame3 is partially open-eyed/neutral,frame4 smiling.70/90/100/140ms andcustom:recoil160ms not user-approved or Unity-tested.",
  "threshold": "Original-speed user approval and Unity event/runtime validation required.",
  "files": [
    "animations/classic-sanguo-zhangfei/front3q/hurt/source/frame-01-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/hurt/source/frame-02-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/hurt/source/frame-03-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/hurt/source/frame-04-v1.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 1,
  "value": "No ICC profile or sRGB tag in native PNG.",
  "threshold": "Document encoding; no sRGB verification claimed.",
  "files": [
    "animations/classic-sanguo-zhangfei/front3q/hurt/source/frame-01-v1.png"
  ]
}
```

```json
{
  "id": "faint_native_alpha_edge",
  "frame": 1,
  "value": {
    "rawNonzeroAlphaBBox": [
      0,
      18,
      1228,
      1236
    ],
    "visibleMargins": [
      177,
      24,
      198,
      66
    ],
    "alpha1To8Pixels": 27901
  },
  "threshold": "Visible alpha>8 stays at least4px inside; delivery uniformly clears only alpha<=8; native retained.",
  "files": [
    "animations/classic-sanguo-zhangfei/front3q/hurt/source/frame-01-v1.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 2,
  "value": "No ICC profile or sRGB tag in native PNG.",
  "threshold": "Document encoding; no sRGB verification claimed.",
  "files": [
    "animations/classic-sanguo-zhangfei/front3q/hurt/source/frame-02-v1.png"
  ]
}
```

```json
{
  "id": "faint_native_alpha_edge",
  "frame": 2,
  "value": {
    "rawNonzeroAlphaBBox": [
      0,
      24,
      1224,
      1220
    ],
    "visibleMargins": [
      146,
      26,
      230,
      64
    ],
    "alpha1To8Pixels": 26655
  },
  "threshold": "Visible alpha>8 stays at least4px inside; delivery uniformly clears only alpha<=8; native retained.",
  "files": [
    "animations/classic-sanguo-zhangfei/front3q/hurt/source/frame-02-v1.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 3,
  "value": "No ICC profile or sRGB tag in native PNG.",
  "threshold": "Document encoding; no sRGB verification claimed.",
  "files": [
    "animations/classic-sanguo-zhangfei/front3q/hurt/source/frame-03-v1.png"
  ]
}
```

```json
{
  "id": "faint_native_alpha_edge",
  "frame": 3,
  "value": {
    "rawNonzeroAlphaBBox": [
      0,
      17,
      1236,
      1254
    ],
    "visibleMargins": [
      192,
      25,
      266,
      66
    ],
    "alpha1To8Pixels": 32064
  },
  "threshold": "Visible alpha>8 stays at least4px inside; delivery uniformly clears only alpha<=8; native retained.",
  "files": [
    "animations/classic-sanguo-zhangfei/front3q/hurt/source/frame-03-v1.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 4,
  "value": "No ICC profile or sRGB tag in native PNG.",
  "threshold": "Document encoding; no sRGB verification claimed.",
  "files": [
    "animations/classic-sanguo-zhangfei/front3q/hurt/source/frame-04-v1.png"
  ]
}
```

```json
{
  "id": "faint_native_alpha_edge",
  "frame": 4,
  "value": {
    "rawNonzeroAlphaBBox": [
      0,
      20,
      1234,
      1240
    ],
    "visibleMargins": [
      182,
      23,
      253,
      65
    ],
    "alpha1To8Pixels": 29697
  },
  "threshold": "Visible alpha>8 stays at least4px inside; delivery uniformly clears only alpha<=8; native retained.",
  "files": [
    "animations/classic-sanguo-zhangfei/front3q/hurt/source/frame-04-v1.png"
  ]
}
```

```json
{
  "id": "atlas_filtering_unverified",
  "value": "2720x2720 untrimmed2x2 atlas,8px outer padding,16px gaps,no extrusion.",
  "threshold": "Unity filtering/compression and runtime import remain not_started.",
  "files": [
    "delivery/animations/classic-sanguo-zhangfei/front3q/hurt/atlas.png"
  ]
}
```

