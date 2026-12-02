# 诸葛亮羽扇攻击6帧候选交接

项目 `E:\work\lingfu-duiyi-art`。只新增classic-sanguo-zhugeliang的ATTACK6文件；未触Git/Push、全局库存/动作契约、原classic180文件、旧角色或诸葛亮idle/hurt/enter。根窗口负责阶段保存和私有远端Push。本组不是整款美术终版完成。

## 已落盘

6次真正内置image_gen独立1254RGBA，100/140/70/90/100/140ms，共640ms，loop:false，hit240ms为第3帧开始。每次生成前实际view已验收本人native母图，并真实传入唯一绝对referenced_image_paths；返回同exec保存native+generation+receipt后才generatedImage。第5帧调用曾yield后继续等待同一调用完成，没有重试/重生。actualModel/Quality宿主未披露，记null。

输出全幅1344帧、4080×2720的3×2图集/切片与Unity坐标、animation/timing/events、512/128明暗原速GIF、单次HTML播放器、512/128联系表、native明暗联系表/1:1鞋grid、观察/QA/完整WARN及逐帧参考。没有API/密钥/CLI生图/视频/GUI/CUA，没有脚本绘画替代或副本充帧。

入口：`E:\work\lingfu-duiyi-art\delivery\animations\classic-sanguo-zhugeliang\front3q\attack\previews\index.html`。
Manifest：`E:\work\lingfu-duiyi-art\delivery\animations\classic-sanguo-zhugeliang\front3q\attack\animation.json`。
待审项：`E:\work\lingfu-duiyi-art\records\continuation-20261127\review-zhugeliang-attack-items.json`。

## 参考图与身份

六帧每次唯一真实图像输入：`E:\work\lingfu-duiyi-art\classic-expansion-20261129\zhugeliang-master-v1\source.png`，SHA256 `b8bc999cdce593c2c233d06af069e8efa92e87adb672a703e9fea995da417052`。

用途：本人已验收原创道家Q大头短身、温白面大棕眼细眉、短八字须/短尖颏须、蓝纶巾金云玉额及双飘带、浅蓝象牙白青玉金边长袍/玉扣白流苏、独立蓝云鞋；解剖右手=画面左单把蓝白层羽扇，玉金扇座/棕金扇柄完整，画面右左手为空；继承项目柔和画法、镜头、原生体量和春节配色。没有其他角色、动作候选或参考拼图作输入。

按六张成图逐张列出实际源图/交付帧/参考绝对路径与用途、输入和输出SHA、提示词与回执：`E:\work\lingfu-duiyi-art\records\continuation-20261127\zhugeliang-attack-reference-list.md`及同名JSON。

正式母图 `E:\work\lingfu-duiyi-art\classic-expansion-20261129\zhugeliang-master-v1\master.png`及 `E:\work\lingfu-duiyi-art\qa\continuation-20261127\zhugeliang-master-shoe-grid.png` 也实际view作身份/根点核对，未附入生成。

## 根点及处理

只读沿用 `E:\work\lingfu-duiyi-art\records\continuation-20261127\zhugeliang-registration-plan.json`，SHA `ca1a812396c3476e8e8bda985401afd19195897ba7c476e3b78989614099ec66`。本人两鞋bottom7px支撑424.5/747.5、sole1216/1214；中央衣摆1172不是地面。native根[586,1216]→45padding后[631,1261]，无复制张飞根点或修改共享注册。

保留原始native字节。交付仅统一alpha≤8清零且所有nativeRGB保持原值，再加45px零RGBA边至1344；无放大、perframefit、平移、旋转、镜像、warp、复制、裁切或倒放。图集切片逐像素一致，6个原生像素哈希/cache返回路径独立，成功回执/实际prompt/输入SHA完整。宿主缓存是历史位置，克隆验证以已保存源图与成功回执为准，不要求缓存仍存在。

## 验证和审核边界

已实际打开accepted native/formal母图、本人shoegrid、六帧native明暗联系表/1:1鞋grid，以及导出512/128明暗联系表。扇、冠、衣鞋完整，右手屏左单羽扇与空左手归属保持；无雾、粒子、光底、新道具或不透明背景。六姿势读为准备、收肘蓄势、伸臂轻挥、低扇跟随、胸侧回收、归位。GIF实际帧数/大小/整数时长/loop、独立timing/events和HTML静态引用检查完成；未声称原速播放/浏览器/GUI/Unity已运行。

第3帧羽扇完整且未触边，但native左边距19px，比24px目标少5px，已保留`native_visible_margin_below_requested24`审核警告，不称实际裁切、不通过缩放或脚本挪动隐藏。整组静态复核也未见类似旧张飞exit05的明显孤立大收脚后复位，按原6帧成候选，没有追加纠错或只为内部数字反复生图。

左鞋代理383.5/405.5/417.5/422/425.5/421.5；右803/744/792.5/743/745.5/751.5。左sole1212/1217/1218/1218/1216/1219；右1212/1218/1217/1217/1216/1219。第1帧准备站幅较宽、第3帧伸臂挥扇，鞋proxy只是轮廓观察，不是全脚位移结论；没有宣称完全贴合母图靴位或实速稳定。头脸/冠袍体量、扇羽/扇座/握持、金纹/流苏与相位节奏仍待整段审核。

完整18条WARN原文id/value/threshold/files：`E:\work\lingfu-duiyi-art\records\continuation-20261127\zhugeliang-attack-warnings.md`。包括上述薄边、鞋/站幅/体量连续性、源PNG无ICC/sRGB、低alpha边缘噪点、图集无挤出的运行时过滤等。不能报告全部通过。

**candidate_pending_user_review，releaseReady:false，明确releaseBlockerCount:0但有18条WARN；userReviewConfirmed:false、Unity:not_started、新增用户验收动作0。**

终检：`E:\work\lingfu-duiyi-art\qa\continuation-20261127\zhugeliang-attack-final-verification.json`。此前idle/hurt owned文件逐项哈希核实未变，shared root冻结；enter组没有修改。

## 精确保存范围

暂存仅 `E:\work\lingfu-duiyi-art\records\continuation-20261127\zhugeliang-attack-owned-files.json` 的files，加该owned自身；dependencies为既有只读母图/注册/契约/字体，不扩张本批暂存。本组没有运行任何Git命令、没有提交或Push，交主窗口按既定分工保存候选。
