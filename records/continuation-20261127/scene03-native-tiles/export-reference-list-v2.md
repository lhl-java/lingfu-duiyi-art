# Scene-03 v2：逐图实际参考与用途

状态：`needs_seam_repair_not_ready_for_user_review`。一次 builtin 图像编辑，网络尝试1次。没有程序补画、调色、模糊或接缝混合。v1所有文件原封保留。

## 新右原生图：`E:\work\lingfu-duiyi-art\art\scenes\scene-03-native-tiles\right-v2.png`

完整实际提示词：`E:\work\lingfu-duiyi-art\prompts\continuation-20261127\scene03-native-tiles\right-v2.txt`；真实调用记录：`E:\work\lingfu-duiyi-art\records\continuation-20261127\scene03-native-tiles\right-v2-invocation.json`。
- `E:\work\lingfu-duiyi-art\art\scenes\scene-03-native-tiles\right-v1.png` — Edit target: actual unapproved right-v1 source. Repair only its left-side cloud seam; preserve its calm Daoist Q-version environment direction and far-right composition.；实际已打开并输入builtin。
- `E:\work\lingfu-duiyi-art\art\scenes\scene-03-native-tiles\left-v1.png` — Actual left-v1 source. Fixed final left crop [0,87,960,1167]. Boundary is source x959 at y87..1166; do not duplicate its crane or left mountains.；实际已打开并输入builtin。
- `E:\work\lingfu-duiyi-art\references\art\continuation-20261127\scene03-seam-context-native-v2.png` — Exact native crop of left-v1 [704,87,1216,1167], no scaling. x256 is the panorama join. Right half x256..511 shows natural desired continuation beyond left source x959; transfer cloud tangents/value structure to edited right source x147..402 at y87..1166. Reference only, not output artwork.；实际已打开并输入builtin。

### 上下文参考图：`E:\work\lingfu-duiyi-art\references\art\continuation-20261127\scene03-seam-context-native-v2.png`
- 所含原图：`E:\work\lingfu-duiyi-art\art\scenes\scene-03-native-tiles\left-v1.png`，原生裁切 `[704,87,1216,1167]`，放置 `[0,0,512,1080]`，scale=1。
- 这是单源原生裁切，不是参考拼图；没有其他所含原图。x256对应固定全景接缝；右半保留原左图本来的自然延续，用于指导云形、明暗和轮廓切线。
- 裁切及SHA记录：`E:\work\lingfu-duiyi-art\references\art\continuation-20261127\scene03-seam-context-native-v2.png.processing.json`。

## 左原生图沿用：`E:\work\lingfu-duiyi-art\art\scenes\scene-03-native-tiles\left-v1.png`
- 原生成实际输入：`E:\work\lingfu-duiyi-art\references\art\continuation-20261127\world-map-style.png` — 道家Q版地图环境画法、玉色/象牙色/淡金材质；原出处 `F:\work\image\designs\world-map-original-20260925\world-map-original.png`。
- 该世界地图没有直接输入本次v2编辑；它是left-v1和right-v1的原始风格来源。没有使用参考拼图。

## 1920×1080 v2在制布局：`E:\work\lingfu-duiyi-art\delivery\scenes\loading\candidates\background-native-tiles-v2.png`
- `E:\work\lingfu-duiyi-art\art\scenes\scene-03-native-tiles\left-v1.png` — 原生裁切 `[0,87,960,1167]` 1:1放在 `[0,0,960,1080]`，完整纸鹤。
- `E:\work\lingfu-duiyi-art\art\scenes\scene-03-native-tiles\right-v2.png` — 原生裁切 `[147, 87, 1107, 1167]` 1:1放在 `[960,0,1920,1080]`，云海延续修正。
- 没有额外图像输入，不是单张原生1920 AI画作。

## 技术预览：`E:\work\lingfu-duiyi-art\previews\continuation-20261127\scene03-native-tiles\default-test-1920-v2.png`
- 默认裁切1:1对照；实际输入为上述left-v1与right-v2，右crop[147,87,1107,1167]。
- 来源绝对路径：`E:\work\lingfu-duiyi-art\art\scenes\scene-03-native-tiles\left-v1.png`、`E:\work\lingfu-duiyi-art\art\scenes\scene-03-native-tiles\right-v2.png`。
- 原始绘画参考沿用以上逐图记录；没有参考拼图。

## 技术预览：`E:\work\lingfu-duiyi-art\previews\continuation-20261127\scene03-native-tiles\registered-test-1920-v2.png`
- 数值最低但视觉拒绝的1:1登记对照；实际输入left-v1与right-v2，右crop[158, 5, 1118, 1085]。
- 来源绝对路径：`E:\work\lingfu-duiyi-art\art\scenes\scene-03-native-tiles\left-v1.png`、`E:\work\lingfu-duiyi-art\art\scenes\scene-03-native-tiles\right-v2.png`。
- 原始绘画参考沿用以上逐图记录；没有参考拼图。

## 技术预览：`E:\work\lingfu-duiyi-art\previews\continuation-20261127\scene03-native-tiles\assembled-960-v2.png`
- 直接输入v2 1920在制布局，缩小为960×540技术缩略；不是正式美术源。
- 来源绝对路径：`E:\work\lingfu-duiyi-art\delivery\scenes\loading\candidates\background-native-tiles-v2.png`。
- 原始绘画参考沿用以上逐图记录；没有参考拼图。

## 技术预览：`E:\work\lingfu-duiyi-art\previews\continuation-20261127\scene03-native-tiles\seam-1to1-v2.png`
- 直接输入v2 1920在制布局，原生截取[832,0,1088,1080]用于1:1接缝检查。
- 来源绝对路径：`E:\work\lingfu-duiyi-art\delivery\scenes\loading\candidates\background-native-tiles-v2.png`。
- 原始绘画参考沿用以上逐图记录；没有参考拼图。

