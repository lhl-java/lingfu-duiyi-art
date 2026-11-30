# 经典人物独立扩展合同补丁（尚未应用）

用户已确认追加独立角色组并保留已通过81位；本次9位为建议首组，不代表三部作品人物全集。
此脚本只生成本JSON补丁和本说明；未改共享清单、动作合同、docs、README，未出图、未自动验收、未操作Git。

应用前仍是81母图/411动作。应用后：487资源行、763用途变体、90母图/456动作；原81母图仍通过，新增9母图与45动作均未制作/未审核。
新增动作每人 enter、idle、attack、hurt、exit；沿用既有collectible规格，建议6/4/6/4/6帧，9人共234起始关键帧。原有角色、动作、哈希、状态、证据原样保留。

卡面建议：若这组后续作为可收集卡使用，按既有结构另列9幅无框卡面原画及所需卡内静态肖像。当前未确定阵营/规则/可收集玩法，补丁未增卡图行；现有121幅卡图不变。

新增role=classic_character、scopeGroupId=classic-literature-01；复用灵侍动作模板仅为美术生产规格，不将新角色归入原60个可收集灵侍。原组与扩展组在contentScopeGroups分别统计。

机械应用：协调者先核对sourceFiles全部SHA及81母图SHA；任一变动先重跑脚本。对两个目标文件的副本按RFC6902执行documents[].operations，全部校验成功后协调写入两表。不得跳过test，不得只写其中一表。脚本没有--apply入口。

后续登记须采用支持独立经典组的工具：旧complete_character_master_inventory.py假设81实体并依赖每个角色已有卡图，旧accept_continuation_master.py强制referenceCardArt；不能直接用于这组。覆盖表及交付索引在正式应用后由协调者刷新。

稳定动作ID继续使用portrait，实际目录采用现行front3q；全身脚面锚点母图后测量，未把旧胸点坐标当成新图实测值。

| 角色 | 母图正式目标（未生成） | 动作正式目录（每人5项） |
| --- | --- | --- |
| 关羽·经典人物扩展母图 | `E:\work\lingfu-duiyi-art\delivery\characters\classic-sanguo-guanyu\master.png` | `E:\work\lingfu-duiyi-art\delivery\animations\classic-sanguo-guanyu\front3q` |
| 张飞·经典人物扩展母图 | `E:\work\lingfu-duiyi-art\delivery\characters\classic-sanguo-zhangfei\master.png` | `E:\work\lingfu-duiyi-art\delivery\animations\classic-sanguo-zhangfei\front3q` |
| 诸葛亮·经典人物扩展母图 | `E:\work\lingfu-duiyi-art\delivery\characters\classic-sanguo-zhugeliang\master.png` | `E:\work\lingfu-duiyi-art\delivery\animations\classic-sanguo-zhugeliang\front3q` |
| 林冲·经典人物扩展母图 | `E:\work\lingfu-duiyi-art\delivery\characters\classic-shuihu-linchong\master.png` | `E:\work\lingfu-duiyi-art\delivery\animations\classic-shuihu-linchong\front3q` |
| 武松·经典人物扩展母图 | `E:\work\lingfu-duiyi-art\delivery\characters\classic-shuihu-wusong\master.png` | `E:\work\lingfu-duiyi-art\delivery\animations\classic-shuihu-wusong\front3q` |
| 鲁智深·经典人物扩展母图 | `E:\work\lingfu-duiyi-art\delivery\characters\classic-shuihu-luzhishen\master.png` | `E:\work\lingfu-duiyi-art\delivery\animations\classic-shuihu-luzhishen\front3q` |
| 孙悟空·经典人物扩展母图 | `E:\work\lingfu-duiyi-art\delivery\characters\classic-xiyou-sunwukong\master.png` | `E:\work\lingfu-duiyi-art\delivery\animations\classic-xiyou-sunwukong\front3q` |
| 猪八戒·经典人物扩展母图 | `E:\work\lingfu-duiyi-art\delivery\characters\classic-xiyou-zhubajie\master.png` | `E:\work\lingfu-duiyi-art\delivery\animations\classic-xiyou-zhubajie\front3q` |
| 唐僧·经典人物扩展母图 | `E:\work\lingfu-duiyi-art\delivery\characters\classic-xiyou-tangsanzang\master.png` | `E:\work\lingfu-duiyi-art\delivery\animations\classic-xiyou-tangsanzang\front3q` |

参考图（仅建议，未实际打开或作为图像输入；本任务只准备合同，没有成图）：

- `E:\work\lingfu-duiyi-art\delivery\characters\hero-01\master.png`：建议：本项目已采用人形Q版比例、衣料与轮廓；不复制该角色脸部或装备。
- `E:\work\lingfu-duiyi-art\delivery\characters\hero-03\master.png`：建议：本项目已采用圆润长者/壮实体型、手绘材质；仅适用于相应体型。
- `E:\work\lingfu-duiyi-art\references\art\mail-ui.png`：建议：项目既有道家玉绿、米白、金饰色彩语言；这是项目历史参考，不声称与当前F盘原文件字节相同。
- `E:\work\lingfu-duiyi-art\references\art\team-ui.png`：建议：项目既有手绘边缘与服饰圆润度；这是项目历史参考，不声称与当前F盘原文件字节相同。

未使用参考拼图。后续每次出图前须实际打开匹配参考并将其作为图像输入，逐成图记录实际绝对路径、SHA与用途；优先项目已通过同类资源，明确排除《三国志11》立绘、模型及专属造型。

运行：`python scripts/prepare_classic_expansion_patch.py`；只读复核已保存补丁：`python scripts/prepare_classic_expansion_patch.py --check`。
