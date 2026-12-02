# 关羽攻击／退场阶段接续

范围仅为灵符对弈关羽front3q的attack与exit。原classic母包和其他角色未修改；本分工不执行Git、不更新共享验收索引。

- Attack：6张独立1254RGBA原生图，640ms，100/140/70/90/100/140ms；hit@240ms。
- Exit：6张独立1254RGBA原生图，560ms，80/80/80/80/80/160ms；custom:leave@400ms。
- 每次生成前实际tools.view_image打开 `E:\work\lingfu-duiyi-art\classic-expansion-20261129\guanyu-master-v1\source.png`，并作为唯一绝对路径referenced_image_paths传入内置imagegen。用途为已验收关羽道家Q版身份、红脸长须、绿巾、玉白金袍、青龙偃月刀、画法材质和镜头尺度。无参考拼图，模型/质量未披露。
- 本轮保留attack01既有成功源，新增attack02—06及exit01—06共11源；每次返回同exec立即保存原图、工具回执和generation。成功源没有重生或覆盖。
- attack02 call01继续保留prepared_not_success，原结果从未确认；call02为本轮success。旧call01不作为生成成功证据。capture仅支持frame、prepare、attempt1..2、receipt-json，没有额外输出版本参数。
- Attack02顶部9px、03左侧4px原生可见边；1:1刀尖/弧刃crop已实际view，alpha>8轮廓完整，四个原生外边计数均0。记录thin margin与faint alpha<=8残留，没有证据认定真实画布裁切，不应伪称已修复裁切。
- Attack01底部18px也未达到提示词20px留边要求，保留警告。攻击靴底轮廓、站幅、长刀视长变化和退场frame05较窄身体体积仍需整段原速审核。
- 输出只统一alpha<=8清理加45px透明边，1344固定画布，sourceScale=1；原native保持不动。关羽自身逻辑根native[612,1225]→[657,1270]，不以刀杆末端作脚点，不逐帧平移/缩放/旋转/镜像/脚点吸附。

候选包：

- `E:\work\lingfu-duiyi-art\delivery\animations\classic-sanguo-guanyu\front3q\attack\animation.json`
- `E:\work\lingfu-duiyi-art\delivery\animations\classic-sanguo-guanyu\front3q\exit\animation.json`
- 两包均含6帧PNG、4080×2720atlas/map、timing/events、512/128明暗底原速GIF、联系表和单次HTML播放器。GIF为预览循环，动作本身loop=false。

逐图参考清单：

- `E:\work\lingfu-duiyi-art\records\continuation-20261127\guanyu-attack-reference-list.md`
- `E:\work\lingfu-duiyi-art\records\continuation-20261127\guanyu-exit-reference-list.md`

验收状态均为candidate_pending_user_review，userReviewConfirmed=false、Unity=not_started、releaseReady=false。技术像素/哈希/时序检查不代表用户整段验收；custom:leave的实际移除由运行时处理，本包没有做Unity验证。由root按现有Git分工精确暂存owned清单，回报提交与Push；本分工未操作Git或声称远端已备份。
