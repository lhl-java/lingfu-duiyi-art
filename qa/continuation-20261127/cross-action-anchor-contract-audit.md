# 跨动作锚点合同独立审计

审计快照：2026-11-30T09:09:21.236798+00:00。仅新增本报告与同名JSON，未改已验收18套、候选包或共享登记。

读取三位英雄和青竹剑客（collectible-f01-minion-02）共24套完整全身包、128帧，其中共享合同已验收18套，其余为候选。青竹exit和听风hurt未读取。

规则要求**同一整动作内固定画布、尺度、定位基准**；本次指定的三个规则来源未写出“同实体全部动作必须有相同数值root”的通用硬要求。沈青岚attack/hurt有明确共用(715,1252)的局部约定，实际满足。不同动作坐标不同，因此仅列导入评估WARN，不直接判错。

| 实体 | 动作组 | 输出Anchor（左上像素） | Pivot（左下归一化） |
|---|---|---|---|
| 沈青岚 | attack, hurt | [715, 1252] | [0.5319940476190477, 0.06845238095238093] |
| 沈青岚 | cast, defeat, enter, idle, victory | [755, 1235] | [0.5617559523809523, 0.08110119047619047] |
| 苏小铃 | attack | [650, 1255] | [0.4836309523809524, 0.06622023809523814] |
| 苏小铃 | cast, hurt, idle | [690, 1250] | [0.5133928571428571, 0.06994047619047616] |
| 苏小铃 | defeat, victory | [665, 1250] | [0.4947916666666667, 0.06994047619047616] |
| 苏小铃 | enter | [690, 1260] | [0.5133928571428571, 0.0625] |
| 胡百草 | attack, defeat, victory | [648, 1262] | [0.48214285714285715, 0.06101190476190477] |
| 胡百草 | cast, hurt, idle | [645, 1250] | [0.4799107142857143, 0.06994047619047616] |
| 胡百草 | enter | [650, 1270] | [0.4836309523809524, 0.055059523809523836] |
| 青竹剑客 | attack, hurt, idle | [687, 1256] | [0.5111607142857143, 0.06547619047619047] |

全部24套的Pivot均满足 `A.x/W, 1-A.y/H`，同动作帧的有效root/Pivot一致，输出1344方、源scale=1。发现明确锚点/Pivot数据错误0项。22套统一(45,45)补边；历史沈青岚attack/hurt各帧有已记载的人工Y配准，属于文档明确保存的历史做法，不能据新包“只补边”要求擅改已验收内容。

实际测量记录说明了不同根点的用途：苏小铃attack取当前准备/回收站姿，idle/enter根点仅供比较；胡百草enter取最终站稳姿，attack取母图脚面观察；沈青岚idle记录也明确不替换历史attack/hurt根点。完整值、出处与SHA见JSON。

导入时须兼容 `rootTopLeft/anchorTopLeft`、两种Pivot字段名、`transform/registration` 与内嵌/独立atlas结构；部分帧或atlas不重复写Pivot，应继承动作清单。源配准已经烘焙在PNG中，不能在运行时重复加一次。

若SpriteRenderer式渲染按各动作实际Pivot计算几何，声明的root都会落在局部(0,0)；它仍不能证明选中了完全相同的解剖支点。若忽略Pivot统一居中，按idle比较的元数据根点潜在跨度：沈青岚40×17px、苏小铃40×10px（含候选enter）、胡百草5×20px、青竹0×0px；这是条件算例，不是实测的动画跳动，也不是建议直接施加的修正。UI控件是否读取Sprite Pivot还取决于客户端实现。

WARN还包括：胡百草attack的通用status仍写candidate，但共享合同、artAcceptance和用户证据已验收；单按status筛选可能误排。该已验收metadata本次未改。所有包Unity仍not_started，未检查客户端补偿、Animator或动作互切画面，不能认定已经对齐，也不授予视觉/Unity PASS。

规则出处：
- `docs/action-production.md:43`：5. 固定整动作画布、身体尺度和定位基准。统一源到交付变换；禁止逐帧按透明包围盒裁切、缩放或把手脚强制吸附。攻击伸展、蹲身、迈步、浮空和后坐等有意位移必须保留。
- `animations/action-contract.json#/coordinateContract`：specificationOnly与fullBodyDemonstration范围，详见JSON快照。
- `docs/action-production.md:51`：首个沈青岚示范为完整全身姿态，实际源图1254方。已完成整动作采用实际脚面人工配准，原生1254方、透明补边输出1344方，最终Anchor=(715,1252)，各帧身体scale=1，不按Alpha包围盒trim；以 `qa/hero01-attack-registration.json` 和正式 `animation.json` 为准。`qa/hero-01-attack-frame01-anchor-review.json` 仅是单张准备帧时期的历史建议，不覆盖最终整动作坐标。卡内胸点与全身脚点不可混用。
- `docs/standard-2d-animation-plan.md:29`：四张独立绘制的1254×1254透明关键帧依次表现触击、后挫、缓和与回位，时长为70、90、100、140毫秒，总计400毫秒，单次播放。输出与普通攻击共用1344×1344画布及左上原点的基准点(715,1252)，不放大源图，只沿Y轴修正构图漂移。已核对明暗底和浏览器的实际速度播放。[受击预览](../delivery/animations/hero-01/front3q/hurt/previews/index.html) · [受击机器数据](../delivery/animations/hero-01/front3q/hurt/animation.json)
- `docs/action-production.md:59`：图集建议最大4096、间距4px、外延2px、不旋转、不逐帧trim；按实际包调整。Unity建议Sprite Multiple、Bilinear、PPU100、UI动作关闭mipmap；须读取真实Rect和Pivot，压缩与设备内存待下一阶段验证。
- `docs/action-production.md:61`：本阶段没有Unity Animator、Prefab、C#、场景装配或引擎运行验收。原静态卡图、透明肖像、2D关键帧源图、正式动作包与Unity接入分别记录，不能互相替代。

机器报告：`E:\work\lingfu-duiyi-art\qa\continuation-20261127\cross-action-anchor-contract-audit.json`。包括所有实际包、逐帧registration、输入SHA、每项WARN/ERROR与评估边界。
