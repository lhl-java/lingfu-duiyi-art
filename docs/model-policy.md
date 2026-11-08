# 本项目图像入口与证据

唯一默认设置为 [config/image-generation.json](../config/image-generation.json)，源自只读参考配置。2026-10-29 已实际查阅官方 Sunburst 型号页、图像提示指南及 Images generate 参数说明，保持配置目标并更新本项目核实日期；未修改共享配置。

- https://developers.openai.com/api/docs/models/gpt-image-2.5-sunburst
- https://developers.openai.com/api/docs/guides/image-prompting
- https://developers.openai.com/api/reference/resources/images/methods/generate

当前 `image_gen.imagegen` 提供 prompt、referenced_image_paths、num_last_images_to_include、transparent_background，不提供型号、质量或尺寸选择器。逐图 actualModel/actualQuality 为 null，原因“宿主管理，工具未披露”。desired size 仅为提示词目标。实际像素由文件检查确认，不上采样冒充原生清晰度。

每张图旁保存 .generation.json，记录配置历史快照、真实参数、输入参考哈希、完整提示词路径、时间、返回路径、像素及SHA256。裁切/重排/缩小/合成以 .processing.json 追溯；不得标为新生成。每次调用前重读原有AGENTS、执行策略、本项目配置。内置工具可按当前用户授权使用；API/CLI和新增收费路线未获授权。

工具托管缓存保存位置不属于本项目主动输出路径；项目引用的图像必须复制入本项目目录并登记。正式文件和当前有效在制稿保留；缺失、失败与待验收都不能算通过。
