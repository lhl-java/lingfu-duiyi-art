# 林冲受击四帧候选接续

本批只负责林冲 hurt；其他人物、已通过母图与 idle/enter/attack/exit、根目录 inventory/contract/README 均未改，Git HEAD/index/status/stage/commit/LFS 均未操作。上游主窗口放行时告知阶段备份567e00da14ed571e839bcaef32bc7600ba001106，Push另由主窗口负责；本批新增尚待主窗口checkpoint与私有远端核验。

完整动作：`E:/work/lingfu-duiyi-art/delivery/animations/classic-shuihu-linchong/front3q/hurt/animation.json`。
原速预览：`E:/work/lingfu-duiyi-art/delivery/animations/classic-shuihu-linchong/front3q/hurt/previews/index.html`。
逐图实际参考：`E:/work/lingfu-duiyi-art/records/continuation-20261127/linchong-hurt-reference-list.md` 及同名 JSON。

共五次实际内置image_gen.imagegen：四张独立原生1254×1254 RGBA新绘，第一帧v1在实际看图后发现下枪杆明显弯曲；保留其原PNG/提示词/generation/receipt/birth plan，按一次纠正上限真编辑成v2。编辑前实际打开已验收母图和真实v1目标，二者作为referenced_image_paths；其余四次原生新绘每次重新打开同母图并作为唯一图像输入。五次工具返回均在同一个functions.exec里解析output_hint真实缓存路径、逐字节复制原PNG并保存generation/receipt/call后才展示。工具实际model/quality均未披露，记null，无API/CLI/CUA/key路线。

选定运行帧为frame01-v2/frame02-v1/frame03-v1/frame04-v1；v1弯杆稿归档废选，不进入runtime。原birth plan不变，新增runtime-plan-v2记录选择与来源。只新增hurt专用capture/package/verify辅助脚本，共用idle/hurt及其他动作脚本保持不动。没有对任何原图做镜像、复制变姿、缩放、旋转、平移、对齐、warp或程序拉直。

每帧成图均沿用已验收林冲母图 `E:/work/lingfu-duiyi-art/classic-expansion-20261129/linchong-master-v1/source.png`：道家Q版青绿/象牙/金/玉/红材质、英武短须面貌、绿武士巾/垂带与披风、解剖右手画面左持一根完整直绿杆银叶枪/金玉socket/红缨/金枪尾，画面右空左手。唯一纠正另加本帧实际v1作编辑目标；逐成图和归档稿的绝对路径、用途及SHA见参考MD/JSON，无参考拼图。

时序70/90/100/140ms，总400ms，loop=false，custom:recoil@160ms。输出1344方图只统一清除alpha≤8并四周45px补透明边，保留RGB、scale1。根点native[615.5,1195]→pad[660.5,1240]来自本角色冻结独立靴底；枪尾和衣摆不定地。轮廓代理不用于推定整体平移、更未用于对齐图。

2×2图集2720²、8px外边/16px内间距、4份明暗512/128原速GIF、512/128明暗联系表、单次400ms HTML播放器和时序/事件/注册/逐帧processing记录齐。已实际tools.view_image查看原生母图与原稿、原生明暗联系表、1:1靴底网格、封装后512/128明暗静态联系表；未声称观看整段原速或完成Unity验证。

`qa/continuation-20261127/linchong-hurt-final-verification.json`核对源/提示词/实际参考/回执/生成计划哈希、统一加工像素、图集切片、四GIF4帧及精确时序、事件与静态HTML链接。技术检查通过，当前无静态触边/弯断枪杆释放阻塞项；仍保持candidate_pending_user_review、userReviewConfirmed=false、Unity not_started、releaseReady=false。零新增验收，不能推定整款游戏已完成。

实际WARN：四帧顶部22/17/18/19px未达请求24px，但alpha>8均未触边；保留原图未为数字美化再重绘。帧1靴底轮廓展开，实际左支撑452.5/右780.5相对母图463/768有变化；这只是轮廓代理，必须看原速落地/体积连续性。v2金枪尾较母图宽圆，帧3到4差异较小；完整枪长/枪头、帽带/披风/体积需原速整体审核。sRGB/ICC未标记、低alpha原生残留统一清理、Unity图集/过滤/压缩/事件尚待验证。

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
    "id": "boot_support_contour_variation",
    "severity": "review_required",
    "value": "Actually viewed native1:1 boot grid. Accepted boot support proxies left463/right768, sole1193/1195; selected frames left452.5/454.5/461/463 and right780.5/767/771/770, soles left1197/1195/1196/1196 and right1198/1198/1200/1199. Frame1 stance/boot contour spread is visible. These contour proxies do not prove whole-body translation; source art is not shifted/snapped. Original-speed ground/volume continuity review remains required."
  },
  {
    "id": "frame01_v2_finial_shape_variation",
    "frame": 1,
    "severity": "review_required",
    "value": "The actual straight-spear edit retained full pole and hands but its lower gold finial reads broader/rounder than the accepted master. Exact spear-head/shaft/finial volume continuity must be checked over the full action; no further edit made after the one permitted correction."
  },
  {
    "id": "ease_to_recover_small_pose_difference",
    "frames": [
      3,
      4
    ],
    "severity": "review_required",
    "value": "Frame3 ease and frame4 recover are distinct independent native drawings, but the pose difference is intentionally small and the relaxed expression returns quickly after recoil. Assess 400ms whole-action pacing at original speed."
  },
  {
    "id": "native_visible_margin_below_requested24",
    "frame": 1,
    "severity": "review_required",
    "value": [
      287,
      22,
      217,
      56
    ],
    "files": [
      "animations/classic-shuihu-linchong/front3q/hurt/source/frame-01-v2.png"
    ],
    "note": "Raw source retained. Padding does not restore any off-canvas spear pixels. No art acceptance."
  },
  {
    "id": "source_color_encoding_unverified",
    "frame": 1,
    "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
    "files": [
      "animations/classic-shuihu-linchong/front3q/hurt/source/frame-01-v2.png"
    ]
  },
  {
    "id": "native_visible_margin_below_requested24",
    "frame": 2,
    "severity": "review_required",
    "value": [
      280,
      17,
      159,
      56
    ],
    "files": [
      "animations/classic-shuihu-linchong/front3q/hurt/source/frame-02-v1.png"
    ],
    "note": "Raw source retained. Padding does not restore any off-canvas spear pixels. No art acceptance."
  },
  {
    "id": "source_color_encoding_unverified",
    "frame": 2,
    "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
    "files": [
      "animations/classic-shuihu-linchong/front3q/hurt/source/frame-02-v1.png"
    ]
  },
  {
    "id": "native_visible_margin_below_requested24",
    "frame": 3,
    "severity": "review_required",
    "value": [
      272,
      18,
      243,
      54
    ],
    "files": [
      "animations/classic-shuihu-linchong/front3q/hurt/source/frame-03-v1.png"
    ],
    "note": "Raw source retained. Padding does not restore any off-canvas spear pixels. No art acceptance."
  },
  {
    "id": "source_color_encoding_unverified",
    "frame": 3,
    "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
    "files": [
      "animations/classic-shuihu-linchong/front3q/hurt/source/frame-03-v1.png"
    ]
  },
  {
    "id": "native_visible_margin_below_requested24",
    "frame": 4,
    "severity": "review_required",
    "value": [
      284,
      19,
      248,
      55
    ],
    "files": [
      "animations/classic-shuihu-linchong/front3q/hurt/source/frame-04-v1.png"
    ],
    "note": "Raw source retained. Padding does not restore any off-canvas spear pixels. No art acceptance."
  },
  {
    "id": "source_color_encoding_unverified",
    "frame": 4,
    "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
    "files": [
      "animations/classic-shuihu-linchong/front3q/hurt/source/frame-04-v1.png"
    ]
  }
]
```
