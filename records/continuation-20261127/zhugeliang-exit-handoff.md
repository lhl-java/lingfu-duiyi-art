# 诸葛亮退场候选接续

本批仅新增classic-sanguo-zhugeliang的exit文件；冻结母图、共有根点、idle/hurt/enter、同事attack、原classic180和其他演员保持不动。未操作Git或共享索引。

- 6张真实独立1254RGBA原生图，80/80/80/80/80/160ms，共560ms，loop=false；custom:leave@400ms，第6帧开始。
- 每次生成前实际tools.view_image重新打开已验收原生母图，并真实将同一绝对路径作为唯一referenced_image_paths传入内置imagegen。每次返回同exec立即保存source、generation、工具receipt后再展示；成功源未重生/覆盖，不用API/付费CLI/CUA。
- 实际参考图：`E:\work\lingfu-duiyi-art\classic-expansion-20261129\zhugeliang-master-v1\source.png`，SHA256 `b8bc999cdce593c2c233d06af069e8efa92e87adb672a703e9fea995da417052`。用途：儒雅白净面貌、短八字须/尖短颏须、蓝纶巾冠带、浅蓝象牙宽袖长袍、玉金饰与象牙穗、完整白蓝羽扇/短柄、画面左解剖右手持扇与画面右空左手、金边鞋、材质画法及镜头尺度。没有参考拼图，宿主模型/质量未披露。
- 共有注册：`E:\work\lingfu-duiyi-art\records\continuation-20261127\zhugeliang-registration-plan.json`，SHA256 `ca1a812396c3476e8e8bda985401afd19195897ba7c476e3b78989614099ec66`，完全未变；native鞋底根[586,1216]→45pad后[631,1261]。衣摆不作接地线，根metadata不移动/吸附任何帧。
- 只统一alpha<=8清理并每边45px透明pad成1344，sourceScale=1；无fit、逐帧平移/缩放/旋转/镜像、姿势复制或倒放。

实际打开了native明暗联系表与1:1鞋底网格、封包512/128明暗联系表。6帧羽扇/冠/袍/鞋完整、可见alpha>8安全边均>=24px，最小34px；清理后未观察到灰底、雾晕、地影或外部FX。动作形成点头、准备、轻微重心变化、空左手挥别、收手、稳定收势。

收势与末帧两鞋支持中心接近，未见突然收脚再展开：第5帧左425/sole1215、右748.5/sole1216；第6帧左425.5/sole1217、右747.5/sole1217，鞋距323.5→322px，母图323px。第3帧右鞋底部轮廓代理766.5相对母图747.5变化较大，头/扇/衣袍体积与这个轻微重心变化仍需原速人工审核，代理变化不等于整脚平移结论；没有脚本吸附修正。

候选包：`E:\work\lingfu-duiyi-art\delivery\animations\classic-sanguo-zhugeliang\front3q\exit\animation.json`，含6帧1344PNG、4080×2720的3×2atlas/map、timing/events、512/128明暗原速GIF、联系表和单次HTML播放器。GIF重复仅便于预览，动作loop=false。

逐图实际参考清单：`E:\work\lingfu-duiyi-art\records\continuation-20261127\zhugeliang-exit-reference-list.md`。

QA与独立核验：

- `E:\work\lingfu-duiyi-art\qa\continuation-20261127\zhugeliang-exit-candidate.json`
- `E:\work\lingfu-duiyi-art\qa\continuation-20261127\zhugeliang-exit-final-verification.json`

状态candidate_pending_user_review、userReviewConfirmed=false、Unity=not_started、releaseReady=false。最终帧仍正常完整绘制，leave@400为运行时移除元数据；没有Unity事件/移除/压缩过滤验证。原生色彩编码无ICC/sRGB验证。由root按独立owned清单保存提交/Push，本分工未操作Git、不声称远端已核验。
