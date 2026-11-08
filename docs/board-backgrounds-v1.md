# 六棋盘背景首批记录

本批实际通过内置 `image_gen` 分别生成六张原创场景背景，每张独立调用，原样复制到本项目 `art/scenes/`。实际附上 `references/art/mail-ui.png` 和 `team-ui.png` 作为画风参考，没有借用其中 UI 结构、文字、人物或夜景。generate2dmap 的场景画布、镜头和背景职责用于本批规划；没有调用其 API/CLI 路由，也没有程序绘制场景替代生图。

| 编号 | 场景 | 原生文件 |
|---|---|---|
| board-01 | 天游道院 | `art/scenes/board-01-background-v1.png` |
| board-02 | 桃溪渡 | `art/scenes/board-02-background-v1.png` |
| board-03 | 竹海丹房 | `art/scenes/board-03-background-v1.png` |
| board-04 | 云台雷阁 | `art/scenes/board-04-background-v1.png` |
| board-05 | 霜松剑坪 | `art/scenes/board-05-background-v1.png` |
| board-06 | 太虚星坛 | `art/scenes/board-06-background-v1.png` |

每图旁有独立 `.png.generation.json`，实际提示词在 `prompts/board-XX-background-v1.txt`。来源记录包含配置快照、实际参考哈希、宿主结果文件、像素尺寸和文件哈希；工具没有型号或质量选择器，实际型号与质量为 `null`（未确认）。本批目标配置与主项目一致，不能把目标型号写成实际返回证明。

全部实际输出为 **1672×941**，接近 16:9；低于提示词请求的原生 1920×1080。文件未做放大、裁切、拼接或增强。背景保留为当前有效成图，不能据此宣布1920原生规格已通过。若正式最低规格坚持1920×1080，需要取得足够原生输出后另行验收。

已实际查看每张生成图：共同保持日景、玉绿和象牙米白、暖金小饰、圆润手绘、安静的中央石面。主题差异位于外围环境。没有人物、卡牌、界面文字、按钮或槽位；较小石缝、材质与外围树影属于原画内容。完整14灵侍、上下英雄与完整HUD的布局叠放尚未验证。

这六张只完成静态背景图，不等于六套完整棋盘资源。独立前景、道具、牌桌分层、可交互装饰、动画、VFX与完整UI仍按总清单单列未完成。无开放世界地图、碰撞、导航或旧项目4K分块合同；本批也未创建Unity场景、C#、Prefab或Animator。

检查明细在 `qa/board-backgrounds-v1.json`，原生图浏览页在 `previews/board-backgrounds-v1.html`。文件可解码、哈希和提示词完整性是技术检查；基本风格与留白已查看；原生最小尺寸、完整卡牌叠放和Unity运行尚未通过，正式棋盘包验收数量为0。
