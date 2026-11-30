# 青竹剑客 · 普通攻击6帧候选 · 实际参考图

本轮使用内置 `image_gen.imagegen`，6次真实成功调用，0次失败、0次网络重试；每张原生图返回后在同一exec内先复制PNG并保存generation/reference/receipt，再展示。工具未披露实际模型和质量，均记录 null。未使用视频、付费API、CLI、密钥、GUI或三国志11等现代游戏资源。

本次每张成图均实际打开并以referenced_image_paths提交3张同角色已验收图：原生母图、待机第1帧、受击归位第4帧。前者为身份与持械权威，后两者为同角色机位、体积、服饰与普通银剑材质连续性。未使用参考拼图。

状态：candidate_pending_user_review；完整动作候选包已完成，用户视觉验收与Unity验证尚未完成。

真实合同为6帧/640ms/hit@240ms；本包逐帧100/140/70/90/100/140ms，单次动作。源图原生1254×1254 RGBA，交付仅统一alpha≤8清理并加(45,45)透明补边至1344×1344，无逐帧fit/scale、平移或脚底吸附。

## 成图1 · prepare

- 成图源文件：`E:\work\lingfu-duiyi-art\animations\collectible-f01-minion-02\front3q\attack\source\frame-01-v1.png`
- 提示词：`E:\work\lingfu-duiyi-art\prompts\continuation-20261127\qingzhu-attack\frame-01-prepare-v1.txt`
- 实际参考图：
  - `E:\work\lingfu-duiyi-art\art\characters\collectible-f01-minion-02-master-v1.png` — 用户已验收原生母图；身份、道家Q版比例、青绿竹纹玉白金饰服装、双手握剑次序、剑与竹帽的权威；实际输入序号1；SHA256 `5b7ebb92755cebaf6bbe7a7bd38fe6daed5bb1e5c752e0ec069f3f30c94024f0`。
  - `E:\work\lingfu-duiyi-art\animations\collectible-f01-minion-02\front3q\idle\source\frame-01-v1.png` — 用户已验收待机动作的真实第1帧；同角色脸部、全身尺寸、基准站姿和画布机位连续性；实际输入序号2；SHA256 `9f4d490c7bb5d91a4af1a4c8057bfb7741081e45f2686df0b5f0f3e89e19785e`。
  - `E:\work\lingfu-duiyi-art\animations\collectible-f01-minion-02\front3q\hurt\source\frame-04-v1.png` — 用户已验收受击动作的真实归位帧；同角色恢复架势、普通银剑材质与持剑侧连续性；实际输入序号3；SHA256 `0517fb0094219eaefd161dbbaffedcd1fc09c513c25565d7fda001857820f1ee`。
- 参考拼图：无。

## 成图2 · windup

- 成图源文件：`E:\work\lingfu-duiyi-art\animations\collectible-f01-minion-02\front3q\attack\source\frame-02-v1.png`
- 提示词：`E:\work\lingfu-duiyi-art\prompts\continuation-20261127\qingzhu-attack\frame-02-windup-v1.txt`
- 实际参考图：
  - `E:\work\lingfu-duiyi-art\art\characters\collectible-f01-minion-02-master-v1.png` — 用户已验收原生母图；身份、道家Q版比例、青绿竹纹玉白金饰服装、双手握剑次序、剑与竹帽的权威；实际输入序号1；SHA256 `5b7ebb92755cebaf6bbe7a7bd38fe6daed5bb1e5c752e0ec069f3f30c94024f0`。
  - `E:\work\lingfu-duiyi-art\animations\collectible-f01-minion-02\front3q\idle\source\frame-01-v1.png` — 用户已验收待机动作的真实第1帧；同角色脸部、全身尺寸、基准站姿和画布机位连续性；实际输入序号2；SHA256 `9f4d490c7bb5d91a4af1a4c8057bfb7741081e45f2686df0b5f0f3e89e19785e`。
  - `E:\work\lingfu-duiyi-art\animations\collectible-f01-minion-02\front3q\hurt\source\frame-04-v1.png` — 用户已验收受击动作的真实归位帧；同角色恢复架势、普通银剑材质与持剑侧连续性；实际输入序号3；SHA256 `0517fb0094219eaefd161dbbaffedcd1fc09c513c25565d7fda001857820f1ee`。
- 参考拼图：无。

## 成图3 · strike

- 成图源文件：`E:\work\lingfu-duiyi-art\animations\collectible-f01-minion-02\front3q\attack\source\frame-03-v1.png`
- 提示词：`E:\work\lingfu-duiyi-art\prompts\continuation-20261127\qingzhu-attack\frame-03-strike-v1.txt`
- 实际参考图：
  - `E:\work\lingfu-duiyi-art\art\characters\collectible-f01-minion-02-master-v1.png` — 用户已验收原生母图；身份、道家Q版比例、青绿竹纹玉白金饰服装、双手握剑次序、剑与竹帽的权威；实际输入序号1；SHA256 `5b7ebb92755cebaf6bbe7a7bd38fe6daed5bb1e5c752e0ec069f3f30c94024f0`。
  - `E:\work\lingfu-duiyi-art\animations\collectible-f01-minion-02\front3q\idle\source\frame-01-v1.png` — 用户已验收待机动作的真实第1帧；同角色脸部、全身尺寸、基准站姿和画布机位连续性；实际输入序号2；SHA256 `9f4d490c7bb5d91a4af1a4c8057bfb7741081e45f2686df0b5f0f3e89e19785e`。
  - `E:\work\lingfu-duiyi-art\animations\collectible-f01-minion-02\front3q\hurt\source\frame-04-v1.png` — 用户已验收受击动作的真实归位帧；同角色恢复架势、普通银剑材质与持剑侧连续性；实际输入序号3；SHA256 `0517fb0094219eaefd161dbbaffedcd1fc09c513c25565d7fda001857820f1ee`。
- 参考拼图：无。

## 成图4 · followthrough

- 成图源文件：`E:\work\lingfu-duiyi-art\animations\collectible-f01-minion-02\front3q\attack\source\frame-04-v1.png`
- 提示词：`E:\work\lingfu-duiyi-art\prompts\continuation-20261127\qingzhu-attack\frame-04-followthrough-v1.txt`
- 实际参考图：
  - `E:\work\lingfu-duiyi-art\art\characters\collectible-f01-minion-02-master-v1.png` — 用户已验收原生母图；身份、道家Q版比例、青绿竹纹玉白金饰服装、双手握剑次序、剑与竹帽的权威；实际输入序号1；SHA256 `5b7ebb92755cebaf6bbe7a7bd38fe6daed5bb1e5c752e0ec069f3f30c94024f0`。
  - `E:\work\lingfu-duiyi-art\animations\collectible-f01-minion-02\front3q\idle\source\frame-01-v1.png` — 用户已验收待机动作的真实第1帧；同角色脸部、全身尺寸、基准站姿和画布机位连续性；实际输入序号2；SHA256 `9f4d490c7bb5d91a4af1a4c8057bfb7741081e45f2686df0b5f0f3e89e19785e`。
  - `E:\work\lingfu-duiyi-art\animations\collectible-f01-minion-02\front3q\hurt\source\frame-04-v1.png` — 用户已验收受击动作的真实归位帧；同角色恢复架势、普通银剑材质与持剑侧连续性；实际输入序号3；SHA256 `0517fb0094219eaefd161dbbaffedcd1fc09c513c25565d7fda001857820f1ee`。
- 参考拼图：无。

## 成图5 · recover

- 成图源文件：`E:\work\lingfu-duiyi-art\animations\collectible-f01-minion-02\front3q\attack\source\frame-05-v1.png`
- 提示词：`E:\work\lingfu-duiyi-art\prompts\continuation-20261127\qingzhu-attack\frame-05-recover-v1.txt`
- 实际参考图：
  - `E:\work\lingfu-duiyi-art\art\characters\collectible-f01-minion-02-master-v1.png` — 用户已验收原生母图；身份、道家Q版比例、青绿竹纹玉白金饰服装、双手握剑次序、剑与竹帽的权威；实际输入序号1；SHA256 `5b7ebb92755cebaf6bbe7a7bd38fe6daed5bb1e5c752e0ec069f3f30c94024f0`。
  - `E:\work\lingfu-duiyi-art\animations\collectible-f01-minion-02\front3q\idle\source\frame-01-v1.png` — 用户已验收待机动作的真实第1帧；同角色脸部、全身尺寸、基准站姿和画布机位连续性；实际输入序号2；SHA256 `9f4d490c7bb5d91a4af1a4c8057bfb7741081e45f2686df0b5f0f3e89e19785e`。
  - `E:\work\lingfu-duiyi-art\animations\collectible-f01-minion-02\front3q\hurt\source\frame-04-v1.png` — 用户已验收受击动作的真实归位帧；同角色恢复架势、普通银剑材质与持剑侧连续性；实际输入序号3；SHA256 `0517fb0094219eaefd161dbbaffedcd1fc09c513c25565d7fda001857820f1ee`。
- 参考拼图：无。

## 成图6 · return_guard

- 成图源文件：`E:\work\lingfu-duiyi-art\animations\collectible-f01-minion-02\front3q\attack\source\frame-06-v1.png`
- 提示词：`E:\work\lingfu-duiyi-art\prompts\continuation-20261127\qingzhu-attack\frame-06-return_guard-v1.txt`
- 实际参考图：
  - `E:\work\lingfu-duiyi-art\art\characters\collectible-f01-minion-02-master-v1.png` — 用户已验收原生母图；身份、道家Q版比例、青绿竹纹玉白金饰服装、双手握剑次序、剑与竹帽的权威；实际输入序号1；SHA256 `5b7ebb92755cebaf6bbe7a7bd38fe6daed5bb1e5c752e0ec069f3f30c94024f0`。
  - `E:\work\lingfu-duiyi-art\animations\collectible-f01-minion-02\front3q\idle\source\frame-01-v1.png` — 用户已验收待机动作的真实第1帧；同角色脸部、全身尺寸、基准站姿和画布机位连续性；实际输入序号2；SHA256 `9f4d490c7bb5d91a4af1a4c8057bfb7741081e45f2686df0b5f0f3e89e19785e`。
  - `E:\work\lingfu-duiyi-art\animations\collectible-f01-minion-02\front3q\hurt\source\frame-04-v1.png` — 用户已验收受击动作的真实归位帧；同角色恢复架势、普通银剑材质与持剑侧连续性；实际输入序号3；SHA256 `0517fb0094219eaefd161dbbaffedcd1fc09c513c25565d7fda001857820f1ee`。
- 参考拼图：无。

## 接续与可见待审项

6张真实源图/侧录、实际提示词与参考、成功调用回执、图集和切片映射、512/128明暗原速GIF、单次停止于末帧的HTML播放器、脚点/剑尖观察、QA和归属SHA清单均已保存。

脚位和重心变化保留；剑刃投影长度约650—820像素，头部与马尾体积、衣纹/受光及部分握剑手遮挡差异均如实列为待审项。原生可见轮廓最小边距10像素，未达到提示词24像素但没有截断；没有通过缩放/平移掩盖。第4帧原黑底回包看似灰雾，经真实明暗alpha≤8诊断确认干净，仅按全套统一规则清理弱alpha，无额外图像编辑或重画。

仅交付一个完整attack候选给主窗口登记；未修改共享inventory/action-contract/README或其他角色/动作。Git和发布由主窗口统一负责。
