# 诸葛亮待机／受击阶段接续

本批仅制作灵符对弈classic-sanguo-zhugeliang的idle与hurt；原classic180文件、其他演员、冻结关羽包保持不动。不执行Git或共享索引刷新。

- 待机：4张独立1254RGBA原生图，500/420/180/500ms，共1600ms，loop=true，无事件。呼吸持扇、吸气、双眼眨眼、呼气回环。
- 受击：4张独立1254RGBA原生图，70/90/100/140ms，共400ms，loop=false；custom:recoil@160ms、第三帧开始。惊讶、轻微后挫、缓和、恢复，无伤口或外部特效。
- 八次均在实际tools.view_image重新打开已验收诸葛亮原生母图后，将同一绝对路径作为唯一referenced_image_paths传给内置imagegen。每次返回同exec立即保存原图、generation和receipt，再展示。八张均真实独立返回，未复制姿势、未重生成功源、未使用API/CLI/CUA。
- 母图：`E:\work\lingfu-duiyi-art\classic-expansion-20261129\zhugeliang-master-v1\source.png`，SHA256 `b8bc999cdce593c2c233d06af069e8efa92e87adb672a703e9fea995da417052`。用途为儒雅白净面貌、短八字须/尖短颏须、蓝纶巾、象牙浅蓝长袍、玉金饰、解剖右手=画面左持完整羽扇、画面右左手为空、画法材质及镜头尺度；没有参考拼图。
- 正式已验收静态母图：`E:\work\lingfu-duiyi-art\classic-expansion-20261129\zhugeliang-master-v1\master.png`，SHA256 `ce107268f063d8761b7f3a291548f53cbf54b310de61ccab5d77fb1a3edd34f4`。

独立冻结根点：`E:\work\lingfu-duiyi-art\records\continuation-20261127\zhugeliang-registration-plan.json`，SHA256 `ca1a812396c3476e8e8bda985401afd19195897ba7c476e3b78989614099ec66`。已实际打开原生、正式母图、1:1下摆/鞋底crop和鞋网格；两只蓝色金边鞋明确露于长袍下方，左鞋bottom7px支持中心424.5、sole1216，右鞋747.5、sole1214，中央象牙衣摆更高y1172。取独立native根[586,1216]，加45px边后[631,1261]；不同透视鞋底不强制齐平。此根可供同角色后续动作沿用，不能复制其他演员根。

输出只统一清理alpha<=8并加45px透明边至1344，sourceScale=1。没有逐帧平移/缩放/旋转/镜像/脚吸附。8帧alpha>8真实可见边均>=24px，最小29px；完整羽扇/冠带/宽袖/长袍/两鞋已在native和512/128联系表实际查看。

两套候选目录均包含4帧PNG、2720×2720的2×2atlas/map、timing/events、512/128明暗底原速GIF、明暗联系表及单次HTML播放器：

- `E:\work\lingfu-duiyi-art\delivery\animations\classic-sanguo-zhugeliang\front3q\idle\animation.json`
- `E:\work\lingfu-duiyi-art\delivery\animations\classic-sanguo-zhugeliang\front3q\hurt\animation.json`

逐图实际参考清单：

- `E:\work\lingfu-duiyi-art\records\continuation-20261127\zhugeliang-idle-reference-list.md`
- `E:\work\lingfu-duiyi-art\records\continuation-20261127\zhugeliang-hurt-reference-list.md`

两包均candidate_pending_user_review、userReviewConfirmed=false、Unity=not_started、releaseReady=false。技术像素/哈希/时序检查不能替代用户整段原速审核；待机扇/冠带回环、受击面貌/扇面体积和鞋底轮廓仍需人工审核。原图无声明ICC/sRGB，色彩编码未验证。由root按独立owned清单精确暂存/提交/Push，本分工未操作Git，不声称已远端备份。
