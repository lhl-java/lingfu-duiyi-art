# 唐僧静态母图候选 · 接续说明

本包是新增古典人物组的原创Q版唐僧候选，状态 `pending_user_review`。不替换项目已通过81位，不更改共享inventory、action-contract或验收统计。

- `source.png`：内置图像工具实际返回的1254×1254 RGBA原图，字节未改。
- `master.png`：1344×1344，仅四边+45px透明补边，原图像素1:1完整保留，未清理Alpha。
- `source.png.generation.json`、`generation-receipt.json`、`invocation.json`、`prompt.txt`：真实调用与来源。
- `references.json` / `references.md`：逐图实际输入绝对路径、用途和SHA。
- `master.png.processing.json`、`qa.json`：技术检查与来源加工记录；不授予视觉PASS。
- `preview.html`、`light-dark-512.png`、`light-dark-256.png`：明暗底原生/缩小审阅。
- `package_candidate.py`：仅此包的确定性打包逻辑；拒绝覆盖已打包候选，不生成绘画、不写共享表。

仅生成1张唐僧。尚未制作此角色的卡内肖像、动作帧、图集或引擎资源。需用户审阅身份、造型、比例、完整武器、手部和边缘；后续动作需另量本角色脚点与身体基准，不沿用其他角色根节点。实际model/quality未知，不推断；未走付费API/CLI。保留原生内置输出的嵌入来源信息；补边衍生不冒称原始签名。

唐僧补充：保持佛门袈裟、法冠、锡杖与慈和青年身份。`source-v1.png`为实际初稿，头后光晕不符合要求，完整来源另存v1文件。当前`source.png`是一次真实AI针对性编辑的v2，已去掉大面积头后光晕；原像素未经程序抠图。肩侧衣带附近的小块浅色区域仍列为视觉审阅疑点，不授予最终PASS。
