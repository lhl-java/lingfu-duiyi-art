# 动作参考核实记录

> 当前授权更新（2026-10-30）：用户已改为标准2D直接绘制关键帧，`motionSource=direct_ai_drawn_2d_keyframes`。以下视频路由检查为历史旧方案，不是当前动作生产前置或阻塞。当前81实体、411动作；沈青岚全身6帧普通攻击及同源卡内半身派生已有1项动作通过，剩410项未通过；派生不重复计动作，Unity验证未开始。详见 action-production.md。

核实日期：2026-10-29（America/New_York）。本文件只记录本项目实际读到的参考和工具能力，不代表已经制作动作。

## 实际来源

动作方法来源为 [agent-sprite-forge](https://github.com/0x0funky/agent-sprite-forge)。GitHub 只读 commits API 返回 `main` 的提交为 `5324342fdfab72430f4e9604f3fe427009f8596d`；完整回执在 `references/agent-sprite-forge/github-commit.json`。树 API 回执在同目录 `github-tree.json`，`truncated=false` 时可用于确认该提交的路径清单。未发现该树中的 `AGENTS.md`；本项目上级规则已读取，但其中旧制作合同不继承到本项目。

完整 clone 未成功。本项目随后通过 GitHub 官方 raw HTTP 地址、固定上述提交取得必要文档副本，存放在 `references/agent-sprite-forge/`，不是完整工具安装，也不称为完整 clone。`http-download-log.json` 记录首批 11 份请求结果；`reference-files.json` 记录正式采用的 13 份文件及 SHA-256。上游 MIT 许可证同时保存为 `LICENSE`。

实际阅读文件：

- `README.md`：母图、逐动作视频、检查、整理和导出职责及限制。
- `skills/generate2dsprite/SKILL.md`，以及 `master-still.md`、`video-handoff.md`、`action-recipes.md`、`engine-export.md`。
- `skills/video2dsprite/SKILL.md`，以及 `pipeline.md`、`sprite-set.md`、`animation-review.md`、`finishing.md`。
- `docs/known-limitations.md`。

上游版本说明为 0.4.0。采用的是固定提交文档，不将本机安装修改与上游原文当作完全相同版本。当前机器安装的技能通过本地 Windows runner 使用独立 Python 运行时；本机 `SKILL.md` 还包含本地路径适配。

## 当前可用能力

`logs/forge-doctor.json` 是本轮实际运行的只读能力检查，工具 `forge_doctor` 版本 0.4.0，时间 `2026-10-29T07:49:11.901Z`。声明的宿主能力为 `image_gen,image_edit`，其中编辑与生成均由内置 `image_gen` 工具提供；本轮工具列表没有图生视频入口。

| 项目 | 实际证据 | 结论 |
|---|---|---|
| Python | 3.12.15，`D:/luyuan/image-skills/runtime/agent-sprite-forge/.venv/Scripts/python.exe` | 本地处理可运行 |
| NumPy / Pillow / SciPy | 2.5.4 / 13.0.0 / 1.18.1 | 数值和图片后处理可用 |
| FFmpeg | 9.0.2，独立 runtime 路径 | 可处理已有视频；本轮未对真实角色动作做解码验收 |
| 内置图片 | 当前工具实际提供 `image_gen` | 静态母图可继续制作 |
| 内置图生视频 | 当前工具列表无 `image_to_video` | 不可调用 |
| xAI / BytePlus / fal 视频 | doctor 均为未配置 | 无可用视频 API 路由 |
| Grok CLI | doctor 为 MISSING | 无本地视频候选路由 |
| `routes.video` | `route=none,status=none,options=[]` | 历史视频方案缺少生成路由；当前直接2D关键帧不依赖此能力 |

doctor 的总体状态为 WARN：还提示系统 PATH 上有其他 Python，及本项目路径包含非 ASCII 字符。调用处理脚本必须使用上述独立运行时并完整引用路径。配置了密钥也不能自动覆盖本次用户对新增付费路线的授权边界；本轮没有调用 API/CLI 生成、安装工具或新增订阅。

## 本项目采用与排除

采用母图身份锁定、每动作独立来源、记录变换后统一配准、实际速度播放、明暗背景检查、逐动作人工验收。角色动作与独立技能特效分别生产。相关自定合同在 `action-production.md` 与 `animations/action-contract.json`。

不套用像素狐、示例剑士、48×64 网格、默认六动作、默认动作时长、Godot 输出或八方向。上游导出器的解析检查不证明 Unity 中的导入、播放和效果。本项目只交付 PNG、图集、映射与导入建议，不创建 Unity 工程、Animator、Prefab 或 C#。

当前动作合同列出81个实体、411个动作；沈青岚全身6帧普通攻击已完成并通过阶段美术检查（证据qa/hero01-attack-art-acceptance.json），其卡内512方固定裁切派生于2026-10-30完成并经实际速度检查（qa/hero01-attack-portrait-acceptance.json），合计仍为1/411，剩410。静态卡图、英雄母图、动作源帧、派生帧与正式动作包分别计数；继续直接2D路线，无需先解决视频入口，Unity仍待下一阶段验证。

## 边界事件

一次失败 clone 后，子目录中的 `.git` 已不在，后续 `git fetch` 向上解析到了共享仓库，输出表明共享 `FETCH_HEAD` 被更新。完整命令、工作目录、观察到与尚不确定的影响已记录在 `logs/boundary-incident.json`。没有执行 checkout、commit 或 push；本记录不宣称共享 Git 完全未动。发现后停止 Git 路线，未尝试修改共享仓库来补救，后续仅采用 HTTP 只读下载。

