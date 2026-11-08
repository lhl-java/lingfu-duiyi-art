# 灵符对弈 · 三位英雄母图

本批为3张独立生成的透明角色母图，供英雄选择、肖像派生和后续动作身份参考。三图均为内置 `image_gen.imagegen` 实际生成，原生1254×1254 RGBA，未放大、未通过程序绘制替代。它们是母图，尚不是英雄肖像切片或任何动作序列。

| 实体 | 身份与检查结果 | 正式透明PNG | 来源记录 |
|---|---|---|---|
| hero-01 沈青岚 | 黑束发、青蓝道袍、米白裤，右手桃木剑；沉稳圆脸；剑尖/发梢/脚完整 | `delivery/characters/hero-01/master.png` | `art/characters/hero-01-master-v1.png.generation.json` |
| hero-02 苏小铃 | 黑双髻、玉绿米白、右手双符、左手指诀；活泼圆眼；纸符/袖摆/脚完整 | `delivery/characters/hero-02/master.png` | `art/characters/hero-02-master-v1.png.generation.json` |
| hero-03 胡百草 | 白发白眉、胖老者，右手玉葫芦、左掌小丹炉；暖绿米白；法器/须发/脚完整 | `delivery/characters/hero-03/master.png` | `art/characters/hero-03-master-v1.png.generation.json` |

三位人物的发型、年龄、表情、体态和持物不同；共同沿用玉绿、米白、暖金和柔和云纹，完成度保持一致。`previews/hero-masters-lineup.png` 为原生等尺度并排检查；每人另有 `previews/hero-XX-master-light-dark.png` 展示象牙浅底、深玉底和256px缩小检视。

已实看每张原图及明暗背景预览，核对身份、肢体、头发、持物、透明边和缩小可读性，母图检查通过。技术记录在 `qa/hero-master-batch.json` 与各 `qa/hero-XX-master-v1.json`。PNG含真实0–255 Alpha；可见主体之外存在少量接近零的Alpha像素，保留工具原始Alpha，不虚称做过人工抠图或边缘修复。未发现肉眼可见的底色块或棋盘格。

使用参考：本项目 `references/art/mail-ui.png`、`team-ui.png` 为首要风格；实际查看并复制 `D:/work/image/q_daoist_character_pack_4096/00_reference_topright_boy_transparent_4096.png` 为 `references/art/character-style.png`，仅借比例和画法，不借旧道童身份。苏小铃与胡百草另实际附沈青岚母图，使画法与画布尺度保持一致。所有参考哈希在逐图记录。

每张提示词见 `prompts/hero-XX-master-v1.txt`；工具实际调用与返回提示见 `records/hero-XX-imagegen-receipt.json`。实际接口没有model/quality参数，结果没有披露实际型号或质量，所以两项均为null/未确认。配置目标快照不当作版本证明。

下一步仍需英雄肖像与能力图标、动画用躯干注册基准、6动作/英雄的真实片段与序列、图集和实际速度预览；本批母图通过不改变这些未完成状态。Unity未导入或验证。
