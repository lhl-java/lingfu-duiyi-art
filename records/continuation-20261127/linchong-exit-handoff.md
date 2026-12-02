# 林冲退场六帧候选接续

完整包 `delivery/animations/classic-shuihu-linchong/front3q/exit/animation.json`，审核入口同目录 `previews/index.html`。六帧80/80/80/80/80/160ms，总560ms，leave400ms，非循环；完整不透明角色末帧留给运行时离场，不是缩放淡出。1254原生RGBA，统一alpha≤8清理后45px透明补到1344，scale1；4080×2720无trim无旋转图集、切片、四原速GIF、明暗512/128联系表齐。

实际新图7张（六次原生独立绘制＋一次帧5精准修直枪杆），runtime选择6张。源05-v1可见弯杆完整保留，05-v2单次edit后被新 `linchong-exit-runtime-plan-v2.json` 选用；初始 `linchong-exit-native-plan.json` 和所有源捕获hash保持。其他五帧generation绑定原birthplan，修图绑定独立runtime计划，不改源捕获计划迎合后续选帧。

逐图参考图完整记录在 `linchong-exit-reference-list.md/json`。每次实际tools.view_image打开并实际传入 `E:\work\lingfu-duiyi-art\classic-expansion-20261129\linchong-master-v1\source.png` 为PRIMARY，沿用已验收林冲脸、短须、绿武巾、青绿象牙金云纹服饰、右手画面左持一把完整绿杆银枪、空左手画面右与道家Q版高清软手绘材质。帧5修图额外实际打开并传入 `E:\work\lingfu-duiyi-art\animations\classic-shuihu-linchong\front3q\exit\source\frame-05-v1.png` 为EDIT TARGET，只修可见弯杆。没有参考拼图或其他角色。内置宿主image_gen，实际model/quality未披露null，未用API Key。

实际看过原生明暗contact、1:1靴底grid以及交付512/128明暗contact；没有GUI原速观看。尚未验收／待用户审核，Unity未开始，releaseReady=false。

WARN完整见 `qa/continuation-20261127/linchong-exit-candidate.json`：帧3实际抬画面左靴52px（sole1141 vs母1193），提示请求右靴10px；该帧空手回腰而非下胸；帧3/4/5/6枪尖top16/16/23/20px低于24但完整无外缘接触；帧5直枪edit握点随杆向画面左移约35–40px，未完全保留提示握点；帧5低alpha残余83973px统一阈值清理，原生RGB/PNG不改；末帧抬下巴姿态与原速连续性待审；全部无ICC/sRGB色标，Unity图集过滤/压缩和leave事件待验证。末帧靴sole1196/1198及轮廓代理462/767.5与母1193/1195、463/768接近，且与相邻帧无大幅内跳；轮廓代理不是整体平移判据，没有据此移动艺术。

技术验证 `qa/continuation-20261127/linchong-exit-final-verification.json` 覆盖源/提示词/参考/各捕获plan与receipt哈希、六独立源、固定清理补边像素、atlas切片、四GIF真实帧数/时长及HTML静态链接，不代替用户原速审核。

工作者仅拥有本动作文件和专属制作脚本，详见 `linchong-exit-owned-files.json`；无Git/index/HEAD/共享注册/全局清单更改。入场、攻击、退场已交齐后停止新生成，交主窗口统一阶段commit/push。
