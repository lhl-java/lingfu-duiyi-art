# 霜眉剑师出场在制接续 · 阶段暂停

当前仅3张真实原画，未打包完整动作，不能将缺帧记为验收或完成。

- 已落盘enter01：`E:\work\lingfu-duiyi-art\animations\collectible-f01-minion-07\front3q\enter\source\frame-01-v1.png`。
- 已落盘enter02：`E:\work\lingfu-duiyi-art\animations\collectible-f01-minion-07\front3q\enter\source\frame-02-v1.png`。
- 已落盘enter03v1：`E:\work\lingfu-duiyi-art\animations\collectible-f01-minion-07\front3q\enter\source\frame-03-v1.png`，存在大面积半透明背景wash，隔离待返修。
- enter03v2：只有提示/执行计划/真实查看双参考的准备记录，未实际imagegen调用，无PNG，无receipt，既不冒称成功也不写失败。
- enter04/05/06：只有grounded提示计划，尚未调用，不能记为成图。

## 已成图逐张实际参考图

### 原图1v1

- 成图：`E:\work\lingfu-duiyi-art\animations\collectible-f01-minion-07\front3q\enter\source\frame-01-v1.png`
- 提示词：`E:\work\lingfu-duiyi-art\prompts\continuation-20261127\shuangmeijianshi-enter\native-frame-01-gather-grounded-v2.txt`
- 真实回执：`E:\work\lingfu-duiyi-art\records\continuation-20261127\shuangmeijianshi-enter-native-frame-01-imagegen-receipt.json`
- 实际参考：`E:\work\lingfu-duiyi-art\art\characters\collectible-f01-minion-07-master-v1.png`
- 用途：Kind elderly FEMALE grandmother sword teacher, softly rounded wrinkled face, warm brown eyes, thick white frost eyebrows, no beard/moustache, silver-white compact high bun with gold-cloud jade hairpin/tiny ivory flowers and jade ribbons. Jade-green/ivory robe with thick ivory FUR collar/sleeves/hem, warm-gold clouds, dark-jade loose trousers, low dark-jade ivory-soled boots/gold-jade clasps, jade rings/green tassels. Two elderly feminine hands stack on ONE SHEATHED sword pommel slightly viewer-left in front. Long charcoal-jade gold-decorated scabbard, white-jade taiji charm, jade ornaments/green tassels. Never a man, young girl, cane, exposed blade or second sword.
- 拼图：未使用。

### 原图2v1

- 成图：`E:\work\lingfu-duiyi-art\animations\collectible-f01-minion-07\front3q\enter\source\frame-02-v1.png`
- 提示词：`E:\work\lingfu-duiyi-art\prompts\continuation-20261127\shuangmeijianshi-enter\native-frame-02-prepare-grounded-v2.txt`
- 真实回执：`E:\work\lingfu-duiyi-art\records\continuation-20261127\shuangmeijianshi-enter-native-frame-02-imagegen-receipt.json`
- 实际参考：`E:\work\lingfu-duiyi-art\art\characters\collectible-f01-minion-07-master-v1.png`
- 用途：Kind elderly FEMALE grandmother sword teacher, softly rounded wrinkled face, warm brown eyes, thick white frost eyebrows, no beard/moustache, silver-white compact high bun with gold-cloud jade hairpin/tiny ivory flowers and jade ribbons. Jade-green/ivory robe with thick ivory FUR collar/sleeves/hem, warm-gold clouds, dark-jade loose trousers, low dark-jade ivory-soled boots/gold-jade clasps, jade rings/green tassels. Two elderly feminine hands stack on ONE SHEATHED sword pommel slightly viewer-left in front. Long charcoal-jade gold-decorated scabbard, white-jade taiji charm, jade ornaments/green tassels. Never a man, young girl, cane, exposed blade or second sword.
- 拼图：未使用。

### 原图3v1

- 成图：`E:\work\lingfu-duiyi-art\animations\collectible-f01-minion-07\front3q\enter\source\frame-03-v1.png`
- 提示词：`E:\work\lingfu-duiyi-art\prompts\continuation-20261127\shuangmeijianshi-enter\native-frame-03-present-grounded-v2.txt`
- 真实回执：`E:\work\lingfu-duiyi-art\records\continuation-20261127\shuangmeijianshi-enter-native-frame-03-imagegen-receipt.json`
- 实际参考：`E:\work\lingfu-duiyi-art\art\characters\collectible-f01-minion-07-master-v1.png`
- 用途：Kind elderly FEMALE grandmother sword teacher, softly rounded wrinkled face, warm brown eyes, thick white frost eyebrows, no beard/moustache, silver-white compact high bun with gold-cloud jade hairpin/tiny ivory flowers and jade ribbons. Jade-green/ivory robe with thick ivory FUR collar/sleeves/hem, warm-gold clouds, dark-jade loose trousers, low dark-jade ivory-soled boots/gold-jade clasps, jade rings/green tassels. Two elderly feminine hands stack on ONE SHEATHED sword pommel slightly viewer-left in front. Long charcoal-jade gold-decorated scabbard, white-jade taiji charm, jade ornaments/green tassels. Never a man, young girl, cane, exposed blade or second sword.
- 拼图：未使用。

## enter03v2返修准备（未调用）

- 建议PRIMARY：`E:\work\lingfu-duiyi-art\art\characters\collectible-f01-minion-07-master-v1.png`，老太太身份、道家Q软绘、服饰/双靴及单一入鞘剑。
- 建议EDIT TARGET：`E:\work\lingfu-duiyi-art\animations\collectible-f01-minion-07\front3q\enter\source\frame-03-v1.png`，保留致意手势和人物，仅真实修复外部/孔隙背景wash。
- 两图已实际view_image，但暂停前尚未imagegen，因此actuallyAttached=false；实际提交列表为空。
- 待root放行后必须freshview两张，再更新该prepared参考的查看/实际提交状态后真实调用；不可将prepared冒充已失败或已成功。
- 修图提示：`E:\work\lingfu-duiyi-art\prompts\continuation-20261127\shuangmeijianshi-enter\native-frame-03-present-clean-alpha-v2.txt`。
- 独立选择/执行计划：`E:\work\lingfu-duiyi-art\records\continuation-20261127\shuangmeijianshi-enter-runtime-plan-v3.json`。
- helper capture_shuangmeijianshi_precise_edit.py的--prepare已执行一次，不可重复覆盖已有计划/call；待重新freshview并把该prepared ref确实传入工具后，成功回执直接用--receipt-json捕获。
- 原03v1及出生计划/runtime-v2原字节保留，不程序抠背景，不缩放/移动/warp/镜像；本帧最多第二张成功原图。

## 专属helper与保存

package_shuangmeijianshi_candidate.py仅为本角色增加latest immutable runtime plan选择。先前idle/hurt完整包没有改写；它们owned里的helper SHA是当时历史快照，新生产总snapshot记录当前helper SHA。此次helper前后SHA见shuangmeijianshi-helper-runtime-selection-adaptation.json。

霜眉待机/受击完整候选均冻结，孙已由root登记用户验收，不操作。Git/HEAD/index/status/LFS均未触碰；本窗口已停止新调用，等待阶段提交后放行。
