# Scene-03 纸鹤云海：逐图实际参考

本次仅将两张已真实生成的原图裁切、布局；没有新 AI 调用，没有补画、调色、接缝混合或源图缩放。
两张原图及导出候选均待用户验收；不能据此宣称整款游戏完成。

## 左原生图：`E:\work\lingfu-duiyi-art\art\scenes\scene-03-native-tiles\left-v1.png`

原生成记录登记的实际输入（原调用前已查看）：
- `E:\work\lingfu-duiyi-art\references\art\continuation-20261127\world-map-style.png` — User-selected Daoist Q-version environment style: softly rounded Chinese mountains and cloud shapes, jade/ivory/gold painterly materials. Do not reproduce its map geography, labels, border or UI.
  原始出处：`F:\work\image\designs\world-map-original-20260925\world-map-original.png`；实际输入为项目内字节一致副本。
- 生成记录：`E:\work\lingfu-duiyi-art\art\scenes\scene-03-native-tiles\left-v1.png.generation.json`。
没有使用参考拼图。

## 右原生图：`E:\work\lingfu-duiyi-art\art\scenes\scene-03-native-tiles\right-v1.png`

原生成记录登记的实际输入（原调用前已查看）：
- `E:\work\lingfu-duiyi-art\art\scenes\scene-03-native-tiles\left-v1.png` — Actual left tile candidate, not approved: continue its cloud/horizon colors and scale at its actual inner right crop edge x959, source y87..1166. The actual left crop starts x0 to preserve the complete crane. Do not duplicate its paper crane.
- `E:\work\lingfu-duiyi-art\references\art\continuation-20261127\world-map-style.png` — User-selected Daoist Q-version environment style: softly rounded Chinese mountains and cloud shapes, jade/ivory/gold painterly materials. Do not reproduce its map geography, labels, border or UI.
  原始出处：`F:\work\image\designs\world-map-original-20260925\world-map-original.png`；实际输入为项目内字节一致副本。
- 生成记录：`E:\work\lingfu-duiyi-art\art\scenes\scene-03-native-tiles\right-v1.png.generation.json`。
没有使用参考拼图。

## 1920×1080 候选：`E:\work\lingfu-duiyi-art\delivery\scenes\loading\candidates\background-native-tiles-v1.png`

- `E:\work\lingfu-duiyi-art\art\scenes\scene-03-native-tiles\left-v1.png` — 直接原生像素输入；裁切 `[0, 87, 960, 1167]`，以 1:1 放入 `[0,0,960,1080]`，保留完整纸鹤。
- `E:\work\lingfu-duiyi-art\art\scenes\scene-03-native-tiles\right-v1.png` — 直接原生像素输入；裁切 `[154, 98, 1114, 1178]`，以 1:1 放入 `[960,0,1920,1080]`，延续云海。
上述原图的原始生成参考详见各自条目；此候选没有额外参考或拼图，不是单张 1920 原生 AI 画作。

## 技术预览：`E:\work\lingfu-duiyi-art\previews\continuation-20261127\scene03-native-tiles\default-control-1920-v1.png`

默认右裁切技术对照，使用同两张原图；右裁切 [147,87,1107,1167]，无缩放。
- 实际像素来源：`E:\work\lingfu-duiyi-art\art\scenes\scene-03-native-tiles\left-v1.png`、`E:\work\lingfu-duiyi-art\art\scenes\scene-03-native-tiles\right-v1.png`。
原图生成参考沿用上方逐图记录，没有使用参考拼图。

## 技术预览：`E:\work\lingfu-duiyi-art\previews\continuation-20261127\scene03-native-tiles\registered-test-1920-v1.png`

选中右裁切技术对照，使用同两张原图；裁切与交付候选相同，无缩放。
- 实际像素来源：`E:\work\lingfu-duiyi-art\art\scenes\scene-03-native-tiles\left-v1.png`、`E:\work\lingfu-duiyi-art\art\scenes\scene-03-native-tiles\right-v1.png`。
原图生成参考沿用上方逐图记录，没有使用参考拼图。

## 技术预览：`E:\work\lingfu-duiyi-art\previews\continuation-20261127\scene03-native-tiles\assembled-960-v1.png`

直接输入为 1920 候选，仅缩小至 960×540 便于整体查看；不是正式美术源。
- 实际像素来源与路径：`E:\work\lingfu-duiyi-art\delivery\scenes\loading\candidates\background-native-tiles-v1.png`。
原图生成参考沿用上方逐图记录，没有使用参考拼图。

## 技术预览：`E:\work\lingfu-duiyi-art\previews\continuation-20261127\scene03-native-tiles\seam-1to1-v1.png`

直接输入为 1920 候选，原像素截取 [832,0,1088,1080] 供 1:1 接缝检查。
- 实际像素来源与路径：`E:\work\lingfu-duiyi-art\delivery\scenes\loading\candidates\background-native-tiles-v1.png`。
原图生成参考沿用上方逐图记录，没有使用参考拼图。

