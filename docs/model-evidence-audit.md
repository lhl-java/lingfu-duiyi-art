# 图像配置目标的独立来源核验

核实日期：2026-10-29，America/New_York。仅核对本项目可采用的目标与证据强度；没有修改美术参考仓库配置，没有调用付费 API，也没有验证本机账号的 API 型号权限。

## 核验结论

现有参考配置的目标 `gpt-image-2.5-sunburst` / `max` 有直接官方依据，可以在本项目自己的统一配置中继续作为目标。最高质量目标的核实与本次宿主真实调用型号的确认是两件不同的事；**本会话内置 image_gen 没有 model、quality 选择器，实际型号与实际质量仍须逐图留为未确认，除非返回值或可信来源元数据另有披露。**

| 实际打开的官方页面 | 能证明什么 | 不能证明什么 |
|---|---|---|
| [GPT-Image-2.5 Sunburst 模型说明](https://developers.openai.com/api/docs/models/gpt-image-2.5-sunburst) | 模型存在；官方将其描述为最强图像生成与编辑模型；列出 low、medium、high、xhigh、max、auto。 | 宿主内置调用选中了这个 API 分支；本机拥有该型号 API 权限。 |
| [Images generate API Reference](https://developers.openai.com/api/reference/resources/images/methods/generate) | quality 参数明确为 Sunburst/Flare 与其 2026-09-08 快照开放 xhigh/max；size 段区分支持分辨率与实验尺寸。 | 内置 image_gen 会自动发送 max；提示词所写尺寸等于实际返回原生尺寸。 |
| [Introducing ChatGPT Images 2.5](https://openai.com/index/introducing-chatgpt-images-2-5/) | 2026-09-08发布；明确产品开放 ChatGPT、ChatGPT Work、Codex；Flare 与 Sunburst 为不同 API 分支。 | 产品公告能证明任何一张图片的实际 API 分支和质量。 |

该核验为公开文档证据，不能替代工具返回、receipt 或 C2PA。模型页实际打开处声明 video 不支持，不能把图像模型可用当作动作视频入口可用。

## 每次内置调用的如实记录

- `configSnapshot`：保存该次本项目配置的目标、核实日期与官方链接。
- `submittedParameters.model`、`submittedParameters.quality`：`null`，原因是工具没有相应参数，不能将提示词冒充真实参数。
- `actualModel`、`actualQuality`：缺少返回证据时为 `null`；写明“宿主管理，工具未披露／无可核实元数据”。
- 保留参考图、实际提示词、工具结果ID/文件路径（如有）、原生尺寸、SHA-256、时间及加工关系。输出尺寸单独记录。
- 无付费 API 路线授权时继续使用已获授权的内置入口；不能为核实型号而暗自转向收费调用。

本文件是证据核验，不是生成成功或美术验收证明。每张图的真实情况以对应逐图记录为准。
