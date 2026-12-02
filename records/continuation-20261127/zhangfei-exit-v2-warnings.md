# 张飞退场候选：全部WARN原文

每条保留发布QA中的id/value/threshold/files。共21条，其中发布阻塞0条。

```json
{
  "id": "viewer_left_boot_support_variation",
  "value": {
    "perFrameXProxy": [
      466.0,
      467.5,
      491.5,
      464.0,
      465.5,
      464.0
    ],
    "perFrameSoleBottomYExclusive": [
      1196,
      1189,
      1190,
      1189,
      1191,
      1189
    ],
    "xSpanNativePx": 27.5,
    "soleSpanNativePx": 7,
    "masterXProxy": 464.0,
    "masterSoleBottomYExclusive": 1187
  },
  "threshold": "Coherent support and footprint continuity still require complete-action original-speed review. Fixed lower-boot7px contour proxies are not complete-foot tracking; no source alignment applied.",
  "files": [
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-01-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-02-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-03-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-04-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-05-v2.png",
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
      880.0,
      861.5
    ],
    "perFrameSoleBottomYExclusive": [
      1193,
      1181,
      1173,
      1182,
      1188,
      1184
    ],
    "xSpanNativePx": 55.5,
    "soleSpanNativePx": 20,
    "masterXProxy": 858.0,
    "masterSoleBottomYExclusive": 1180
  },
  "threshold": "Coherent support and footprint continuity still require complete-action original-speed review. Fixed lower-boot7px contour proxies are not complete-foot tracking; no source alignment applied.",
  "files": [
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-01-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-02-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-03-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-04-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-05-v2.png",
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-06-v1.png"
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
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-05-v2.png",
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
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-05-v2.png",
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-06-v1.png"
  ]
}
```

```json
{
  "id": "exit_v2_collect_residual_support_pending",
  "severity": "review_required",
  "value": {
    "v1RightSupportProxy": 706,
    "v2RightSupportProxy": 880,
    "masterRightProxy": 858,
    "adjacentFrame6RightProxy": 861.5,
    "v2RightDeltaFromMaster": 22,
    "v2RightDeltaFromFrame6": 18.5,
    "v2LeftProxy": 465.5,
    "masterLeftProxy": 464,
    "v2Soles": [
      1191,
      1188
    ],
    "adjacentFrame6Soles": [
      1189,
      1184
    ]
  },
  "threshold": "Known152px inward collect defect is visibly removed. Residual15..25px right-boot outline/stance difference and4px sole-height difference versus neighbour remain for original-speed user action review; no exact footprint acceptance is inferred.",
  "files": [
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-05-v2.png",
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-06-v1.png"
  ]
}
```

```json
{
  "id": "exit_v2_upperbody_painted_correction_continuity_pending",
  "severity": "review_required",
  "value": "One true three-reference image edit redraws lower-leg anatomy and also slightly changes face/bun, gold cloud ornaments, robe folds, tassels and silver spear contours versus05v1. Same overall native scale, camera, right-hand viewer-left single spear and empty left waist fist remain recognisable.",
  "threshold": "User complete-action identity/volume/rigid prop continuity review remains required; no procedural source fitting or limb pixel transfer was used.",
  "files": [
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-05-v2.png"
  ]
}
```

```json
{
  "id": "exit_whole_action_timing_leave_pending",
  "value": "Selected560ms action retains original frames1/2/3/4/6, replaces only05withv2;80/80/80/80/80/160ms andcustom:leave400ms. GIF repeats for preview; runtime clip.loop:false.",
  "threshold": "User whole-action original-speed approval and Unity event/runtime validation remain pending.",
  "files": [
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-01-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-02-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-03-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-04-v1.png",
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-05-v2.png",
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
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-05-v2.png"
  ]
}
```

```json
{
  "id": "faint_native_alpha_edge",
  "frame": 5,
  "value": {
    "rawNonzeroAlphaBBox": [
      0,
      30,
      1184,
      1254
    ],
    "alpha1To8Pixels": 27059,
    "visibleMargins": [
      178,
      33,
      262,
      63
    ]
  },
  "threshold": "Only native alpha<=8 is uniformly cleared; visible alpha>8 must remain at least24px inside. Native source unchanged.",
  "files": [
    "animations/classic-sanguo-zhangfei/front3q/exit/source/frame-05-v2.png"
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
    "delivery/animations/classic-sanguo-zhangfei/front3q/exit-v2/atlas.png"
  ]
}
```
