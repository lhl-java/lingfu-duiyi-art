# 《灵符对弈》正式 Logo 图像交付

当前采用版本：2026-10-29低 Alpha 清理版。中文正式名“灵符对弈”，英文短名 Talisman Duel，资源标识 `lingfu-duiyi`。

本包图像通过本阶段静态美术检查；Unity 导入与设备显示留待下一阶段。这里的 Logo 通过不代表全部游戏美术完成。

## 正式使用文件

| 文件 | 用途 | 像素/透明 |
|---|---|---|
| [logo-horizontal.png](logo-horizontal.png) | 横版组合，优先用于横屏UI | 1920×800 RGBA透明，独立组件缩小重排 |
| [logo-compact.png](logo-compact.png) | 紧凑上下组合 | 1280×1280 RGBA透明，独立组件缩小重排 |
| [logo-wordmark.png](logo-wordmark.png) | 独立四字字标，96像素透明边 | 1870×826 RGBA，源绘制像素1:1保留 |
| [logo-emblem.png](logo-emblem.png) | 独立葫芦/符牌/太极图形，96像素透明边 | 1329×1306 RGBA，源绘制像素1:1保留 |
| [logo-horizontal-clean-v1.png](logo-horizontal-clean-v1.png) | 原始一体组合的原生画布清理版 | 1774×887 RGBA，未缩放 |
| [logo-wordmark-clean-v1.png](logo-wordmark-clean-v1.png) | 独立字标的原生画布清理版 | 1774×887 RGBA，未缩放 |
| [logo-emblem-clean-v1.png](logo-emblem-clean-v1.png) | 独立图形的原生画布清理版 | 1254×1254 RGBA，未缩放 |
| [浅底横版](logo-horizontal-light.png) / [深底横版](logo-horizontal-dark.png) | 已知背景的展示适配板 | 1920×800，背景实色不透明 |
| [浅底紧凑版](logo-compact-light.png) / [深底紧凑版](logo-compact-dark.png) | 已知背景的展示适配板 | 1280×1280，背景实色不透明 |

## 透明边缘清理与来源

原图极低 Alpha 中残留了鲜红/鲜黄 RGB。实测字标3897个近纯红像素全部Alpha≤3；3848个近纯黄像素中3847个Alpha≤3，另一个主体金边像素保留。因此采用保守统一规则：**仅将 Alpha≤8 改为0；所有 RGB 字节、所有 Alpha>8 像素完全保留。** 没有按颜色擦除、形态腐蚀、模糊、描边、补画或主体裁切。

三张原生画布分别清理50544、18336、14787个原本非零的低 Alpha 像素。原生尺寸保持不变；最高移除不透明度约3.14%。横版和紧凑版只是裁透明外边/缩小/重排，不声称新模型生成或原生1920/1280的新增绘制细节。独立字标与图形加大画布仅增加透明留白。

每张PNG旁的 `.processing.json` 记录来源图片、哈希、源生成记录、阈值、变更像素数、RGB与Alpha保留核验及实际导出操作。三张AI原图的实际型号/质量仍未由工具披露，记录为null；本次清理没有调用模型，不更改旧模型或生成时间记录。

## 实际检查

已通过 `view_image` 实看三张清理母版各自的原生尺寸浅底/深底组合，共6张；另实看字标上轮廓和图形下云纹的3倍最近邻放大前后图，以及320像素横版浅/深底。中文四字可辨，装饰与完整笔画保留，云纹/葫芦/符牌/红穗无主要截断；在这些背景与目标显示尺寸下未见先前显眼彩色散点或实色背景残留，柔边与主体尺度稳定。

检查范围是游戏可用的静态美术标准，不宣称任意底色、任意放大倍数或任意引擎压缩下无瑕。证据：[验收JSON](../../qa/logo/logo-acceptance-clean-v1.json)、[量化记录](../../qa/logo/logo-alpha-cleanup-metrics.json)、[字标边缘](../../qa/logo/logo-wordmark-edge-before-after-3x.png)、[图形边缘](../../qa/logo/logo-emblem-edge-before-after-3x.png)、[320浅底](../../qa/logo/logo-clean-320px-light.png)、[320深底](../../qa/logo/logo-clean-320px-dark.png)。

## 使用与后续验证

Logo 等比缩放，不使用九宫格；Border Left/Bottom/Right/Top均为0。建议 Sprite Single、Pivot(0.5,0.5)、Full Rect、Bilinear、开启Alpha透明、关闭mipmap，初验禁用有损压缩。PPU100只是UI初验建议，实际 Canvas/设备合同在Unity接入时确认。外部净空建议至少为组合总高15%；完整横版推荐≥480像素宽，320像素可辨；独立字标推荐≥320像素，图形推荐≥128像素。

原图形与字标是两次AI编辑派生，保持同款设计，不能称像素完全相同的矢量分层。首次整合的完整一体版可用于需要最紧密结合的标题，重组版用于独立布局。不得非等比拉伸、裁掉字笔、把加透明留白或重排称作原生高清生成。

当前启动/登录/加载摆放预览为 [启动](placement-startup.png)、[登录](placement-login.png)、[加载](placement-loading.png)，均1920×1080，采用当前UI设计图中的实际Logo位置；对应 `qa/logo/placement-acceptance.json`。这些仅通过Logo摆放范围检查，专用场景原画和完整界面美术仍有缺口；Unity实屏放置待验证。早期平底 `qa/logo/logo-placement-*.png` 是历史布局示意。机器规格见 [logo-usage.json](logo-usage.json)。

应用图标为 [app-icon.png](app-icon.png)，1024方，由已通过图形降采样叠玉绿色实底派生，另附512/256/128/64方版本；不是新模型生成，也不是透明图标。真实小尺寸检查见 `qa/logo/app-icon-sizes.jpg`，平台裁圆与打包留待下一阶段。

复现清理与派生（只处理项目内文件，不调用模型，不操作Git）：

```powershell
& 'C:/Users/luyua/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe' -B branding/clean_logo_alpha.py
```
