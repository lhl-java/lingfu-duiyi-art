# 沈青岚 · 标准2D普通攻击导出合同

本工具只整理实际独立生成的六张2D动作帧，不调用模型、不依赖视频、不接入Unity。主协调者提供最终选源与有证据的配准后执行并实看；脚本不能授予视觉验收通过。

## 输入与明确选源

源画稿均为1254×1254真实RGBA PNG，保存在 `animations/hero-01/front3q/attack/source`。不要glob选择“最新版本”或固定选04-v1；本批04使用返修v2，其余按配准文件逐项指定。

`qa/hero01-attack-registration.json` 使用以下结构，路径相对本独立项目根目录：

```json
{
  "mode": "manual_foot_registration",
  "selectedSources": [
    "animations/hero-01/front3q/attack/source/frame-01-v1.png",
    "animations/hero-01/front3q/attack/source/frame-02-v1.png",
    "animations/hero-01/front3q/attack/source/frame-03-v1.png",
    "animations/hero-01/front3q/attack/source/frame-04-v2.png",
    "animations/hero-01/front3q/attack/source/frame-05-v1.png",
    "animations/hero-01/front3q/attack/source/frame-06-v1.png"
  ],
  "frameOffsets": [
    {"dx": 0, "dy": 34}, {"dx": 0, "dy": 21},
    {"dx": 0, "dy": 32}, {"dx": 0, "dy": 39},
    {"dx": 0, "dy": 33}, {"dx": 0, "dy": 6}
  ],
  "commonCanvasPadding": {"left": 45, "top": 45, "right": 45, "bottom": 45},
  "rootTopLeft": [715, 1252],
  "reason": "依据人工标定双靴接触线，修正独立关键帧生成的镜头/脚面漂移；不按全身bbox、不缩放、不改X。"
}
```

缺配准文件时允许零偏移草稿，但QA必不通过；完整源不存在、模式/尺寸错误、重复源图、完全相同或单纯位移的像素复制会拒绝正式打包，只写错误QA。逐张独立生成与不同像素哈希不能代替人工检查动作是否连贯。

## 像素处理与根点

源1254方直接贴到1344方透明画布。四边45px透明扩画布；本批采用显式 `manual_foot_registration`：六帧dx均0、dy为 `[34,21,32,39,33,6]`，实际总offset分别为 `(45,79)`、`(45,66)`、`(45,77)`、`(45,84)`、`(45,78)`、`(45,51)`。不得先在1254画布平移裁断再补边；不缩放、不按Alpha边界逐帧裁切。

人工标定依据是 `qa/hero01-attack-source-measurements.json`（左右靴接触线、精确源路径及SHA）和已实看的 `qa/hero01-attack-source-contact.jpg`，脚本核对选源/哈希一致，并记录配准后的靴接触线。该动作无跳跃/离地，本次Y校正只消除各张独立关键帧的镜头/脚面漂移；保留蹲身、持剑角度及完整姿势。它不能把静态复制图通过位移变成动作。

仍兼容 `common_segment_shift` 模式的六帧统一 `(0,33)`，但当前最终选择是上述人工靴面模式。未知模式、缺人工证据或选源哈希不符时QA不通过。

唯一Alpha加工：`alpha<=8`清为0，RGB和其余Alpha值保持。根点为正式1344画布左上原点 `[715,1252]`，Unity左下归一化Pivot `[715/1344,1-1252/1344]`。源原生细节仍1254方，新增透明边不属于高清细节放大。任何可见像素将被裁断时脚本报错，不自动缩放或截掉剑尖。

## 时长、事件与图集

输出 `frames/frame-00.png`—`frame-05.png`，统一1344方，scale=1，朝屏幕左的front3q普通攻击，运行时non-loop。

| 输出帧 | 对应选源序号 | durationMs | 起始时间ms |
|---|---:|---:|---:|
| frame-00 | 1 | 100 | 0 |
| frame-01 | 2 | 120 | 100 |
| frame-02 | 3 | 70 | 220 |
| frame-03 | 4（v2） | 100 | 290 |
| frame-04 | 5 | 120 | 390 |
| frame-05 | 6 | 140 | 510 |

总650ms，impact事件位于frameIndex=3、t=290ms。事件是美术关键点；Unity实际扣血/命中业务留待下一阶段。

图集 `atlas.png` 为4096×2736，3列2行；frame=1344，stride=1360，每格两边各8px，外margin=8。第i帧：

- `x=16+(i%3)*1360`
- `y=16+floor(i/3)*1360`
- 左上rect `[x,y,1344,1344]`
- Unity左下rect `[x,2736-y-1344,1344,1344]`

`atlas.json`保存两种rect、Pivot和帧时长；`animation.json`保存实体、动作、朝向、源原生/扩画布尺寸、选源、逐帧显式配准与人工证据、源与加工哈希、时长和事件。图集逐格核验像素与独立帧一致。

## 实际速度预览与检查

浅象牙、深玉绿各导出 `previews/attack-light-512.gif`、`attack-dark-512.gif`，完整1344画布统一缩小到512方，仅预览缩小。GIF按六个原始duration播放，总650ms；预览循环不改变正式动作non-loop。脚本重新读取GIF，核对6帧和逐帧时长。

另导出浅/深底各一张6帧联系表 `contact-light.png`、`contact-dark.png`，帧序和时间标签在画面外。源图、正式帧、图集、GIF和联系表用途明确，不互相替代。

每个PNG、GIF、动画JSON和图集JSON旁写 `.processing.json`，追溯精确源SHA、源生成记录及其SHA、选源实际model/quality（可能为null）。加工不产生新模型或质量，不能把配置目标写成导出图的新模型返回结果。QA也保留加工记录，processing记录本身不无限递归生成旁记录。

## 执行与验收边界

使用含Pillow的本机Python运行：

```powershell
python scripts/package_hero01_attack.py --check-only
python scripts/package_hero01_attack.py
```

默认不覆盖已有导出；协调者确认重打包时使用 `--overwrite`，只替换工具明确列出的本动作派生文件，源图和其他动作不改。

QA在 `qa/hero01-attack-export.json`。即便技术检查通过，状态仍是 `technical_pass_visual_pending`，人物身份、衣袖与法器、真正新姿势、脚滑/漂移、攻击弧线、预备/发力/恢复、明暗边缘和原速播放必须由实际看图验收另行记录。Unity始终标未接入验证。本脚本准备完成不等于已执行打包或动作已通过。
