# 《灵符对弈》Logo 资源与使用

正式名称：**灵符对弈**；英文短名 Talisman Duel；资源标识 `lingfu-duiyi`。本目录只含本独立项目 Logo、适配导出、摆放/质量预览和来源记录。未开展 Unity 接入。

**当前正式采用：[delivery/branding](../delivery/branding/README.md) 的低 Alpha 清理版。** 2026-10-29 已核实彩色散点集中在 Alpha 1–3，遂仅将三张母版 Alpha≤8置0，所有 RGB 及 Alpha>8 像素保持不变。原生尺寸浅/深底、边缘3倍检查及320像素预览已实看，达到本阶段游戏美术使用标准；见 [清理版验收](../qa/logo/logo-acceptance-clean-v1.json)。下表与旧版验收记录保留来源关系，不再作为当前正式引用。

## 当前文件

| 用途 | 文件 | 像素与来源 |
|---|---|---|
| 第一版完整组合 | [logo-horizontal-v1.png](logo-horizontal-v1.png) | 内置生成原生1774×887，RGBA；完整图形和四字。 |
| 独立字标 | [logo-wordmark-v1.png](logo-wordmark-v1.png) | 以完整组合实际附图 AI 编辑，原生1774×887，RGBA。 |
| 独立图形标志 | [logo-emblem-v1.png](logo-emblem-v1.png) | 以完整组合实际附图 AI 编辑，原生1254×1254，RGBA。 |
| 留白字标 | [logo-wordmark-padded-v1.png](logo-wordmark-padded-v1.png) | 1882×923，仅裁外透明留白再加96像素四周透明边；原画1:1，无放大。 |
| 留白图形 | [logo-emblem-padded-v1.png](logo-emblem-padded-v1.png) | 1410×1391，同上；画布增大不增加绘制细节。 |
| 横版组合 | [logo-horizontal-v2.png](logo-horizontal-v2.png) | 1920×800，独立图形与字标缩小重排；透明画布，无新增原生细节。 |
| 紧凑组合 | [logo-compact-v1.png](logo-compact-v1.png) | 1280×1280，图形在上、字标在下；缩小重排，透明。 |
| 浅底横版/紧凑版 | [横版](logo-horizontal-light-v1.png)、[紧凑版](logo-compact-light-v1.png) | 同款 Logo 叠米白平底；有背景适配板，不是透明版。 |
| 深底横版/紧凑版 | [横版](logo-horizontal-dark-v1.png)、[紧凑版](logo-compact-dark-v1.png) | 同款 Logo 叠深玉绿平底；有背景适配板，不是透明版。 |

独立字标与图形是 AI 编辑输出，保持同款图形、配色和字体身份；不能称为原组合像素完全相同的剪切分层。重组横版与紧凑版使用这两张独立母版；所有裁切/缩小/加留白/叠底均通过 Pillow 完成，没有程序擦除背景、程序重绘图案或生成假高清细节。

## 首版实看与历史待修状态（已由清理版承接）

- 四字经原生输出、浅底、深底及320像素宽的组合预览实看，可辨为“灵符对弈”；无额外标题或拉丁副标题。图形保持玉葫芦、两张符牌、太极、红穗、如意云。
- 三张内置输出均为 PNG RGBA，Alpha 最低0、最高255，背景是真透明。透明孔洞和外部留白可在深浅背景合成预览查看；没有绘入棋盘格。
- 首版原生大图轮廓局部有细小黄红色杂边/散点，旧版记录保持未通过。后续像素分析确认主要为Alpha 1–3的近透明残留；已通过独立派生处理和实际复验修正，无需额外AI调用。原始记录不改写为已清理。
- 所有版本均未在 Unity 或实际设备验证。清理后的正式Logo资源通过本阶段静态美术检查；这不表示完整UI、整款游戏美术或引擎接入完成。

检查记录：[logo-acceptance-v1.json](../qa/logo/logo-acceptance-v1.json)。总览：[深浅底与显示尺寸](../qa/logo/logo-display-review-v1.png)，320像素：[浅底](../qa/logo/logo-320px-light-v1.png) / [深底](../qa/logo/logo-320px-dark-v1.png)。这些预览按实际导出像素显示，不将浏览器拉大后的清晰度当作原生细节。

## 摆放预览

[启动](../qa/logo/logo-placement-startup-v1.png)、[登录](../qa/logo/logo-placement-login-v1.png)、[加载](../qa/logo/logo-placement-loading-v1.png) 是1920×1080**摆放示意**：使用真实 Logo 与平色背景，说明顶部/中央位置及预留区域。它们不是已经完成的启动/登录/加载整屏美术，也不替代完整 UI 设计。

## 规格与使用

机器可读规格：[logo-usage.json](logo-usage.json)。Logo 使用 Sprite Single、居中 Pivot、等比缩放，`Border Left/Bottom/Right/Top = 0/0/0/0`，**不做九宫格**。建议初验使用 Full Rect、Bilinear、无 mipmap、无有损压缩；PPU 100 为起始建议，均待 Unity 接入验证。

横版画布1920×800，左右最少64像素留白；紧凑画布1280×1280，上边64像素，其他边保留相应空隙。独立留白版本四周增加96像素透明边。界面与其他内容之间建议另留 Logo 总高的15%作为外部净空。

推荐完整横版至少480像素宽；320像素检查版本用于小尺寸评审。标题字标建议至少320像素宽，图形建议至少128像素宽。低于此尺寸优先只用图形，需另做小尺寸检查。不得非等比拉伸、切掉笔画、加边框当九宫格拉伸、修改正式名称或将画布尺寸误记为原生生成尺寸。

浅底、深底使用同一玉绿轮廓/米白字面身份，因此通常直接使用透明 PNG。背景适配板仅用于已知米白/深玉绿背景的成品展示；不要把适配板的实色背景误当透明图。

## 模型、质量与来源

三张 AI 输出旁各有 `.generation.json`，保存配置快照、实际提示词、三张实际参考图路径与哈希、返回原始路径、结果ID、原生尺寸、Alpha 与文件哈希。工具无 model/quality 选择器，`submittedParameters.model/quality` 与 `actualModel/actualQuality` 为 `null`；配置目标不等于真实返回型号已被证实。

生成时间引用返回文件的 CreationTimeUtc 并换算 America/New_York，证据类型明确为 `file_creation_time_not_service_timestamp`。完整组合旧记录中的04:00误填已更正为03:53:33.6241156-04:00并保留更正说明；服务端生成时间未披露。

每张派生 PNG 旁有 `.processing.json`，包含每个来源与哈希、裁切框、缩放系数、布局和导出尺寸，不标为新模型生成。复现命令仅执行本项目内处理：

```powershell
& 'C:/Users/luyua/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe' -B branding/build_logo_variants.py
```

该脚本不会调用模型、修复图像边缘、写回参考目录或操作 Git。下一次图像精修必须另建版本与来源记录，然后重新核验中文、透明边缘、尺寸与同款一致性。
