# 加载云海 v3：逐图实际参考

成图：`E:\work\lingfu-duiyi-art\art\scenes\scene-03-panorama-v3\source.png`

调用：内置 image_gen.imagegen；实际模型与质量未披露。实际返回1672×941 RGB，未放大；不是1920终版，用户与Unity均未验收。

完整提示词：`E:\work\lingfu-duiyi-art\prompts\continuation-20261127\scene03-panorama-v3.txt`

- `E:\work\lingfu-duiyi-art\delivery\scenes\loading\candidates\background-native-tiles-v2.png` — Edit target and composition: actual 1920x1080 two-native-tile candidate, with a visible central cloud seam to repair. It is unapproved, not a single native AI source.；调用前真实打开，实际传入图像工具。
  - 所含原图：`E:\work\lingfu-duiyi-art\art\scenes\scene-03-native-tiles\left-v1.png`，SHA256 `37ebacce6da536d221796429af3f509b7bece3166f1ecab140a293ac7ad2a239`。
  - 所含原图：`E:\work\lingfu-duiyi-art\art\scenes\scene-03-native-tiles\right-v2.png`，SHA256 `9fce3521304357260413bb1fc6dfba1081c76792ae357ac9eda8105989dcdb34`。
- `E:\work\lingfu-duiyi-art\references\art\continuation-20261127\world-map-style.png` — User-selected Daoist Q environment style: rounded jade mountains, tiny gold-leaf trees, ivory/gold materials and warm soft light. Do not copy map layout, UI or lettering.；调用前真实打开，实际传入图像工具。

首个参考为已有两张原生图的1:1裁切拼装，左图crop[0,87,960,1167]、右图crop[147,87,1107,1167]；两张原图不是本次直接附入的额外图像。地图风格参考在项目内的实际路径如上；原始出处记录为 F:\work\image\designs\world-map-original-20260925\world-map-original.png。

中央1:1技术裁切：`E:\work\lingfu-duiyi-art\qa\continuation-20261127\scene03-panorama-v3\center-native-crop.png`；仅输入本次成图原生[636,0,1036,941]，无新AI绘画。
960技术预览：`E:\work\lingfu-duiyi-art\previews\continuation-20261127\scene03-panorama-v3\preview-960.png`；仅缩小本次成图，不是正式1920资源。
