# 五套新增动作独立核验

记录时间：2026-11-30T10:57:38.421969+00:00。仅核验已落盘候选，不授予美术验收，不代表整款完成或 Unity 接入。

检查 5 套、26 个原生姿势、20 个 GIF；技术错误 0，元数据提示 3。读取 339 个输入文件，开始与结束 SHA 均保持一致：True。

逐帧 source、generation sidecar、实际传入参考路径/哈希、声明的45px加边/alpha≤8处理、atlas/map、持续时间、事件、链接和 owned 清单记录见同名 JSON。模型及质量未公开，保留 null。GIF 为审阅而重复，游戏动作是否循环以 animation.json 为准。

## hero03-victory

清单：delivery/animations/hero-03/front3q/victory/animation.json。技术错误：[]。

- 实际看到同一白发胡须道家Q版老人；一只画面左绿葫芦及一只画面右金炉，米白玉绿金纹服饰一致。
- 6个独立姿势从睁眼微笑到抬葫芦大笑、持炉摊臂再收回；第四姿势后脚踝/躯干有变化，但足跟抬起幅度是否达到预期仍需整段审。
- 足部固定坐标网格可见靴头形状、靴底位置轻微变化；头部外形、葫芦与炉的视觉体积和服饰金纹也有帧间差异。不能由脚底窄带代理数值推定刚体滑移，也不能把该动作定为已经验收。
- 深底轮廓可辨，原生低alpha细边被保留；PNG缺少ICC/sRGB声明，不能据预览声称引擎颜色一致。

实际查看：E:\work\lingfu-duiyi-art\delivery\animations\hero-03\front3q\victory\previews\contact-light-dark.png；E:\work\lingfu-duiyi-art\qa\continuation-20261127\hero-03-victory-foot-observation.png；E:\work\lingfu-duiyi-art\delivery\characters\hero-03\master.png

## hero03-defeat

清单：delivery/animations/hero-03/front3q/defeat/animation.json。技术错误：[]。

- 同一白发道家Q版老人保留绿葫芦在画面左、金炉在画面右；表情由惊讶转闭眼失落，身体下沉至蹲坐，未出现额外武器或角色。
- 末三姿势保持低姿，但第5到第6帧头顶/躯干轻微回升，需确认符合末态沉落节奏。
- 固定足部网格可见靴子展开角度、左右支撑轮廓及靴底位置变动；头部和炉/葫芦表观体积并非逐帧完全恒定。
- 两脚与两个法器在明暗预览均可辨；完整姿势边界未见明显裁断。静态contact检查不等同实速动画或Unity过渡验收。

实际查看：E:\work\lingfu-duiyi-art\delivery\animations\hero-03\front3q\defeat\previews\contact-light-dark.png；E:\work\lingfu-duiyi-art\qa\continuation-20261127\hero-03-defeat-boot-grid.png；E:\work\lingfu-duiyi-art\delivery\characters\hero-03\master.png

## tingfeng-idle

清单：delivery/animations/collectible-f01-minion-01/front3q/idle/animation.json。技术错误：[]。

- 棕发金发带道家Q版剑童、米白玉绿金纹衣袍、双手同握一柄暖棕桃木剑、金带向画面右一致；没有被青竹的银剑或竹帽替换。
- 第3帧明显闭眼眨眼；其余帧只有小幅身体/衣带呼吸变化，属于克制待机候选。
- 母图左右靴具有不同的透视高度，导出保留该关系。4帧靴子外轮廓总体接近但鞋尖/金边有细小重绘变化；窄带支撑X变化不能直接认定整脚滑移。
- 头部/木剑护手和流苏也有微小位置、长度、体积差异；循环衔接的主观顺滑度待用户原速审核。

实际查看：E:\work\lingfu-duiyi-art\delivery\animations\collectible-f01-minion-01\front3q\idle\previews\contact-light-dark.png；E:\work\lingfu-duiyi-art\qa\continuation-20261127\tingfeng-idle-native-boot-grid-v1.png；E:\work\lingfu-duiyi-art\art\characters\collectible-f01-minion-01-master-v1.png

## tingfeng-hurt

清单：delivery/animations/collectible-f01-minion-01/front3q/hurt/animation.json。技术错误：[]。

- 同一棕发金带小道童保留双手一柄木剑；首帧蹙眉、第二帧闭眼回缩、第三帧睁开一眼、第四帧友好恢复，受击表情可辨。
- 躯干头肩后缩与恢复可见；手指/握剑位置、护手角度、剑的视觉长度及流苏形状变化，需整段审稳定性。
- 固定足部网格中左右鞋仍保持原有透视高度差，小范围鞋底/鞋头重绘变化可见。右脚底窄带代理X范围不等于整个鞋的真实横向位移。
- 头身比例和衣袍折叠略变；未见严重裁边，但400ms受击力度和恢复至待机的过渡尚未验收。

实际查看：E:\work\lingfu-duiyi-art\delivery\animations\collectible-f01-minion-01\front3q\hurt\previews\contact-light-dark.png；E:\work\lingfu-duiyi-art\qa\continuation-20261127\tingfeng-hurt-native-boot-grid.png；E:\work\lingfu-duiyi-art\art\characters\collectible-f01-minion-01-master-v1.png

## qingzhu-enter

清单：delivery/animations/collectible-f01-minion-02/front3q/enter/animation.json。技术错误：[]。

- 棕长发青年道家Q版剑客、背负竹帽、竹纹玉绿米白金袍、双手同持一柄银剑和红穗一致。
- 第2至第3姿势实际抬起的是画面右靴，和原提示预期抬画面左侧存在差异；第4帧提剑、第5至6帧归位可辨。
- 足部网格可见靴子位置、角度及轮廓变化；剑的视觉长度和金护手/握持体积随姿势变化，需用户确认可信度。
- 原生可见轮廓底边余量部分仅6至9px，未见实际截断，但未达到提示24px余量目标。导出统一加边不修复原生余量；不应把技术1344尺寸当成原生1254余量达标。
- 元数据提示 manifest_status_key_absent：artAcceptance and userReviewConfirmed correctly mark pending; no acceptance inferred.
- 元数据提示 summarized_reference_list_not_yet_linked：Per-frame generation actual inputs/hash/view+attach declarations verified. Worker may still be finalizing per-action JSON/MD reference summary.
- 元数据提示 owned_manifest_not_yet_created：Complete art package exists; owner worker still finalizing recoverable handoff metadata.

实际查看：E:\work\lingfu-duiyi-art\delivery\animations\collectible-f01-minion-02\front3q\enter\previews\contact-light-dark.png；E:\work\lingfu-duiyi-art\qa\continuation-20261127\qingzhu-enter-boot-grid.png；E:\work\lingfu-duiyi-art\art\characters\collectible-f01-minion-02-master-v1.png

此前生成会话的参考输入与“先看后传”是对落盘证据的核验，不冒充本次亲历此前调用。没有改动美术、manifest、共享总表、验收状态或 Git。
