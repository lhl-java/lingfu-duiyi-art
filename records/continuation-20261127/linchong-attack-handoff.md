# 林冲攻击候选六帧接续

完整包 `delivery/animations/classic-shuihu-linchong/front3q/attack/animation.json`，审核入口同目录 `previews/index.html`；逐成图实际参考路径与用途见 `linchong-attack-reference-list.md/json`。六个runtime姿势，原生1254RGBA，45px透明补至1344、scale1。时序100/140/70/90/100/140ms，总640ms，hit240ms，非循环动作；预览GIF重复便于审核。

实际新绘7张（六次原生姿势生成＋针对帧5弯枪杆的一次精准编辑），runtime选6张。保留所有7张源和generation/receipt，保留原始 `linchong-attack-native-plan.json` 及各源捕获hash；新 `linchong-attack-runtime-plan-v2.json` 只选择frame05-v2替换frame05-v1。其余5帧generation仍绑定原birthplan，不能用runtime计划哈希改写源捕获记录。

参考图：每次实际 tools.view_image 打开并传入 `E:\work\lingfu-duiyi-art\classic-expansion-20261129\linchong-master-v1\source.png` 作为PRIMARY，锁定林冲身份、右手画面左持完整绿杆银枪、空左手画面右、道家Q版青绿象牙金玉材质。精准编辑额外实际打开并传入 `E:\work\lingfu-duiyi-art\animations\classic-shuihu-linchong\front3q\attack\source\frame-05-v1.png` 作EDIT TARGET，仅修可见弯杆。无拼图，无其他角色输入。宿主模型/质量未披露null，未使用API Key。

已实看原生明暗联系表、1:1靴底网格及交付512/128明暗contact。实际枪杆连续直线、双手持侧正确，全身长枪完整；原速视觉审核未进行（不使用GUI），用户尚未验收，Unity未开始，releaseReady=false。

WARN完整见 `qa/continuation-20261127/linchong-attack-candidate.json`：帧2枪更横斜、帧3上刺/帧4更横向跟随的角度及hit240ms节奏待原速审核；帧1..4站姿更宽，固定母图靴ROI在宽站姿覆盖部分脚掌（帧3右脚尖出x850），代理不能等于脚中心或整体平移；帧1完整枪尖top13px低于24；帧3alpha1..8残余66083px统一阈值清理；所有源无色彩标记；Unity导入/事件待验证。帧5精准编辑链保留，末帧双靴回原站位附近，无突然大幅内跳。

打包技术检查覆盖原图/提示词/捕获plan/参考/receipt哈希、六独立源、统一alpha≤8及45px补边像素一致、4080×2720无trim旋转图集切片、四GIF真实帧数/时长与HTML静态链接；不代替视觉验收。

仅本动作及专属制作脚本列入 `linchong-attack-owned-files.json`，交主窗口统一Git保存和push；本工作者未操作Git或总表。
