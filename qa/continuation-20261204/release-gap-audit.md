# 灵符对弈上线美术缺项核对

结论：尚未达到整款上线美术完整度；当前可以保存和 Push 制作检查点。

| 范围 | 已通过 | 完整待审/已有材料 | 尚缺 |
|---|---:|---|---|
| 动作456套 | 92 | 3套完整候选，其中2套猪八戒需返修 | 361套无完整包 |
| 静态772用途 | 657 | 96个已有文件待审或待规格 | 19个无记录实际文件 |
| 基础UI248状态 | 181 | 18状态无未完成原画依赖，可直接目验 | 其余49状态依赖棋盘/场景等 |
| 春节UI248状态 | 248 | 248个图层组合和248张960预览均已制作，0待审 | 基础UI素材与引擎另验 |
| 春节控件81状态 | 81 | 33族81状态完整语境预览已有 | 引擎九宫格/交互另验 |
| 完整棋盘6套 | 0 | board01有四层和1920原生拼装候选 | board02-06十五个独立层尚无成品 |
| 客户端接入 | 用户另机负责 | 本库未找到Unity工程是当前事实 | 不作为本窗口美术交付等待项 |

## 合同范围

用户授权无源码情况下按常规双人回合制集换式卡牌推进；这是本项目建议首发规格，不是原作已实现功能证明。
456套是已采用首发假设下的当前正式美术任务范围，不是已实现玩法的源码证明。本审计不删减任务。3D、八方向和开放世界导航已明确不适用。

## 优先接续

1. 沿用已落盘的248春节组合、81控件语境、3套待审完整动作、9经典头像和9教学物件，按权威索引保留验收并安排其余目验。
2. 完成board01 background/table/foreground/props四层候选，核对接缝、重复环境、层序、英雄/手牌/HUD/动作边界；用户已允许1:1原生拼装。
3. 补scene01/02/04/05/06原画。scene03 v3已经修好中央云缝，剩余原生1672×941尺寸门槛不能抹去。
4. 补board02-06各table/foreground/props共15独立层；旧六张背景不抵六套完整棋盘。
5. 完成364套无完整包动作及猪八戒九齿修正，人审保留原序列证据。
6. 按最新分工交付美术、导出资源、逐文件和离线动画切片坐标QA；客户端由用户另一台电脑pull接入，本窗口不做也不等待Unity/场景/导航/导入设置。

## 现成预览入口

- `E:\work\lingfu-duiyi-art\previews\continuation-20261127\spring-ui-all-states-v1\index.html`
- `E:\work\lingfu-duiyi-art\previews\continuation-20261127\spring-control-states-v1\index.html`
- `E:\work\lingfu-duiyi-art\previews\continuation-20261127\action-overview-v23.html`
- `E:\work\lingfu-duiyi-art\previews\continuation-20261127\lesson-props.html`
- `E:\work\lingfu-duiyi-art\previews\continuation-20261127\board01-native-tiles\assembled-v1\index.html`
- `E:\work\lingfu-duiyi-art\previews\continuation-20261127\board01-native-tiles\slot-probe-v2\index.html`

逐项静态缺项、所有456动作的当前文件核对、UI依赖解锁数量及输入SHA见同目录 release-gap-audit.json。
本次只写此审计及专属脚本；未改清单、源图、验收、Git分支或索引。
