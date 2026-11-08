# 中文正文与数字字体

采用Noto Sans SC，来自Google Fonts官方仓库固定提交 `6c1dbe27dcf7d817d4b62cec033ba77fa8e2a5ec`。原始TTF字节未修改，SHA256 `a3041811a78c361b1de50f953c805e0244951c21c5bd412f7232ef0d899af0da`；下载文件与该提交Git blob SHA1逐一核对。正文建议字重400，标题600。

正式TTF与完整OFL1.1版权许可位于 `delivery/fonts/`，不得删除随附许可。来源与文件哈希见 `font-license-and-selection.json`。此前Microsoft YaHei仅是系统预览渲染器，没有复制或分发系统字体。

实际查看24–44px中文与数字预览；该批cmap检查当时的项目文档、资源名、数字标点及已导出UI布局实际文案共1242种字符，无缺字。检查时间与范围见 `qa/font-acceptance.json`；后续新增文案须再检，本范围不代表任意用户输入字符都覆盖。

该文件是未修改的变量TTF。Unity/TMP实际导入、字体资产生成、所需字重及用户输入回退方案留待下一阶段验证。本阶段没有创建Unity字体资产。

[官方固定来源](https://github.com/google/fonts/tree/6c1dbe27dcf7d817d4b62cec033ba77fa8e2a5ec/ofl/notosanssc) · [许可原文](https://github.com/google/fonts/blob/6c1dbe27dcf7d817d4b62cec033ba77fa8e2a5ec/ofl/notosanssc/OFL.txt)
