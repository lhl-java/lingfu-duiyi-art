# 当前发布阻塞：实查十齿，不符合九齿要求

`verified_ten_tines_vs_required_nine` · release_blocker。原图、GIF、时序和源generation未改；本动作未获人审，现排除人工审核批次。旧元数据已完整逐字节归档于 `records/continuation-20261127/prop-count-revisions/zhubajie-ten-vs-nine-v1/before/`。下文保留生产时技术与参考历史；不代表当前发布结论。当前manifest/QA/review已绑定新SHA，0新增approval。

---

# 猪八戒受击4帧候选接续

本批只制作本动作。未改已验收母图、其他角色或根目录inventory/action-contract/README；未操作Git status/HEAD/index/stage/commit/LFS。阶段备份与私有远端Push由主窗口单独处理，本批新增等待其阶段保存与远端核验。

完整动作：`E:\work\lingfu-duiyi-art\delivery\animations\classic-xiyou-zhubajie\front3q\hurt\animation.json`。
原速预览：`E:\work\lingfu-duiyi-art\delivery\animations\classic-xiyou-zhubajie\front3q\hurt\previews\index.html`。
逐图实际参考：`E:\work\lingfu-duiyi-art\records\continuation-20261127\zhubajie-hurt-reference-list.md` 及同名JSON。

共4张选定原生1254×1254 RGBA帧，独立实际builtin新绘；任何定向纠正另按runtime plan记录，最多每套一次，旧原稿/提示词/回执/birth plan保留。每次调用前实际tools.view_image重新打开同actor已验收母图 `E:/work/lingfu-duiyi-art/classic-expansion-20261129/zhubajie-master-v1/source.png` 并作为真实图像输入；若有编辑目标则在逐图参考中完整列出并实际打开/附入。返回时在同一functions.exec解析output_hint真实缓存路径、逐字节复制PNG进本项目并保存generation/receipt/call后才展示。模型/质量由宿主管理且未披露，均null；无API/CLI/CUA/key路线，无参考拼图。

猪八戒道家Q版：胖粉猪、大肚皮外露、大垂耳/猪鼻、黑金玉帽和画右系带、深绿金边敞袍/象牙裤/棕绳腰/赭围裙/棕鞋、画右小卷尾；解剖右手画左持一根完整直木杆金耙，画右空左手。实际静态观察：Actually viewed native light/dark master+four-frame contact and native1:1 boot grid: impact closes both eyes with wide distressed mouth and splayed empty palm; recoil leans backward with one eye tightly shut, other eye open, shoulder and elbow articulation; ease brings torso more upright with one eye still squinted, attached brow sweat drop/cheek hatching and palm returning to belly; recover has open brown eyes/cheerful mouth and palm settled on bare belly. All retain rotund pink pig proportions, bare belly, floppy ears/snout/chin bristles, black gold jade cap/right ties, green open robe/ivory trousers/ochre apron/rope belt/brown shoes and viewer-right pink curl tail. One complete straight wooden-shaft gold broad curved rake remains in anatomical RIGHT hand viewer-left. No source clipping, wound/blood or second prop observed.

时序70/90/100/140ms，总400ms，loop=false，[{"name": "custom:recoil", "atMs": 160}]。输出1344方图只统一清除alpha≤8并四周45px补透明边，RGB保留、scale1；无逐帧平移、缩放、旋转、镜像、warp、fit或鞋底吸附。冻结本角色原生根[613,1199]→补边根[658,1244]只作元数据；耙尾/衣摆/卷尾不定地，靴底轮廓代理不推定整体移动。

图集2×2 2720²、8px外边/16px内间距、明暗512/128四份原速GIF、512/128明暗联系表、单次HTML播放器及timing/events/registration/processing/QA完整。已实际打开原生明暗contact、原生1:1靴底grid、封装后512/128明暗静态contact；未声称已看过整段原速或通过Unity。

最终技术核对：原生图/提示词/实际参考/receipt/生成计划哈希、统一加工像素、图集切片、每份GIF实际4帧及精确时序、动作loop/事件、静态HTML链接均通过。可视触边帧：[]；24px余量例外：[]。

状态candidate_pending_user_review、userReviewConfirmed=false、Unity not_started、releaseReady=false；无自动动作验收，不据此声称整款游戏完成。实际WARN及释放阻塞逐项保留在下方。

## 原始WARN逐项

```json
[
  {
    "id": "whole_action_user_review_pending",
    "severity": "review_required",
    "value": "Static native contacts/boot grid inspected;400ms original-speed whole-action human review pending."
  },
  {
    "id": "hurt_ground_and_pose_amplitude_review",
    "frames": [
      1,
      2
    ],
    "severity": "review_required",
    "value": "Impact/recoil have visibly wider shifted shoe poses and stronger upper-body recoil than a minimal flinch. The left shoe toe is outside frozen ROI[360,1100,570,1245], and rake ferrule approaches/overlaps that ROI. Reported fixed-ROI sole/proxy values are incomplete/possibly ferrule-influenced; they must not be treated as actual whole-foot support or corrected by image translation. Full-action ground/volume continuity and small-recoil intent need human assessment."
  },
  {
    "id": "frame03_unrequested_expression_accents",
    "frame": 3,
    "severity": "review_required",
    "value": "Ease frame has one attached brow sweat drop and short cheek hatching absent from master/other frames. These are visible expression accents; human must decide whether consistent with the requested plain hurt action and Daoist Q-version finish. No auto-acceptance."
  },
  {
    "id": "rake_tine_shape_and_count_continuity_review",
    "severity": "review_required",
    "value": "Full broad gold rake head/teeth and straight wooden shaft visible in all four static frames, same hand side. Exact nine-tine count readability/spacing and apparent head/shaft/ferrule size changes require human original-speed review."
  },
  {
    "id": "pig_belly_ears_tail_volume_continuity_review",
    "severity": "review_required",
    "value": "Bare rotund belly, ears, ties and pink curl tail remain visible; volume/cloth/tail continuity needs whole-action review. No native transforms/alignment applied."
  },
  {
    "id": "native_alpha_color_unverified",
    "severity": "review_required",
    "value": "Raw faint alpha<=8 residue retained; delivery only clears alpha<=8 with RGB unchanged. Native ICC/sRGB declaration unverified."
  },
  {
    "id": "unity_atlas_runtime_unverified",
    "severity": "review_required",
    "value": "Untrimmed2x2 2720x2720 atlas,8px outer/16px inner gap,no extrusion; Unity import/filtering/compression/recoil event160ms validation not_started."
  },
  {
    "id": "source_color_encoding_unverified",
    "frame": 1,
    "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
    "files": [
      "animations/classic-xiyou-zhubajie/front3q/hurt/source/frame-01-v1.png"
    ]
  },
  {
    "id": "source_color_encoding_unverified",
    "frame": 2,
    "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
    "files": [
      "animations/classic-xiyou-zhubajie/front3q/hurt/source/frame-02-v1.png"
    ]
  },
  {
    "id": "source_color_encoding_unverified",
    "frame": 3,
    "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
    "files": [
      "animations/classic-xiyou-zhubajie/front3q/hurt/source/frame-03-v1.png"
    ]
  },
  {
    "id": "source_color_encoding_unverified",
    "frame": 4,
    "value": "Native has no ICC/sRGB tag; no verified sRGB claim.",
    "files": [
      "animations/classic-xiyou-zhubajie/front3q/hurt/source/frame-04-v1.png"
    ]
  }
]
```
