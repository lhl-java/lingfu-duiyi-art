# 张飞六帧入场候选交接

本批实际完成 6 次内置 `image_gen.imagegen` 生图，六张独立原生图与 SHA 绑定回执已落盘；没有使用 OpenAI API Key、槽位或付费 CLI。实际模型、质量档为宿主未披露，记录为 null。没有重新生成成功帧。

动作状态：`candidate_pending_user_review`；新增人工通过动作数 0；`userReviewConfirmed=false`；`unityValidation=not_started`。整款游戏美术未因此标为完成。

- 六帧：gather / step / present / reveal / recover / ready。
- 时长：80 / 80 / 80 / 120 / 100 / 100 ms，总计 560 ms，动作不循环；custom:reveal @240 ms，第四帧起点。
- 原生：1254×1254 RGBA。仅将 alpha≤8 清零，RGB 保持，再统一补45px零RGBA透明边至1344×1344。
- 张飞独立根点：native[661,1187] → output[706,1232]。母图左右靴支持x464/858、sole1187/1180已独立复算；蛇矛尾不作脚点。冻结的同角色registration未改动。
- 图集：4080×2720 RGBA，3×2不裁边排列，外边8px、间隔16px，无extrusion、旋转或缩放。
- GIF为512/128浅深背景四份，使用实际整数帧时长并重复展示；HTML提供一次性560ms PNG播放器。

## 主要文件

- animation：`E:\work\lingfu-duiyi-art\delivery\animations\classic-sanguo-zhangfei\front3q\enter\animation.json`
- atlas / map：`E:\work\lingfu-duiyi-art\delivery\animations\classic-sanguo-zhangfei\front3q\enter\atlas.png`；`E:\work\lingfu-duiyi-art\delivery\animations\classic-sanguo-zhangfei\front3q\enter\atlas.json`
- timing / events：`E:\work\lingfu-duiyi-art\delivery\animations\classic-sanguo-zhangfei\front3q\enter\timing.json`；`E:\work\lingfu-duiyi-art\delivery\animations\classic-sanguo-zhangfei\front3q\enter\events.json`
- 预览入口：`E:\work\lingfu-duiyi-art\delivery\animations\classic-sanguo-zhangfei\front3q\enter\previews\index.html`
- 审核 item：`E:\work\lingfu-duiyi-art\records\continuation-20261127\review-zhangfei-enter-items.json`
- 独立验证：`E:\work\lingfu-duiyi-art\qa\continuation-20261127\zhangfei-enter-final-verification.json`
- owned 清单：`E:\work\lingfu-duiyi-art\records\continuation-20261127\zhangfei-enter-owned-files.json`

## 实际检查及待审核项

已实际 tools.view_image 打开张飞已验收原生/正式母图、已冻结母图靴网格、六帧原生明暗联系表与1:1靴网格、导出的512/128明暗联系表。六张新原生图均在生成后通过generatedImage实际展示；未另行声称逐张view_image打开原生输出。没有GUI/CUA/浏览器/Unity操作，也未声称看过整段实时播放。

独立脚本核对：6张源图/6个cache路径不同，实际提示词/参考图/回执/源SHA一致；每帧RGB原样、alpha清理精确、透明边全零；完整atlas连透明间隙像素一致；4份GIF均六帧且整数时序精确；timing/events与合同一致；HTML静态链接存在；classic原180文件SHA不变。技术错误0。

静态身份保留张飞乌黑高髻须发、卷翘浓须、圆眼、紫金玉象牙袍，右手屏左一把棕杆银色蛇刃丈八蛇矛，左手屏右空拳腰侧。17条警告包含4项整段姿态/体积/手与刚性武器/节奏审核，6项源图无ICC/sRGB标签，6项微弱alpha边缘，1项图集运行时过滤未验。

蓄势帧靴支持比母图低18/24px，小步帧右靴内转并抬高；脸/发髻/胡须、袍边、流苏及蛇矛角度和纹饰存在独立绘制变化。未用逐帧平移、缩放、贴脚或变形隐藏这些差异。原速连续性、亮相力度和ready→idle衔接由用户整段审核，Unity导入/事件/过滤/压缩另验。

本批仅新增zhangfei-enter自有文件；无Git/index/global inventory、其他动作、accepted master或classic原包写入。保存/Push由root专门负责。

## 逐图实际参考图

所有六次生成前均重新以tools.view_image实际打开唯一本项目已验收张飞原生母图，随后真实通过referenced_image_paths传绝对路径。无参考拼图；正式master仅核验，不冒充生成输入。

### 成图1 · gather

- 原生成图：`E:\work\lingfu-duiyi-art\animations\classic-sanguo-zhangfei\front3q\enter\source\frame-01-v1.png`
- 对应交付帧：`E:\work\lingfu-duiyi-art\delivery\animations\classic-sanguo-zhangfei\front3q\enter\frames\frame-00.png`
- 实际参考图：`E:\work\lingfu-duiyi-art\classic-expansion-20261129\zhangfei-master-v1\source.png`
- 用途：PRIMARY accepted ZhangFei native identity: thick black windswept hair/topknot, purple gold-cloud headband with two flowing tails, round brown fierce friendly eyes, thick raised brows, curled moustache and dense short black beard, stocky Q body; deep purple/charcoal/ivory warm-gold cloud robe, jade round belt and braided purple rope/two ivory tassels, purple gold jade boots. Anatomical right hand viewer-left holds exactly one full brown-shaft silver wavy snake-blade ZhangBa spear with gold collars, jade settings and purple weapon tassel, empty left fist viewer-right at waist; exact native front3q composition, scale, soft painted daylight and material
- 参考SHA：`6f459e03c5dabb880bbfb784f1e0d344f92f39ffd95324626bcc71fa850d96ac`
- 原始回执：`E:\work\lingfu-duiyi-art\records\continuation-20261127\zhangfei-enter-native-frame-01-imagegen-receipt.json`
- 实际提示词：`E:\work\lingfu-duiyi-art\prompts\continuation-20261127\zhangfei-enter\native-frame-01-gather-v1.txt`
- 拼图：未使用。

### 成图2 · step

- 原生成图：`E:\work\lingfu-duiyi-art\animations\classic-sanguo-zhangfei\front3q\enter\source\frame-02-v1.png`
- 对应交付帧：`E:\work\lingfu-duiyi-art\delivery\animations\classic-sanguo-zhangfei\front3q\enter\frames\frame-01.png`
- 实际参考图：`E:\work\lingfu-duiyi-art\classic-expansion-20261129\zhangfei-master-v1\source.png`
- 用途：PRIMARY accepted ZhangFei native identity: thick black windswept hair/topknot, purple gold-cloud headband with two flowing tails, round brown fierce friendly eyes, thick raised brows, curled moustache and dense short black beard, stocky Q body; deep purple/charcoal/ivory warm-gold cloud robe, jade round belt and braided purple rope/two ivory tassels, purple gold jade boots. Anatomical right hand viewer-left holds exactly one full brown-shaft silver wavy snake-blade ZhangBa spear with gold collars, jade settings and purple weapon tassel, empty left fist viewer-right at waist; exact native front3q composition, scale, soft painted daylight and material
- 参考SHA：`6f459e03c5dabb880bbfb784f1e0d344f92f39ffd95324626bcc71fa850d96ac`
- 原始回执：`E:\work\lingfu-duiyi-art\records\continuation-20261127\zhangfei-enter-native-frame-02-imagegen-receipt.json`
- 实际提示词：`E:\work\lingfu-duiyi-art\prompts\continuation-20261127\zhangfei-enter\native-frame-02-step-v1.txt`
- 拼图：未使用。

### 成图3 · present

- 原生成图：`E:\work\lingfu-duiyi-art\animations\classic-sanguo-zhangfei\front3q\enter\source\frame-03-v1.png`
- 对应交付帧：`E:\work\lingfu-duiyi-art\delivery\animations\classic-sanguo-zhangfei\front3q\enter\frames\frame-02.png`
- 实际参考图：`E:\work\lingfu-duiyi-art\classic-expansion-20261129\zhangfei-master-v1\source.png`
- 用途：PRIMARY accepted ZhangFei native identity: thick black windswept hair/topknot, purple gold-cloud headband with two flowing tails, round brown fierce friendly eyes, thick raised brows, curled moustache and dense short black beard, stocky Q body; deep purple/charcoal/ivory warm-gold cloud robe, jade round belt and braided purple rope/two ivory tassels, purple gold jade boots. Anatomical right hand viewer-left holds exactly one full brown-shaft silver wavy snake-blade ZhangBa spear with gold collars, jade settings and purple weapon tassel, empty left fist viewer-right at waist; exact native front3q composition, scale, soft painted daylight and material
- 参考SHA：`6f459e03c5dabb880bbfb784f1e0d344f92f39ffd95324626bcc71fa850d96ac`
- 原始回执：`E:\work\lingfu-duiyi-art\records\continuation-20261127\zhangfei-enter-native-frame-03-imagegen-receipt.json`
- 实际提示词：`E:\work\lingfu-duiyi-art\prompts\continuation-20261127\zhangfei-enter\native-frame-03-present-v1.txt`
- 拼图：未使用。

### 成图4 · reveal

- 原生成图：`E:\work\lingfu-duiyi-art\animations\classic-sanguo-zhangfei\front3q\enter\source\frame-04-v1.png`
- 对应交付帧：`E:\work\lingfu-duiyi-art\delivery\animations\classic-sanguo-zhangfei\front3q\enter\frames\frame-03.png`
- 实际参考图：`E:\work\lingfu-duiyi-art\classic-expansion-20261129\zhangfei-master-v1\source.png`
- 用途：PRIMARY accepted ZhangFei native identity: thick black windswept hair/topknot, purple gold-cloud headband with two flowing tails, round brown fierce friendly eyes, thick raised brows, curled moustache and dense short black beard, stocky Q body; deep purple/charcoal/ivory warm-gold cloud robe, jade round belt and braided purple rope/two ivory tassels, purple gold jade boots. Anatomical right hand viewer-left holds exactly one full brown-shaft silver wavy snake-blade ZhangBa spear with gold collars, jade settings and purple weapon tassel, empty left fist viewer-right at waist; exact native front3q composition, scale, soft painted daylight and material
- 参考SHA：`6f459e03c5dabb880bbfb784f1e0d344f92f39ffd95324626bcc71fa850d96ac`
- 原始回执：`E:\work\lingfu-duiyi-art\records\continuation-20261127\zhangfei-enter-native-frame-04-imagegen-receipt.json`
- 实际提示词：`E:\work\lingfu-duiyi-art\prompts\continuation-20261127\zhangfei-enter\native-frame-04-reveal-v1.txt`
- 拼图：未使用。

### 成图5 · recover

- 原生成图：`E:\work\lingfu-duiyi-art\animations\classic-sanguo-zhangfei\front3q\enter\source\frame-05-v1.png`
- 对应交付帧：`E:\work\lingfu-duiyi-art\delivery\animations\classic-sanguo-zhangfei\front3q\enter\frames\frame-04.png`
- 实际参考图：`E:\work\lingfu-duiyi-art\classic-expansion-20261129\zhangfei-master-v1\source.png`
- 用途：PRIMARY accepted ZhangFei native identity: thick black windswept hair/topknot, purple gold-cloud headband with two flowing tails, round brown fierce friendly eyes, thick raised brows, curled moustache and dense short black beard, stocky Q body; deep purple/charcoal/ivory warm-gold cloud robe, jade round belt and braided purple rope/two ivory tassels, purple gold jade boots. Anatomical right hand viewer-left holds exactly one full brown-shaft silver wavy snake-blade ZhangBa spear with gold collars, jade settings and purple weapon tassel, empty left fist viewer-right at waist; exact native front3q composition, scale, soft painted daylight and material
- 参考SHA：`6f459e03c5dabb880bbfb784f1e0d344f92f39ffd95324626bcc71fa850d96ac`
- 原始回执：`E:\work\lingfu-duiyi-art\records\continuation-20261127\zhangfei-enter-native-frame-05-imagegen-receipt.json`
- 实际提示词：`E:\work\lingfu-duiyi-art\prompts\continuation-20261127\zhangfei-enter\native-frame-05-recover-v1.txt`
- 拼图：未使用。

### 成图6 · ready

- 原生成图：`E:\work\lingfu-duiyi-art\animations\classic-sanguo-zhangfei\front3q\enter\source\frame-06-v1.png`
- 对应交付帧：`E:\work\lingfu-duiyi-art\delivery\animations\classic-sanguo-zhangfei\front3q\enter\frames\frame-05.png`
- 实际参考图：`E:\work\lingfu-duiyi-art\classic-expansion-20261129\zhangfei-master-v1\source.png`
- 用途：PRIMARY accepted ZhangFei native identity: thick black windswept hair/topknot, purple gold-cloud headband with two flowing tails, round brown fierce friendly eyes, thick raised brows, curled moustache and dense short black beard, stocky Q body; deep purple/charcoal/ivory warm-gold cloud robe, jade round belt and braided purple rope/two ivory tassels, purple gold jade boots. Anatomical right hand viewer-left holds exactly one full brown-shaft silver wavy snake-blade ZhangBa spear with gold collars, jade settings and purple weapon tassel, empty left fist viewer-right at waist; exact native front3q composition, scale, soft painted daylight and material
- 参考SHA：`6f459e03c5dabb880bbfb784f1e0d344f92f39ffd95324626bcc71fa850d96ac`
- 原始回执：`E:\work\lingfu-duiyi-art\records\continuation-20261127\zhangfei-enter-native-frame-06-imagegen-receipt.json`
- 实际提示词：`E:\work\lingfu-duiyi-art\prompts\continuation-20261127\zhangfei-enter\native-frame-06-ready-v1.txt`
- 拼图：未使用。

atlas、四份GIF与512/128联系表均从上述六个交付帧派生，沿用对应原生图的同一真实参考；没有增加生成输入，逐个派生文件的源图SHA见其同路径 `.processing.json`。
