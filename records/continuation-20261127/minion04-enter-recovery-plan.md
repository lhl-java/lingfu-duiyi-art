# 踏云女侠入场六帧 · 独立可恢复制作计划

只新建 collectible-f01-minion-04/front3q/enter 工作组，不修改此前03全部动作、04 idle/hurt 或其他窗口文件，不操作 Git。

1. 以 inventory.sourceDesignPath 指定的本角色已验收 native 母图 E:/work/lingfu-duiyi-art/art/characters/collectible-f01-minion-04-master-v1.png 为唯一实际生成参考。每次调用前实际重新 view_image，再通过绝对 referenced_image_paths 输入。无拼图、未验收动作或其他角色输入。
2. 六个真实原画姿势：蓄势、迈步、亮相、展稳原剑与空掌、回收、ready。80/80/80/120/100/100ms 共560ms；reveal240ms，非循环。保持屏左解剖右手持单银剑、屏右解剖左手张掌、深蓝黑高马尾与金玉白花冠、绿白金裙靴及日景柔光，无背景/FX。
3. 每帧最多2次 builtin 调用；成功帧不重新生成。每次结果同 exec 先保存原图、generation 和原始回执，再展示。实际错误、中断或结果未确认需据实保留并优先恢复同一结果，不编造失败类型。
4. 实际 native 尺寸照实报告。仅将 alpha≤8 置零（保留RGB）并统一45px透明pad至1344；逻辑根 [797,1202]→[842,1247]。不逐帧修脚、fit、scale、移动/旋转/镜像/变形旧图，不复制或倒播。
5. 完成 frames、atlas/map、timing/events、512/128明暗原速GIF、单轮HTML、源与输出联系表、1:1脚网格。实际view并记录身份/体量/道具/肢体/脚点/ICC/alpha/atlas与引擎限制。
6. 逐帧记录绝对实际参考路径和用途，输出候选QA、review-minion04-enter-items.json及独立owned。保持candidate、userReviewConfirmed=false、Unity0；不编玩法或卡牌规则。
