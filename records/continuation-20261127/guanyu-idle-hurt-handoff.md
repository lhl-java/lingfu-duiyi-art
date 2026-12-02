# 关羽待机 / 受击候选包接续交付

本批完成两个整段候选动作的技术导出与静态检查，新增人工验收通过动作数为 0，整款美术未完成。没有新生图，没有新生成费用；沿用已落盘的 8 张独立原生 RGBA 姿势。原生成使用宿主内置 image_gen.imagegen，实际模型与质量档未披露。

## 动作交付

| 动作 | 帧数 | 时序 | 整段 | 循环 | 事件 |
| --- | --- | --- | --- | --- | --- |
| idle 待机 | 4 | 500 / 420 / 180 / 500 ms | 1600 ms | 是 | 无 |
| hurt 受击 | 4 | 70 / 90 / 100 / 140 ms | 400 ms | 否 | custom:recoil @160 ms |

源图均为 1254×1254 RGBA。只清理 alpha≤8，保留 RGB，并统一加 45 px 透明边至 1344×1344；禁止逐帧平移、贴脚、缩放、裁切、变形、镜像。固定 root 为 [657,1270]；图集为 2720×2720 RGBA，2×2 排列，外边 8 px、间隔 16 px，不旋转、不裁边、无 extrusion。

GIF 使用每帧原时长并重复展示；hurt 本身是一次性动作。HTML 单轮播放器可查看事件；本批只实际检查静态联系表，没有声称已观看整段实速或运行 Unity。

## 验证与审核边界

已实际打开已验收关羽原生母图、两套原生明暗联系表、两个 1:1 靴部网格，以及两套导出的 512/128 明暗联系表。独立检查脚本为 `scripts/verify_guanyu_idle_hurt_candidate.py`，结果写入 `records/continuation-20261127/guanyu-idle-hurt-final-audit.json`。该记录保留原 classic 180 文件和本批 16 个原生图片/生成侧车的前后 SHA。

`guanyu-idle-hurt-resume.json` 已刷新为 8/8 原图和回执存在，旧的 hurt04 未存在快照保存在 verificationHistory，8 条成功调用历史未改写。

idle 的细微头身体积、胡须/帽带/流苏和刀身高光变化以及 4→1 接缝需要整段原速审核。hurt 的 recoil 更接近蜷身/下蹲，尚未确认后仰方向；靴形及支撑轮廓、帽带与胡须变化、soften 已近就绪的表情和恢复节奏均保留警告。色彩编码缺少 ICC/sRGB 标签，图集过滤与压缩尚未经过 Unity 验证。

全部仍为 `candidate_pending_user_review`，`userReviewConfirmed=false`，`unityValidation=not_started`。本批未修改 accepted master、classic 180 文件、全局清单、动作合同或 Git。提交/推送由主代理独占处理。

## 逐图实际参考图

本批没有新生成或重新编辑原生图；下列为原始生成回执记录的实际输入。每次原始调用前均有实际 tools.view_image 与 referenced_image_paths 附图证据；无参考拼图。正式 master.png 只用于一致性核验，不冒充实际输入。

## idle 包文件

- animation：`E:\work\lingfu-duiyi-art\delivery\animations\classic-sanguo-guanyu\front3q\idle\animation.json`
- atlas / slices：`E:\work\lingfu-duiyi-art\delivery\animations\classic-sanguo-guanyu\front3q\idle\atlas.png`；`E:\work\lingfu-duiyi-art\delivery\animations\classic-sanguo-guanyu\front3q\idle\atlas.json`
- 预览入口：`E:\work\lingfu-duiyi-art\delivery\animations\classic-sanguo-guanyu\front3q\idle\previews\index.html`
- 审核 item：`E:\work\lingfu-duiyi-art\records\continuation-20261127\review-guanyu-idle-items.json`
- 逐帧参考：`E:\work\lingfu-duiyi-art\records\continuation-20261127\guanyu-idle-reference-list.md`
- owned 清单：`E:\work\lingfu-duiyi-art\records\continuation-20261127\guanyu-idle-owned-files.json`

### idle 成图 1 · rest

- 原生成图：`E:\work\lingfu-duiyi-art\animations\classic-sanguo-guanyu\front3q\idle\source\frame-01-v1.png`
- 对应交付帧：`E:\work\lingfu-duiyi-art\delivery\animations\classic-sanguo-guanyu\front3q\idle\frames\frame-00.png`
- 实际参考图：`E:\work\lingfu-duiyi-art\classic-expansion-20261129\guanyu-master-v1\source.png`
- 用途：PRIMARY accepted native GuanYu Daoist Q identity: red face/brown almond eyes/slanted brows, long black moustache/beard, green cloth cap and gold-jade front with right-flowing tails, green ivory gold cloud robe/trousers/white-toe boots, anatomical right hand viewer-left one upright green-shaft guandao with green silver crescent blade/gold dragon socket/red tassel/full lower ferrule, empty left hand viewer-right near belt; exact front3q camera/volume/material/soft daylight
- 参考 SHA-256：`53291fe8b3a49a31d49c4771a4347318b173aa89edd49069eba10ee8dabcb717`
- 实际原生回执：`E:\work\lingfu-duiyi-art\records\continuation-20261127\guanyu-idle-native-frame-01-imagegen-receipt.json`
- 参考拼图：未使用。

### idle 成图 2 · inhale

- 原生成图：`E:\work\lingfu-duiyi-art\animations\classic-sanguo-guanyu\front3q\idle\source\frame-02-v1.png`
- 对应交付帧：`E:\work\lingfu-duiyi-art\delivery\animations\classic-sanguo-guanyu\front3q\idle\frames\frame-01.png`
- 实际参考图：`E:\work\lingfu-duiyi-art\classic-expansion-20261129\guanyu-master-v1\source.png`
- 用途：PRIMARY accepted native GuanYu Daoist Q identity: red face/brown almond eyes/slanted brows, long black moustache/beard, green cloth cap and gold-jade front with right-flowing tails, green ivory gold cloud robe/trousers/white-toe boots, anatomical right hand viewer-left one upright green-shaft guandao with green silver crescent blade/gold dragon socket/red tassel/full lower ferrule, empty left hand viewer-right near belt; exact front3q camera/volume/material/soft daylight
- 参考 SHA-256：`53291fe8b3a49a31d49c4771a4347318b173aa89edd49069eba10ee8dabcb717`
- 实际原生回执：`E:\work\lingfu-duiyi-art\records\continuation-20261127\guanyu-idle-native-frame-02-imagegen-receipt.json`
- 参考拼图：未使用。

### idle 成图 3 · blink

- 原生成图：`E:\work\lingfu-duiyi-art\animations\classic-sanguo-guanyu\front3q\idle\source\frame-03-v1.png`
- 对应交付帧：`E:\work\lingfu-duiyi-art\delivery\animations\classic-sanguo-guanyu\front3q\idle\frames\frame-02.png`
- 实际参考图：`E:\work\lingfu-duiyi-art\classic-expansion-20261129\guanyu-master-v1\source.png`
- 用途：PRIMARY accepted native GuanYu Daoist Q identity: red face/brown almond eyes/slanted brows, long black moustache/beard, green cloth cap and gold-jade front with right-flowing tails, green ivory gold cloud robe/trousers/white-toe boots, anatomical right hand viewer-left one upright green-shaft guandao with green silver crescent blade/gold dragon socket/red tassel/full lower ferrule, empty left hand viewer-right near belt; exact front3q camera/volume/material/soft daylight
- 参考 SHA-256：`53291fe8b3a49a31d49c4771a4347318b173aa89edd49069eba10ee8dabcb717`
- 实际原生回执：`E:\work\lingfu-duiyi-art\records\continuation-20261127\guanyu-idle-native-frame-03-imagegen-receipt.json`
- 参考拼图：未使用。

### idle 成图 4 · exhale

- 原生成图：`E:\work\lingfu-duiyi-art\animations\classic-sanguo-guanyu\front3q\idle\source\frame-04-v1.png`
- 对应交付帧：`E:\work\lingfu-duiyi-art\delivery\animations\classic-sanguo-guanyu\front3q\idle\frames\frame-03.png`
- 实际参考图：`E:\work\lingfu-duiyi-art\classic-expansion-20261129\guanyu-master-v1\source.png`
- 用途：PRIMARY accepted native GuanYu Daoist Q identity: red face/brown almond eyes/slanted brows, long black moustache/beard, green cloth cap and gold-jade front with right-flowing tails, green ivory gold cloud robe/trousers/white-toe boots, anatomical right hand viewer-left one upright green-shaft guandao with green silver crescent blade/gold dragon socket/red tassel/full lower ferrule, empty left hand viewer-right near belt; exact front3q camera/volume/material/soft daylight
- 参考 SHA-256：`53291fe8b3a49a31d49c4771a4347318b173aa89edd49069eba10ee8dabcb717`
- 实际原生回执：`E:\work\lingfu-duiyi-art\records\continuation-20261127\guanyu-idle-native-frame-04-imagegen-receipt.json`
- 参考拼图：未使用。

idle 的 atlas、四个明暗/大小 GIF、512/128 明暗联系表均由上述 4 张对应交付帧合成，不增加图像生成输入。每个派生图的来源和 SHA 保存在同路径 `.processing.json`。

## hurt 包文件

- animation：`E:\work\lingfu-duiyi-art\delivery\animations\classic-sanguo-guanyu\front3q\hurt\animation.json`
- atlas / slices：`E:\work\lingfu-duiyi-art\delivery\animations\classic-sanguo-guanyu\front3q\hurt\atlas.png`；`E:\work\lingfu-duiyi-art\delivery\animations\classic-sanguo-guanyu\front3q\hurt\atlas.json`
- 预览入口：`E:\work\lingfu-duiyi-art\delivery\animations\classic-sanguo-guanyu\front3q\hurt\previews\index.html`
- 审核 item：`E:\work\lingfu-duiyi-art\records\continuation-20261127\review-guanyu-hurt-items.json`
- 逐帧参考：`E:\work\lingfu-duiyi-art\records\continuation-20261127\guanyu-hurt-reference-list.md`
- owned 清单：`E:\work\lingfu-duiyi-art\records\continuation-20261127\guanyu-hurt-owned-files.json`

### hurt 成图 1 · impact

- 原生成图：`E:\work\lingfu-duiyi-art\animations\classic-sanguo-guanyu\front3q\hurt\source\frame-01-v1.png`
- 对应交付帧：`E:\work\lingfu-duiyi-art\delivery\animations\classic-sanguo-guanyu\front3q\hurt\frames\frame-00.png`
- 实际参考图：`E:\work\lingfu-duiyi-art\classic-expansion-20261129\guanyu-master-v1\source.png`
- 用途：PRIMARY accepted native GuanYu Daoist Q identity: red face/brown almond eyes/slanted brows, long black moustache/beard, green cloth cap and gold-jade front with right-flowing tails, green ivory gold cloud robe/trousers/white-toe boots, anatomical right hand viewer-left one upright green-shaft guandao with green silver crescent blade/gold dragon socket/red tassel/full lower ferrule, empty left hand viewer-right near belt; exact front3q camera/volume/material/soft daylight
- 参考 SHA-256：`53291fe8b3a49a31d49c4771a4347318b173aa89edd49069eba10ee8dabcb717`
- 实际原生回执：`E:\work\lingfu-duiyi-art\records\continuation-20261127\guanyu-hurt-native-frame-01-imagegen-receipt.json`
- 参考拼图：未使用。

### hurt 成图 2 · recoil

- 原生成图：`E:\work\lingfu-duiyi-art\animations\classic-sanguo-guanyu\front3q\hurt\source\frame-02-v1.png`
- 对应交付帧：`E:\work\lingfu-duiyi-art\delivery\animations\classic-sanguo-guanyu\front3q\hurt\frames\frame-01.png`
- 实际参考图：`E:\work\lingfu-duiyi-art\classic-expansion-20261129\guanyu-master-v1\source.png`
- 用途：PRIMARY accepted native GuanYu Daoist Q identity: red face/brown almond eyes/slanted brows, long black moustache/beard, green cloth cap and gold-jade front with right-flowing tails, green ivory gold cloud robe/trousers/white-toe boots, anatomical right hand viewer-left one upright green-shaft guandao with green silver crescent blade/gold dragon socket/red tassel/full lower ferrule, empty left hand viewer-right near belt; exact front3q camera/volume/material/soft daylight
- 参考 SHA-256：`53291fe8b3a49a31d49c4771a4347318b173aa89edd49069eba10ee8dabcb717`
- 实际原生回执：`E:\work\lingfu-duiyi-art\records\continuation-20261127\guanyu-hurt-native-frame-02-imagegen-receipt.json`
- 参考拼图：未使用。

### hurt 成图 3 · soften

- 原生成图：`E:\work\lingfu-duiyi-art\animations\classic-sanguo-guanyu\front3q\hurt\source\frame-03-v1.png`
- 对应交付帧：`E:\work\lingfu-duiyi-art\delivery\animations\classic-sanguo-guanyu\front3q\hurt\frames\frame-02.png`
- 实际参考图：`E:\work\lingfu-duiyi-art\classic-expansion-20261129\guanyu-master-v1\source.png`
- 用途：PRIMARY accepted native GuanYu Daoist Q identity: red face/brown almond eyes/slanted brows, long black moustache/beard, green cloth cap and gold-jade front with right-flowing tails, green ivory gold cloud robe/trousers/white-toe boots, anatomical right hand viewer-left one upright green-shaft guandao with green silver crescent blade/gold dragon socket/red tassel/full lower ferrule, empty left hand viewer-right near belt; exact front3q camera/volume/material/soft daylight
- 参考 SHA-256：`53291fe8b3a49a31d49c4771a4347318b173aa89edd49069eba10ee8dabcb717`
- 实际原生回执：`E:\work\lingfu-duiyi-art\records\continuation-20261127\guanyu-hurt-native-frame-03-imagegen-receipt.json`
- 参考拼图：未使用。

### hurt 成图 4 · recover

- 原生成图：`E:\work\lingfu-duiyi-art\animations\classic-sanguo-guanyu\front3q\hurt\source\frame-04-v1.png`
- 对应交付帧：`E:\work\lingfu-duiyi-art\delivery\animations\classic-sanguo-guanyu\front3q\hurt\frames\frame-03.png`
- 实际参考图：`E:\work\lingfu-duiyi-art\classic-expansion-20261129\guanyu-master-v1\source.png`
- 用途：PRIMARY accepted native GuanYu Daoist Q identity: red face/brown almond eyes/slanted brows, long black moustache/beard, green cloth cap and gold-jade front with right-flowing tails, green ivory gold cloud robe/trousers/white-toe boots, anatomical right hand viewer-left one upright green-shaft guandao with green silver crescent blade/gold dragon socket/red tassel/full lower ferrule, empty left hand viewer-right near belt; exact front3q camera/volume/material/soft daylight
- 参考 SHA-256：`53291fe8b3a49a31d49c4771a4347318b173aa89edd49069eba10ee8dabcb717`
- 实际原生回执：`E:\work\lingfu-duiyi-art\records\continuation-20261127\guanyu-hurt-native-frame-04-imagegen-receipt.json`
- 参考拼图：未使用。

hurt 的 atlas、四个明暗/大小 GIF、512/128 明暗联系表均由上述 4 张对应交付帧合成，不增加图像生成输入。每个派生图的来源和 SHA 保存在同路径 `.processing.json`。
