# 武松hurt四帧候选交接

- 仅本角色本动作；状态 candidate_pending_user_review，userReviewConfirmed=false，Unity not_started，releaseReady=false。母图通过不是动作通过。
- 动画：`E:\work\lingfu-duiyi-art\delivery\animations\classic-shuihu-wusong\front3q\hurt\animation.json`
- 预览：`E:\work\lingfu-duiyi-art\delivery\animations\classic-shuihu-wusong\front3q\hurt\previews\index.html`；明暗512/128四个GIF时间逐帧验证，静态联系表已实看，未声称观看原速播放。
- QA：`E:\work\lingfu-duiyi-art\qa\continuation-20261127\wusong-hurt-candidate.json`；验证：`E:\work\lingfu-duiyi-art\qa\continuation-20261127\wusong-hurt-final-verification.json`。
- 逐图实际参考图：`E:\work\lingfu-duiyi-art\records\continuation-20261127\wusong-hurt-reference-list.md` 和 JSON同名；全部4张原图各自本次实开并真实传入 `E:\work\lingfu-duiyi-art\classic-expansion-20261129\wusong-master-v1\source.png`，用途为武松道家Q身份、绿色行者服装、双戒刀各归原手、体量、材质、画法和相机。无拼图/无其他图作为输入。各图完整路径、用途、SHA、prompt、receipt、generation均逐帧列明。
- 模型/quality 宿主未披露均null；8bit1254RGBA原图逐次同exec保存源+generation+receipt后展示，源birthplan和hash冻结。clone恢复只依赖项目内源和证据，不需要host cache。
- 自己独立靴底根 native[621.25,1215] → pad[666.25,1260]；registration SHA aa09a183cc83524077792e8a80b5335c5a95c224d3cb2cfb8b5fe702bdd3f13a。双刀尖/衣摆不是地面。
- 唯一出图处理：统一alpha≤8置0，RGB不变，加45px透明边至1344；无逐帧fit/平移/缩放/镜像/移脚/复制。2720固定2x2图集、atlas map/timing/events齐全。
- 不改原180母图/全局索引/其他窗口/Git。保存与Push由主窗口按owned清单负责；本agent未提交或Push。

实际保留警告：
- {"id": "complete_action_user_review_pending", "severity": "review_required", "value": "Actual static native/contact/1:1 boot grids inspected. Whole action original-speed human review remains pending; no original-speed playback claim."}
- {"id": "native_faint_alpha_and_color_encoding_unverified", "severity": "review_required", "value": "Native faint alpha<=8 pixels preserved in originals; delivery only clears alpha<=8 uniformly. Native has no ICC/sRGB declaration; no verified sRGB claim."}
- {"id": "unity_atlas_filtering_unverified", "severity": "review_required", "value": "2x2 fixed2720 atlas, outer8/gap16/no extrusion; Unity filtering/compression/import and runtime timing not_started."}
- {"id": "hurt_sabre_head_and_volume_continuity_review", "severity": "review_required", "value": "Recoil changes head tilt, shoulder contour and two sabre angles; ease/recovery settle back. Original-speed body/weapon volume and sole support continuity require whole-action human judgment. Distinct hashes alone do not establish animation quality."}
- {"id": "hurt_recoil_boot_support_and_fast_ease_review", "severity": "review_required", "value": "Frame02 boot-only bottom7px proxies shift about23/31px left from own master; frame03 returns near master support and already shows open-eye small smile. Full original-speed reaction/support continuity needs user judgment. These proxies alone do not prove an entire foot translation. No source edit or programmatic alignment."}
- {"id": "source_color_encoding_unverified", "frame": 1, "value": "Native has no ICC/sRGB tag; no verified sRGB claim.", "files": ["animations/classic-shuihu-wusong/front3q/hurt/source/frame-01-v1.png"]}
- {"id": "source_color_encoding_unverified", "frame": 2, "value": "Native has no ICC/sRGB tag; no verified sRGB claim.", "files": ["animations/classic-shuihu-wusong/front3q/hurt/source/frame-02-v1.png"]}
- {"id": "native_visible_margin_below_requested24", "frame": 3, "severity": "review_required", "value": [48, 18, 49, 35], "files": ["animations/classic-shuihu-wusong/front3q/hurt/source/frame-03-v1.png"], "note": "Raw source retained. Padding does not restore any off-canvas hair/blade/boot pixels. No art acceptance."}
- {"id": "source_color_encoding_unverified", "frame": 3, "value": "Native has no ICC/sRGB tag; no verified sRGB claim.", "files": ["animations/classic-shuihu-wusong/front3q/hurt/source/frame-03-v1.png"]}
- {"id": "native_visible_margin_below_requested24", "frame": 4, "severity": "review_required", "value": [49, 21, 49, 36], "files": ["animations/classic-shuihu-wusong/front3q/hurt/source/frame-04-v1.png"], "note": "Raw source retained. Padding does not restore any off-canvas hair/blade/boot pixels. No art acceptance."}
- {"id": "source_color_encoding_unverified", "frame": 4, "value": "Native has no ICC/sRGB tag; no verified sRGB claim.", "files": ["animations/classic-shuihu-wusong/front3q/hurt/source/frame-04-v1.png"]}
