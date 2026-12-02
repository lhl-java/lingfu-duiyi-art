# 诸葛亮出场候选接续

只新增classic-sanguo-zhugeliang的enter文件，冻结的idle/hurt、共有根点、原classic180和其他演员未修改；没有Git或共享索引操作。

- 六张独立真实原生1254RGBA，80/80/80/120/100/100ms，共560ms，loop=false；custom:reveal@240ms、第四帧开始。
- 每张生成前重新实际tools.view_image打开已验收原生母图，并将该绝对路径作为唯一referenced_image_paths传入内置imagegen。每次同exec立即保存source、generation及工具receipt，再展示；成功源未重生/覆盖，未使用API/付费CLI/CUA。
- 实际参考图：`E:\work\lingfu-duiyi-art\classic-expansion-20261129\zhugeliang-master-v1\source.png`，SHA256 `b8bc999cdce593c2c233d06af069e8efa92e87adb672a703e9fea995da417052`。用途：儒雅白净面貌、短八字须和尖短颏须、蓝纶巾冠带、浅蓝/象牙宽袖长袍、玉金饰、完整白蓝羽扇及短柄、画面左解剖右手持扇/画面右左手为空、金边鞋、画法材质与镜头尺度。没有参考拼图，模型/质量未披露。
- 继续使用共有冻结根 `E:\work\lingfu-duiyi-art\records\continuation-20261127\zhugeliang-registration-plan.json`，SHA256 `ca1a812396c3476e8e8bda985401afd19195897ba7c476e3b78989614099ec66`；独立native鞋底根[586,1216]→45pad后[631,1261]。未修改根点，根metadata不移动/吸附任何帧。
- 交付只统一alpha<=8清理并加45px透明边至1344，sourceScale=1；没有逐帧fit/平移/缩放/旋转/镜像或复制倒放。

实际nativecontact及1:1鞋底网格已打开，封包512/128明暗底联系表也已实际view。帽冠/羽扇/衣袍/两鞋完整，未见真实画布裁切。保留以下审核偏差，不能标成完全满足原提示词：

- 第1帧原生顶部alpha>8安全边22px，比要求24px少2px；其余五帧符合24px。透明留边没有用作补修原生边距。
- 第2帧实际抬画面左鞋，原提示词预设抬画面右鞋约8px；实测画面左鞋底1216→1178，为38px轮廓抬升。持扇左右未交换，未脚本镜像纠正；原速轻步幅度与连贯性待审核。
- 第3帧微张嘴，扇面与第4—6帧角度/可见体积变化需要整段原速检查。
- 第5帧原始低透明度残留较多；alpha<=8统一清理后的明暗联系表未见外部雾晕。原图未改，色彩编码无ICC/sRGB验证。

候选目录：`E:\work\lingfu-duiyi-art\delivery\animations\classic-sanguo-zhugeliang\front3q\enter\animation.json`。含6帧1344PNG、4080×2720的3×2atlas/map、timing/events、512/128明暗底原速GIF、联系表和单次HTML播放器。GIF为审核重复预览，动作loop仍为false。

逐图实际参考清单：`E:\work\lingfu-duiyi-art\records\continuation-20261127\zhugeliang-enter-reference-list.md`。

QA：`E:\work\lingfu-duiyi-art\qa\continuation-20261127\zhugeliang-enter-candidate.json`；封包核验：`E:\work\lingfu-duiyi-art\qa\continuation-20261127\zhugeliang-enter-final-verification.json`。像素/来源/时序检查通过，24px原生边距存在上列1项例外，不能将技术通过误写为全部美术要求通过。

状态candidate_pending_user_review、userReviewConfirmed=false、Unity=not_started、releaseReady=false。由root依独立owned清单保存提交和Push；本分工未操作Git、不声称远端已核验。
