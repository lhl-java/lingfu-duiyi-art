# 苏小铃 · 胜利6帧候选 · 实际参考图

本轮使用内置 `image_gen.imagegen`，6次成功调用，无网络重试。每次调用前实际打开全部本次输入，再用 referenced_image_paths 提交。模型/质量未由工具披露，均记 null。未使用拼图、视频或CLI。

整套状态：candidate_pending_user_review；技术打包完成，未获用户动作验收，Unity未验证。

原生1254×1254 RGBA源图不修改；交付仅统一清理 alpha≤8 后加(45,45)透明补边至1344×1344，无逐帧fit/scale、平移或脚底吸附。

逐帧时长120/140/160/180/180/180ms，共960ms；custom:victory_pose@640ms。

## 成图1 · realize

- 成图源文件：`E:\work\lingfu-duiyi-art\animations\hero-02\front3q\victory\source\frame-01-v2.png`
- 提示词：`E:\work\lingfu-duiyi-art\prompts\continuation-20261127\hero-02-victory\frame-01-realize-v2.txt`
- 参考图：
  - `E:\work\lingfu-duiyi-art\art\characters\hero-02-master-v1.png` — 已验收苏小铃原生母图；锁定道家Q版脸部、体型、配色、双黄符与原生持侧；实际输入序号1。
- 参考拼图：无。

## 成图2 · smile

- 成图源文件：`E:\work\lingfu-duiyi-art\animations\hero-02\front3q\victory\source\frame-02-v2.png`
- 提示词：`E:\work\lingfu-duiyi-art\prompts\continuation-20261127\hero-02-victory\frame-02-smile-v2.txt`
- 参考图：
  - `E:\work\lingfu-duiyi-art\art\characters\hero-02-master-v1.png` — 已验收苏小铃原生母图；锁定道家Q版脸部、体型、配色、双黄符与原生持侧；实际输入序号1。
  - `E:\work\lingfu-duiyi-art\animations\hero-02\front3q\victory\source\frame-01-v2.png` — 本次胜利第1帧候选；仅约束镜头、角色实际尺寸、画布位置和服饰连续性，不继承姿势；实际输入序号2。
- 参考拼图：无。

## 成图3 · lift

- 成图源文件：`E:\work\lingfu-duiyi-art\animations\hero-02\front3q\victory\source\frame-03-v2.png`
- 提示词：`E:\work\lingfu-duiyi-art\prompts\continuation-20261127\hero-02-victory\frame-03-lift-v2.txt`
- 参考图：
  - `E:\work\lingfu-duiyi-art\art\characters\hero-02-master-v1.png` — 已验收苏小铃原生母图；锁定道家Q版脸部、体型、配色、双黄符与原生持侧；实际输入序号1。
  - `E:\work\lingfu-duiyi-art\animations\hero-02\front3q\victory\source\frame-01-v2.png` — 本次胜利第1帧候选；仅约束镜头、角色实际尺寸、画布位置和服饰连续性，不继承姿势；实际输入序号2。
- 参考拼图：无。

## 成图4 · cheer

- 成图源文件：`E:\work\lingfu-duiyi-art\animations\hero-02\front3q\victory\source\frame-04-v2.png`
- 提示词：`E:\work\lingfu-duiyi-art\prompts\continuation-20261127\hero-02-victory\frame-04-cheer-v2.txt`
- 参考图：
  - `E:\work\lingfu-duiyi-art\art\characters\hero-02-master-v1.png` — 已验收苏小铃原生母图；锁定道家Q版脸部、体型、配色、双黄符与原生持侧；实际输入序号1。
  - `E:\work\lingfu-duiyi-art\animations\hero-02\front3q\victory\source\frame-01-v2.png` — 本次胜利第1帧候选；仅约束镜头、角色实际尺寸、画布位置和服饰连续性，不继承姿势；实际输入序号2。
- 参考拼图：无。

## 成图5 · salute

- 成图源文件：`E:\work\lingfu-duiyi-art\animations\hero-02\front3q\victory\source\frame-05-v2.png`
- 提示词：`E:\work\lingfu-duiyi-art\prompts\continuation-20261127\hero-02-victory\frame-05-salute-v2.txt`
- 参考图：
  - `E:\work\lingfu-duiyi-art\art\characters\hero-02-master-v1.png` — 已验收苏小铃原生母图；锁定道家Q版脸部、体型、配色、双黄符与原生持侧；实际输入序号1。
  - `E:\work\lingfu-duiyi-art\animations\hero-02\front3q\victory\source\frame-01-v2.png` — 本次胜利第1帧候选；仅约束镜头、角色实际尺寸、画布位置和服饰连续性，不继承姿势；实际输入序号2。
- 参考拼图：无。

## 成图6 · happy_hold

- 成图源文件：`E:\work\lingfu-duiyi-art\animations\hero-02\front3q\victory\source\frame-06-v2.png`
- 提示词：`E:\work\lingfu-duiyi-art\prompts\continuation-20261127\hero-02-victory\frame-06-happy_hold-v2.txt`
- 参考图：
  - `E:\work\lingfu-duiyi-art\art\characters\hero-02-master-v1.png` — 已验收苏小铃原生母图；锁定道家Q版脸部、体型、配色、双黄符与原生持侧；实际输入序号1。
  - `E:\work\lingfu-duiyi-art\animations\hero-02\front3q\victory\source\frame-01-v2.png` — 本次胜利第1帧候选；仅约束镜头、角色实际尺寸、画布位置和服饰连续性，不继承姿势；实际输入序号2。
- 参考拼图：无。

## 接续与风险

六帧原生源图和生成凭证齐全，整套只待用户审核。第3/4帧脚位移、少量头身和受光差异保留为警告；没有通过逐帧变换隐藏。明暗512/128 GIF、停止于末帧的HTML播放器、图集/切图映射、QA、root观察及原始链路均已落盘。
