# 灵符对弈 · 独立美术制作

**整款游戏美术尚未完成，Unity 尚未验证。** 当前记录截点：2026-11-30T06:31:23-05:00（America/New_York）。

唯一制作仓库：`E:/work/lingfu-duiyi-art`。当前分支 `main`；成果远端 [lhl-java/lingfu-duiyi-art](https://github.com/lhl-java/lingfu-duiyi-art)（public），`origin` 已配置为 `https://github.com/lhl-java/lingfu-duiyi-art.git`。用户已授权在本仓库正常 commit、push 及补全 pull；保存在制稿、部分验收成果和必要来源证据，与整款美术验收分别记录。发布范围见 [发布约定](docs/PUBLICATION_STATUS.json)，文件清单见 [PUBLICATION_MANIFEST.json](PUBLICATION_MANIFEST.json)。实际提交与 push 结果以具体保存回执为准。

正式名“灵符对弈”，英文 Talisman Duel，稳定标识 `lingfu-duiyi`。功能源码与参照客户端尚未核验，首发范围按已记录的原创双人构筑卡牌设计假设推进；见 [内容合同](config/content-scope.json)、[玩法研究](docs/gameplay-research.md) 与 [命名依据](docs/naming.md)。

资源总表 487 行、763 个用途变体；已验收 424 行、648 个用途变体。卡图 121/121，母图 81/90，动作 23/456，特效 30/30，完整棋盘 0/6。UI 布局通过 248 状态，既有静态美术通过 181/248 状态；春节组合已通过 8/248 状态，其他状态另行验收。

## 当前批次候选

待审队列包含 9 张角色母图候选，其中 9 张来自 20261127 批。保留源图、提示词、来源链、实际输出画布及明暗底/256 像素预览；大于1344的原生画布按实际尺寸保留。视觉审核交用户；自动技术检查不能记作用户 PASS。

| 角色候选 | 源图与提示词证据 | 预览与 QA |
|---|---|---|
| 关羽 `classic-sanguo-guanyu` | [源图](classic-expansion-20261129/guanyu-master-v1/source.png) · [生成记录](records/continuation-20261127/classic-master-bridges/classic-sanguo-guanyu-source-link.json) | 预览待补 · [QA](qa/continuation-20261127/classic-sanguo-guanyu-master.json) |
| 张飞 `classic-sanguo-zhangfei` | [源图](classic-expansion-20261129/zhangfei-master-v1/source.png) · [生成记录](records/continuation-20261127/classic-master-bridges/classic-sanguo-zhangfei-source-link.json) | 预览待补 · [QA](qa/continuation-20261127/classic-sanguo-zhangfei-master.json) |
| 诸葛亮 `classic-sanguo-zhugeliang` | [源图](classic-expansion-20261129/zhugeliang-master-v1/source.png) · [生成记录](records/continuation-20261127/classic-master-bridges/classic-sanguo-zhugeliang-source-link.json) | 预览待补 · [QA](qa/continuation-20261127/classic-sanguo-zhugeliang-master.json) |
| 林冲 `classic-shuihu-linchong` | [源图](classic-expansion-20261129/linchong-master-v1/source.png) · [生成记录](records/continuation-20261127/classic-master-bridges/classic-shuihu-linchong-source-link.json) | 预览待补 · [QA](qa/continuation-20261127/classic-shuihu-linchong-master.json) |
| 鲁智深 `classic-shuihu-luzhishen` | [源图](classic-expansion-20261129/luzhishen-master-v1/source.png) · [生成记录](records/continuation-20261127/classic-master-bridges/classic-shuihu-luzhishen-source-link.json) | 预览待补 · [QA](qa/continuation-20261127/classic-shuihu-luzhishen-master.json) |
| 武松 `classic-shuihu-wusong` | [源图](classic-expansion-20261129/wusong-master-v1/source.png) · [生成记录](records/continuation-20261127/classic-master-bridges/classic-shuihu-wusong-source-link.json) | 预览待补 · [QA](qa/continuation-20261127/classic-shuihu-wusong-master.json) |
| 孙悟空 `classic-xiyou-sunwukong` | [源图](classic-expansion-20261129/sunwukong-master-v1/source.png) · [生成记录](records/continuation-20261127/classic-master-bridges/classic-xiyou-sunwukong-source-link.json) | 预览待补 · [QA](qa/continuation-20261127/classic-xiyou-sunwukong-master.json) |
| 唐僧 `classic-xiyou-tangsanzang` | [源图](classic-expansion-20261129/tangsanzang-master-v1/source.png) · [生成记录](records/continuation-20261127/classic-master-bridges/classic-xiyou-tangsanzang-source-link.json) | 预览待补 · [QA](qa/continuation-20261127/classic-xiyou-tangsanzang-master.json) |
| 猪八戒 `classic-xiyou-zhubajie` | [源图](classic-expansion-20261129/zhubajie-master-v1/source.png) · [生成记录](records/continuation-20261127/classic-master-bridges/classic-xiyou-zhubajie-source-link.json) | 预览待补 · [QA](qa/continuation-20261127/classic-xiyou-zhubajie-master.json) |

`ui-028` 的 unlocked、locked、completed、replay 四态已修正真实依赖为 enemy-01/02，保留完整画面及技术复查证据：[四态复查记录](qa/continuation-20261111/ui-028-review.json)。四态复用现有静态构图，completed/replay 为同图的两个用途；这一批也等待用户视觉审核。

本批使用宿主内置 `image_gen.imagegen`，实际 model/quality 未披露，逐图记录为未知/null。原生像素、透明补边和任何加工分别记录；角色母图不计为动作完成。

原始技术警告（保留原文）：

> Source contains neither declared sRGB chunk nor ICC; sRGB encoding remains unverified.

涉及：`classic-sanguo-guanyu`、`classic-sanguo-zhangfei`、`classic-sanguo-zhugeliang`、`classic-xiyou-sunwukong`、`classic-xiyou-tangsanzang`、`classic-xiyou-zhubajie`。

> Native nonzero alpha touches an outer edge; inspect faint residue. No alpha cleanup was applied.

涉及：`classic-sanguo-guanyu`、`classic-sanguo-zhugeliang`、`classic-xiyou-sunwukong`、`classic-xiyou-tangsanzang`、`classic-xiyou-zhubajie`。

> Source has no declared ICC or sRGB chunk; color-space encoding remains unverified.

涉及：`classic-shuihu-linchong`、`classic-shuihu-luzhishen`、`classic-shuihu-wusong`。

> Native visible-alpha margins do not meet every requested 6% margin; full art retained and master only adds 45px transparent padding per side.

涉及：`classic-shuihu-linchong`、`classic-shuihu-luzhishen`、`classic-shuihu-wusong`。

> Native nonzero alpha touches an edge; faint residue is retained, no alpha cleanup.

涉及：`classic-shuihu-luzhishen`、`classic-shuihu-wusong`。

角色动作待审记录：4 项；仅在实际文件和JSON引用存在时列入审核页，部分帧或静图不算整项完成。

特效待审记录：0 项；仅在实际文件和JSON引用存在时列入审核页，部分帧或静图不算整项完成。

棋盘待审记录：4 项；仅在实际文件和JSON引用存在时列入审核页，部分帧或静图不算整项完成。

独立物件状态待审记录：9 项；仅在实际文件和JSON引用存在时列入审核页，部分帧或静图不算整项完成。

[每张成图实际参考的绝对路径与用途](docs/actual-reference-inputs-20261127.md)

[新增经典人物逐图实际参考（含真实编辑链）](docs/classic-character-references-20261129.md)

[全部批次审核索引](records/pending-review-index.json)

[打开本批统一审核页](previews/continuation-20261127/index-v17.html)

请审核这一批。通过后再按用户确认更新视觉验收，具体返修点继续留在未完成清单。

## 接续与边界

- 角色母图仍有 9 张未验收；透明半身肖像还有 0 个用途变体未验收。
- 角色动作仍有 433 段未验收，按独立绘制关键姿势、固定画布、时序与实际速度播放合同推进。
- 透明序列特效仍有 0 项未验收，其中 0 项已有待审记录；完整棋盘仍为 0/6，背景、桌面、前景及交互物件按层验收。
- UI 仍有 67 个静态状态未验收，含专用场景、教学节点物件、牌包等依赖；候选不计完成。
- Unity 工程装配、导入/压缩、Animator/Prefab、输入和业务联调、设备显示与运行验收均未完成。

下一未验收母图：`classic-sanguo-guanyu` 关羽，总表状态 `in_review`。

完整逐项缺口见 [未完成清单](delivery/uncompleted-assets.json)、[角色母图覆盖](records/character-master-coverage.json) 和 [456 动作清单](records/character-actions.csv)。批次保存是继续制作的断点。

最新用户约束：禁止 Computer Use/CUA/sky 等 GUI 操作；视觉审核交用户。制作与技术检查通过已授权的项目内脚本和宿主生图推进，不以程序变形、静图、切片数或空映射抵动作完成。

[当前详细状态](docs/current-delivery-status.md) · [总预览](previews/index.html) · [UI预览](previews/ui/index.html) · [卡图预览](previews/cards/index.html) · [局部正式资源入口](delivery/README.md) · [正式Logo](delivery/branding/README.md) · [特效播放](previews/fx/index.html)

[总清单JSON](records/art-inventory.json) · [总清单CSV](records/art-inventory.csv) · [UI清单](docs/ui-inventory.md) · [动作生产合同](docs/action-production.md) · [资源规格](docs/resource-specifications.md) · [Unity交接](docs/unity-handoff.md)

[来源与历史关联](docs/image-reference-associations.md) · [逐图来源索引](records/image-provenance-index.json) · [规则快照](records/reference-rule-snapshot.json) · [历史边界事件](logs/boundary-incident.json) · [图像配置](config/image-generation.json) · [型号证据边界](docs/model-evidence-audit.md)。历史记录按当时事实保留，当前路径和保存授权以本页为准。


<!-- spring-festival-elements:start -->
## 春节美术元素库与执行口径（同步自 F:\work\image）

- **最高优先口径**：是**春节版**，不是春季版（路径/代号为 `spring` 时仅代表春节；绿树、桃花、明亮日景是场景环境，不能单独代表春节）。元宵元素（花灯、汤圆等）并入春节使用。
- **风格与光照约束**：整体始终以**道家 Q 版高清手绘风格**为主体，春节元素作自然适度点缀；保持明亮柔和日景，**禁止光污染**（无夜景黄昏、无过曝泛白、无刺眼霓虹光边与密集发光粒子；金玉与灯笼高光克制）。
- **功能与版面边界**：节庆装饰放在门窗、檐角、庭院、摊铺、路边、广场边缘、擂台以及 UI 标题饰边、角花、挂饰等适合位置，**不遮挡道路、交互通道、角色主体及 UI 文字与操作区域**；UI 仅在原有已确认道家 Q 版风格与标准参照基础上融入春节元素，不另起画风。人物神仙可按用途以年画、门神画、雕塑、摆件、壁画等表达。

### 1. 招财纳财类（优先）
- 金元宝、财神、财源广进、聚宝盆、摇钱树（挂满铜钱元宝）。
- 铜钱、五帝钱、方孔古钱、钱串、算盘、聚宝缸、金银锭、银元宝。
- 金蟾（三足金蟾、口衔铜钱）、貔貅（守财/聚财）、锦鲤/金鱼（金玉满堂/年年有余）、金鱼＋海棠（金玉满堂）。
- 刘海戏金蟾、马上有钱（马背驮铜钱元宝）。
- 吉语：招财进宝合体字、黄金万两、日进斗金、生意兴隆、八方来财。（金属保持哑光与克制高光）

### 2. 文字与书法吉语符号
- 福字、倒福、禄、寿、喜、囍；春联、横批、门笺（挂钱）、斗方。
- 吉星高照、五福临门、岁岁平安、万事如意、年年有余、步步高升、迎春纳福、新春大吉、阖家安康、富贵吉祥、太平有象、花开富贵。

### 3. 神仙人物
- 福禄寿三星、天官赐福、喜神、灶王爷；门神（秦琼、尉迟恭）；钟馗、送子观音、八仙、和合二仙；年年有余胖娃娃、莲年有余题材。

### 4. 瑞兽与吉祥动物
- 龙、凤凰（龙凤呈祥）、麒麟（麒麟送子）、仙鹤（松鹤延年）、喜鹊（喜鹊登梅）、狮子（舞狮、狮子滚绣球）、鹿（禄）、大象（太平有象）、蝙蝠（五福，蝠谐音福）、锦鸡（大吉）。

### 5. 吉祥花草与瓜果
- 花草：牡丹（富贵）、梅花（迎春、喜上眉梢）、莲花（连年）、水仙、腊梅、万年青。
- 瓜果：柿子（事事如意）、橘子/年桔（大吉大利）、石榴（多子）、寿桃（长寿）、佛手（福手）、葫芦（福禄）；花生、桂圆、莲子（连生贵子）。

### 6. 器物与纹样
- 如意（事事如意）、宝瓶（平安）、中国结、盘长纹、如意云纹、祥云、回纹、瓦当纹。
- 鞭炮、爆竹、红灯笼、花灯、红蜡烛、红绸结绳、短流苏；红包、利是封、压岁钱、香、供果、年糕、饺子。

### 7. 民俗物件与场景
- 舞龙舞狮、锣鼓、花灯庙会；年夜饭、饺子、年糕（年年高）、汤圆；窗花、剪纸、年画、桃符、春联、门神画、春联卷轴；十二生肖。

### 8. 组合吉祥纹样
- 柿子＋如意（事事如意）、鱼＋莲花（连年有余）、松＋鹤（松鹤长春）、瓶＋大象（太平有象）、鹿＋鹤（鹤鹿同春）。

### 9. 落地细节要点
- 门口贴**对联、春联和横批**（不是只有零散红灯笼）；擂台可铺**春节红毯**（保持通道畅通）。
- 地面可有未点燃**鞭炮串、烟花筒、礼盒及适量燃放后红纸屑**（无需爆炸浓烟或高亮火光）。
- 场景与 UI 通过春联、红绸、灯笼、招财摆件、福字窗花与年货细节形成一眼可辨的春节组合，不能只改整体色调。
<!-- spring-festival-elements:end -->


## 春节主题全状态核对

用户已要求全部界面、控件和状态继续采用道家Q版春节风格；人物保留身份与标志性道具并统一道家Q版。既有美术验收保留，新增春节统一层需要实际参考、整屏适配和全状态视觉验收，不能从旧版通过自动推定。[春节UI制作与验收计划](docs/spring-ui-theme-production.md) · [逐状态基图和制作门槛](records/continuation-20261127/spring-ui-theme-plan-v1.json)。
