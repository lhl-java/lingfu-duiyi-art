# 苏小铃 · 受击候选

当前为 `candidate_pending_user_review`。4张独立生成关键姿势及导出包已具备，用户尚未确认，本包不增加已验收动作数量；没有进行GUI代审或Unity验证。

打开 [明暗底原速预览与单次播放器](previews/index.html)，或查看 [512像素浅底GIF](previews/hurt-light-512.gif)、[深底GIF](previews/hurt-dark-512.gif)、[四帧联系表](previews/contact-light-dark.png)。GIF按真实400毫秒时序循环展示；交付动作为单次触发。

| 帧 | 姿势 | 时长 |
|---|---|---:|
| 0 | 触击 | 70ms |
| 1 | 后挫 | 90ms |
| 2 | 缓和 | 100ms |
| 3 | 恢复指诀 | 140ms |

源图为4次内置 `image_gen.imagegen` 的原生1254×1254 RGBA，每帧都实际传入苏小铃已验收母图及mail/team风格参考。保留双髻、玉环金花、玉绿米白衣装及角色右手的两张符纸。提示词位于 `prompts/continuation-20261127/hero-02-hurt`；原生图及逐图来源位于 `animations/hero-02/front3q/hurt/source`，工具回执位于 `records/continuation-20261127/hero-02-hurt`，均相对项目根目录。

交付帧统一透明加边45像素到1344×1344，scale=1；仅清除Alpha≤8的极弱残留，没有裁切适配、缩放、逐帧脚底吸附或程序形变。2720×2720图集按2×2无旋转无trim打包；[animation.json](animation.json)含真实帧序、时长、事件和来源，[atlas.json](atlas.json)含左上与Unity左下坐标映射。稳定合同ID为 `anim-hero-02-portrait-hurt`；本包是全身候选，不假称已完成512方肖像派生。

根点建议 `[690,1250]` 来自苏小铃本身站姿和靴底的人工文件观察，非沈青岚根点。后挫帧画面左侧靴子约向左60像素，靴底约10像素变化；源图变化已原样保留，请重点审核接地感与体积连贯性。源图均没有sRGB/ICC标记，色彩编码未核实；实际模型与质量未披露，逐帧保留null。

四帧独立哈希、来源/提示词/参考哈希、RGBA与可见轮廓边距、图集逐像素切回、四个GIF帧数及精确时长已做技术检查。技术检查不替代用户实际速度审阅。详细风险与根点证据在项目根目录 `qa/continuation-20261127/hero-02-hurt-candidate.json` 和 `hero-02-hurt-registration.json`。
