# 林冲入场六帧候选接续

完整包：`delivery/animations/classic-shuihu-linchong/front3q/enter/animation.json`；审核页：同目录 `previews/index.html`。六张独立真实宿主 image_gen 原生1254×1254 RGBA；统一alpha≤8清理并四周各45px透明补到1344，scale1，无逐帧平移/裁切/fit/镜像。图集4080×2720、3×2，无旋转trim；六帧时长80/80/80/120/100/100ms，总560ms，reveal240ms。

参考图：每帧均在调用前实际 tools.view_image 打开 `E:\work\lingfu-duiyi-art\classic-expansion-20261129\linchong-master-v1\source.png`，并把该绝对路径作为唯一实际图像输入，锁定林冲身份、完整绿杆银枪、右手画面左持枪、空左手画面右、青绿象牙金服饰和软手绘道家Q版材质。没有拼图或其他角色输入。逐成图源/交付/提示词/参考绝对路径与用途见 `linchong-enter-reference-list.md/json`。实际模型/质量未披露，记录null，未使用API Key。

已实看原生明暗contact、1:1靴底网格及交付512/128明暗contact。未实际观看原速整段；GIF四份已技术核对真实帧数/时长，HTML可以单轮播放。尚未验收／待用户审核，Unity未开始，releaseReady=false，不计整款终版。

实际WARN完整见 `qa/continuation-20261127/linchong-enter-candidate.json`：小步实际抬画面左靴，sole1125比母1193高68px，提示请求右靴10px；帧2..6顶余量16/16/15/18/21px低于24，枪尖完整且无alpha>8外缘接触；帧3微张嘴、帧5收枪/身披风变窄与帧6展开的连续性待原速审核；全部源无ICC/sRGB标记；Unity图集过滤/压缩和事件待验证。末帧双靴实际形态已实看，左右sole1200/1197与母1193/1195，代理437.5/771与母463/768；代理只描述底部轮廓，不等于整体平移，也未据此移动任何图。

技术验证：`qa/continuation-20261127/linchong-enter-final-verification.json` 核对原图、提示词、birth-plan、参考与receipt哈希，六张独立源、统一补边像素、atlas切片、4份GIF时间与HTML静态链接。源birth-plan保持不可变。

本工作者不操作Git/index/HEAD/全局总表；此套拥有文件在 `linchong-enter-owned-files.json`，交主窗口统一阶段保存与push。
