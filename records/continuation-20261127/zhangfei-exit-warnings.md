# 张飞退场候选：全部WARN原文

每条保留发布QA中的id/value/threshold/files。共19条，其中发布阻塞1条。

```json
{
  "id": "viewer_left_boot_support_variation",
  "value": {
    "perFrameXProxy": [
      466.0,
      467.5,
      491.5,
      464.0,
      473.5,
      464.0
    ],
    "perFrameSoleBottomYExclusive": [
      1196,
      1189,
      1190,
      1189,
      1189,
      1189
    ],
    "xSpanNativePx": 27.5,
    "soleSpanNativePx": 7,
    "masterXProxy": 464.0,
    "masterSoleBottomYExclusive": 1187
  },
  "threshold": "Small local departure step should preserve coherent support and footprint continuity; fixed lower-boot contour proxies alone are not complete-foot tracking. No corrective registration applied.",
  "files": [
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-01-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-02-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-03-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-04-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-05-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-06-v1.png"
  ]
}
```

```json
{
  "id": "viewer_right_boot_support_variation",
  "value": {
    "perFrameXProxy": [
      856.5,
      869.5,
      824.5,
      864.5,
      706.0,
      861.5
    ],
    "perFrameSoleBottomYExclusive": [
      1193,
      1181,
      1173,
      1182,
      1182,
      1184
    ],
    "xSpanNativePx": 163.5,
    "soleSpanNativePx": 20,
    "masterXProxy": 858.0,
    "masterSoleBottomYExclusive": 1180
  },
  "threshold": "Small local departure step should preserve coherent support and footprint continuity; fixed lower-boot contour proxies alone are not complete-foot tracking. No corrective registration applied.",
  "files": [
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-01-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-02-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-03-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-04-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-05-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-06-v1.png"
  ]
}
```

```json
{
  "id": "exit_collect_footprint_exceeds_tiny_step",
  "severity": "release_blocker",
  "value": "Frame5 viewer-right boot is visibly collected far inward under torso; its bottom7px proxy706 versus accepted858 (152px inward) and adjacent frame4=864.5/frame6=861.5. The planned tiny departure/return step is not met.",
  "threshold": "Original plan requests only about10nativepx local step and collect near original support. This source requires explicit whole-action review and targeted native redraw before final release; never hide it with frame translation/scale.",
  "files": [
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-05-v1.png"
  ]
}
```

```json
{
  "id": "exit_sidestep_support_and_direction_pending",
  "severity": "review_required",
  "value": "Frame3 visibly raises/tilts viewer-right boot; viewer-left support proxy491.5 versus accepted464 (27.5px). Raised right sole1173 versus1180, and tilted-sole bottom7px proxy824.5 is not whole-foot centre.",
  "threshold": "Viewer-left supporting foot should stay close to original footprint; intended local viewer-right step and balance need whole-action original-speed review.",
  "files": [
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-03-v1.png"
  ]
}
```

```json
{
  "id": "exit_identity_volume_prop_detail_continuity_pending",
  "severity": "review_required",
  "value": "Head/bun/beard/shoulder and body volumes vary; frame4 bun reaches visibly higher, robe tails spread farther, face looks younger/rounder in some poses. Wavy blade contour/engraving, gold socket, grip height, belt/tassels and cloud motifs vary. Same right-hand viewer-left single snake-spear ownership and left empty waist fist remain.",
  "threshold": "Accepted ZhangFei original Daoist Q proportions, rigid weapon size and painted identity should remain stable through complete action. No claim of automatic identity/volume acceptance.",
  "files": [
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-01-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-02-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-03-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-04-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-05-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-06-v1.png"
  ]
}
```

```json
{
  "id": "exit_lower_pose_and_weapon_level_pending",
  "severity": "review_required",
  "value": "Frame1 lowers silver spear point to native y73 versus accepted y29; later pointsy45/35/35/42/44. Shoulder/head positioning and spear vertical level change more than the planned tiny8px adjustment.",
  "threshold": "Full original rigid weapon/body size must remain stable with joint-driven changes; user must judge low-ready transition and consistent volume at original speed. All six visible margins exceed24px.",
  "files": [
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-01-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-02-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-03-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-04-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-05-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-06-v1.png"
  ]
}
```

```json
{
  "id": "exit_whole_action_timing_leave_pending",
  "value": "80/80/80/80/80/160ms one-shot560ms;custom:leave400ms starts frame6 visible hold. Native frame5collect to6settle foot placement changes abruptly. GIF repeats only for preview.",
  "threshold": "Whole-action original-speed user approval and Unity/runtime event validation required. Character remains visible; leave is metadata only.",
  "files": [
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-01-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-02-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-03-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-04-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-05-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-06-v1.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 1,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "threshold": "Color encoding remains unverified; source bytes retained without color conversion.",
  "files": [
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-01-v1.png"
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
      21,
      1230,
      1254
    ],
    "alpha1To8Pixels": 35452,
    "visibleMargins": [
      177,
      73,
      245,
      58
    ]
  },
  "threshold": "Only native alpha<=8 is uniformly cleared; visible alpha>8 must remain at least24px inside. Native source unchanged.",
  "files": [
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-01-v1.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 2,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "threshold": "Color encoding remains unverified; source bytes retained without color conversion.",
  "files": [
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-02-v1.png"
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
      7,
      1246,
      1230
    ],
    "alpha1To8Pixels": 27129,
    "visibleMargins": [
      172,
      45,
      266,
      65
    ]
  },
  "threshold": "Only native alpha<=8 is uniformly cleared; visible alpha>8 must remain at least24px inside. Native source unchanged.",
  "files": [
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-02-v1.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 3,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "threshold": "Color encoding remains unverified; source bytes retained without color conversion.",
  "files": [
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-03-v1.png"
  ]
}
```

```json
{
  "id": "faint_native_alpha_edge",
  "frame": 3,
  "value": {
    "rawNonzeroAlphaBBox": [
      33,
      19,
      1240,
      1254
    ],
    "alpha1To8Pixels": 38288,
    "visibleMargins": [
      158,
      35,
      208,
      64
    ]
  },
  "threshold": "Only native alpha<=8 is uniformly cleared; visible alpha>8 must remain at least24px inside. Native source unchanged.",
  "files": [
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-03-v1.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 4,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "threshold": "Color encoding remains unverified; source bytes retained without color conversion.",
  "files": [
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-04-v1.png"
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
      21,
      1146,
      1254
    ],
    "alpha1To8Pixels": 37808,
    "visibleMargins": [
      155,
      35,
      181,
      65
    ]
  },
  "threshold": "Only native alpha<=8 is uniformly cleared; visible alpha>8 must remain at least24px inside. Native source unchanged.",
  "files": [
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-04-v1.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 5,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "threshold": "Color encoding remains unverified; source bytes retained without color conversion.",
  "files": [
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-05-v1.png"
  ]
}
```

```json
{
  "id": "source_color_encoding_unverified",
  "frame": 6,
  "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
  "threshold": "Color encoding remains unverified; source bytes retained without color conversion.",
  "files": [
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-06-v1.png"
  ]
}
```

```json
{
  "id": "faint_native_alpha_edge",
  "frame": 6,
  "value": {
    "rawNonzeroAlphaBBox": [
      0,
      23,
      1240,
      1234
    ],
    "alpha1To8Pixels": 23926,
    "visibleMargins": [
      179,
      44,
      254,
      65
    ]
  },
  "threshold": "Only native alpha<=8 is uniformly cleared; visible alpha>8 must remain at least24px inside. Native source unchanged.",
  "files": [
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-06-v1.png"
  ]
}
```

```json
{
  "id": "atlas_filtering_unverified",
  "value": "4080x2720 untrimmed3x2 atlas,8px outer padding,16px gaps,no extrusion.",
  "threshold": "Unity import/maxTextureSize/filtering/compression/runtime validation remains not_started.",
  "files": [
    "delivery/animations/classic-sanguo-zhangfei/front3q/exit/atlas.png"
  ]
}
```
