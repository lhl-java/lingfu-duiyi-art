# 灵符对弈 · Unity下一阶段导入与验证

本阶段只交付美术及建议。本项目没有搭建Unity工程，没有生成C#、Animator、Prefab、业务代码或场景；以下所有引擎内结果均为待验证。

## 对应资源

正式资源目录为 `delivery`；机器索引为 `records/art-inventory.json`，角色动作索引为 `animations/action-contract.json`。仅导入逐项通过美术验收的正式输出及必要机器元数据。参考游戏资料、动作工具完整克隆及其`.git`、原美术参考文档和检查缓存不属于正式运行资源。

每项先确认PNG真实字节、宽高、SHA和来源记录。总清单中路径可能是目标路径：`not_started`不能视作现有文件；母图、UI整屏预览与动态效果概念不能当成独立控件或序列帧。原生尺寸不足时回到制作，不能单纯扩大Max Size补充细节。

当前整款美术仍未完成；完整缺口见 [当前状态](current-delivery-status.md)。只按 `delivery/accepted-assets.json` 及相应验收范围导入已通过项；`delivery/uncompleted-assets.json` 不作为可用文件表。UI布局通过与静态美术通过分别登记。已验收用途变体、静态卡内肖像及动作帧各自计数，详见当前审计。

## Sprite建议

| 资源 | Sprite Mode | Mesh | PPU/位置建议 | 采样与透明 |
|---|---|---|---|---|
| 独立UI控件/Logo/图标 | Single | Full Rect | PPU100起始；Pivot中心 | sRGB/Bilinear/Clamp，UI Mipmaps关闭建议 |
| 九宫格面板/按钮 | Single | Full Rect | Border依已验收像素值 | 接入时使用Sliced类显示并检查最小尺寸 |
| 同图集多帧 | Multiple | Full Rect | 显式rect/Pivot，禁止自动Trim改变定位 | Bilinear/Clamp，逐项检查透明边 |
| 卡图与背景 | Single | Full Rect | 卡图等比裁切；背景共同画布中心 | sRGB；压缩质量按目标设备另测 |
| 英雄/敌手/灵侍动作 | Multiple或独立Single帧 | Full Rect | 使用合同的sourceSize/sourceAnchor | 固定实体尺度，保留有意位移 |
| FX序列 | Multiple或独立帧 | Full Rect | 固定中心或明确发射点 | 普通Alpha起始；加法仅有合同和实测时使用 |

Unity的Sprite导入设置定义Single/Multiple、PPU、Mesh和Pivot；实际使用的Unity版本应在下一阶段锁定并复查。[官方Sprite导入参考](https://docs.unity.com/en-us/engine/6000.7/manual/materials-and-shaders/textures/textures-reference/texture-type-sprite)。

PPU100是本项目起始建议，表示100图像像素对应一个世界单位；它不提升图像清晰度。UI最终显示尺寸由Canvas/布局决定。Alpha使用PNG自身真实Alpha，避免将预览棋盘格/底色当透明；半透明边缘按实际导入结果检查。正式字体Noto Sans SC和完整OFL已交付，当前使用文案字形检查通过；Unity/TMP变量TTF、字重及用户输入回退仍待验证。

UI图集建议按通用控件/界面图标/卡牌部件分组；大型背景单独。图集起始上限4096，Padding4px，UI禁止旋转，固定画布动画也禁止旋转与裁切改变基准，压缩和内存按平台测量。Unity官方要求Canvas UI图集关闭旋转，并说明Padding用于防止邻图采样污染。[官方Sprite Atlas参考](https://docs.unity.com/en-us/engine/6000.5/manual/unity2d/sprite/atlas/sprite-atlas-reference)。

## 坐标换算与序列数据

制作矩形为左上原点 `[x,y,w,h]`；Unity Sprite切片矩形使用左下原点时，转换y为`textureHeight-y-h`。Pivot规范见资源规格：左上锚点`(ax,ay)`换为归一化`(ax/W,1-ay/H)`。禁止只改图集rect却遗漏Pivot/源画布。切片映射带sourceSize、sourceRect、sourceAnchor、frameIndex、durationMs、loop和事件名。

图集和PNG序列都保留；不得依帧文件名默认固定帧率覆盖非等长时长。攻击/施法关键事件须来自通过的动作段；何时扣血、触发业务/音效由下一阶段实现。GIF仅检查预览，不能作为Unity正式序列输入。

## 下一阶段具体验证

- 锁定Unity版本、目标PC/平板平台、图形管线、UI方案与字体授权；不把参考仓库的引擎配置直接搬入。
- 导入正式PNG并核实平台压缩后尺寸、Alpha、sRGB、Bilinear、Clamp、Mipmaps和Max Size；对照未压缩基准检查文字边、暖金细线、玉绿渐层。
- 在1920×1080、1280×720及计划宽高比检查主厅/收藏/构筑/战斗/弹窗和长中文，动态文案使用独立文字；图像上固定字仅Logo和合同注明的美术字。
- 检查全部按钮状态同画布/Pivot、九宫格四边/最小尺寸、图集边缘、点击区域与高亮反馈；状态图不代替实际EventSystem操作验证。
- 将6棋盘的4层按相同画布和槽位排列；双方7灵侍位、英雄、手牌、法器、灵气和目标路径保持可辨，不被前景遮挡。
- 121幅卡图已全部映射到唯一ID，包括108张收藏卡、12张衍生卡和后手系统法术借气符。借气符不可收藏或合成。卡面和场上肖像同源，费用、规则、攻击、生命和耐久由各自布局与数据负责。12张衍生卡的召唤来源仍需随业务定义验证。 [卡图清单](../delivery/cards/collection.json)
- 普通攻击命中与回春治疗使用独立透明序列、1024方图集、500方帧和逐帧时长。接入时按各自的中心Pivot和单次播放配置核对叠加位置、透明混合、边缘压缩与触发时序。 [命中](../delivery/fx/attack/animation.json) · [治疗](../delivery/fx/heal/animation.json)
- 动作按最新逐项合同核实帧数、顺序、时长、循环、基准、真实速度、目标事件；本作现采用直接生成2D关键姿势与逐帧图片，视频不作前置依赖。所有必需动作缺帧或未通过视觉检查时，保持全量动画未完成。
- 检查30项FX帧序、Alpha/叠加、事件发射点、倒计时/目标提示和实际显示尺度，避免光效淹没卡牌文字。
- 登录/匹配/重连/奖励/购买/好友/邮件等与服务接入后另记功能验证；静态UI和离线数据不能证明线上回执正确。

以上均为待接入验证，不在本阶段以美术验收报告替代。

## 当前准确文件合同

控件Border顺序为Left/Bottom/Right/Top，读取 `delivery/ui/controls/manifest.json` 的实际像素值；三类卡框及各5状态为1200×1600，专属窗口与文字区见 `delivery/cards/card-layouts.json`。UI整屏仅作为布局对照，正式重建时读取各状态layout.json中的独立文字、图层、dataBinding和按钮状态，不把预览PNG做成单张不可交互UI。

场上/法器静态肖像84项见 `delivery/cards/battlefield-portraits.json`，256方RGBA；图集3272×1912，边距8，禁止自动旋转/Trim。图集左上像素rect转Unity左下时使用前述换算。当前无挤出，边缘采样及压缩需特别对照原序列实测；不直接用统一图集Padding建议覆盖已输出合同。

沈青岚攻击读取 `delivery/animations/hero-01/front3q/attack/animation.json`：1344方，真实Pivot约(0.531994,0.0684524)，6帧非等长时序650ms，impact290ms，loop=false。该事件仅为美术时点，何时结算伤害由下一阶段业务决定。全身图集4096×2736是打包，非原生4K绘制。

其卡内半身派生在 `delivery/animations/hero-01/portrait/attack`，同一6帧统一从[280,45,896,896]裁切并降采样512方，Pivot为固定视窗中心(0.5,0.5)，图集1568×1048、margin/gutter8。外侧剑尖/飘带与下身是刻意肖像裁切，使用UI视窗/遮罩，完整全身包保留原武器。该派生已检查明暗底、512/128实际播放与逐片像素；不是新增动作或生图，不能用全身脚点覆盖半身UI中心。

下一阶段开始前先完成余下美术清单、核实最终平台/内存预算/画面安全区；此文不授权现在创建Unity工程、Animator、Prefab或C#。
