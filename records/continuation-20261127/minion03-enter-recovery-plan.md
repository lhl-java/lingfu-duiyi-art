# 松纹剑侍 enter 封包恢复计划

本次只处理 `collectible-f01-minion-03/front3q/enter`。六张已落盘原生图及既有生成、提示词和参考输入记录为只读输入；不再生图，不修改已验收母图，不修改其他动作、共享清单、文档或 Git/index。

1. 核对 action contract 与 inventory 中母图验收、六张原生图及逐张 same-exec 捕获回执、提示词和实际输入参考。
2. 实际打开原生母图、六帧明暗源图联系表和原尺寸脚部网格，记录身份、头身体积、双手、剑鞘和脚点连续性；如有漂移保留真实记录。
3. 每张 1254×1254 RGBA 只把 alpha≤8 置零且保留 RGB，再统一加 45px 透明边至 1344×1344。固定源根 [620,1216] → 输出根 [665,1261]；不逐帧 fit、平移、缩放、旋转、镜像、变形、复制或倒播。
4. 封装 6 帧，80/80/80/120/100/100ms 共 560ms，loop=false，custom:reveal=240ms；生成 frames、atlas、切片映射、时序事件、512/128 明暗原速 GIF、单轮 HTML、联系表和脚网格。
5. 实际打开输出 512/128 明暗联系表与脚网格；验证像素、alpha、尺寸、帧差异、时序、atlas 和静态 HTML 链接，记录 ICC 和引擎限制。
6. 按已有 submittedParameters/receipts 逐图列出真实参考绝对路径和用途；输出独立 review-minion03-enter-items.json、候选 QA 和 owned 文件 SHA 清单。保持 userReviewConfirmed=false、Unity not_started/0。

Git 状态由 root 负责；本工作组不运行任何 Git 操作。最终向 root 交付可审核文件、SHA、警告和 owned 范围。
