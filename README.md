# 灵符对弈 · 独立美术制作


## 独立仓库与本次保存

2026-11-06 用户指定 `lhl-java`，授权按游戏名建立私有成果仓库：[lhl-java/lingfu-duiyi-art](https://github.com/lhl-java/lingfu-duiyi-art)。本仓库保存当前制作状态、已验收的部分资源与必要在制稿；整款美术和 Unity 接入仍未完成。文件范围及 SHA256 见根目录 `PUBLICATION_MANIFEST.json`，账号和范围见 [发布约定](docs/PUBLICATION_STATUS.json)。下方较早制作记录中的“待提供远端／未上传”描述属于当时状态，本节对应本次独立仓库授权；来源和验收结论继续按原记录保留。


**整款游戏美术尚未完成，未提交或Push。** 本对话唯一制作目录为 `D:/work/image/炉石卡牌独立项目_20261029_034724`。公共根目录与其他任务资料只读，所有制作和交接在本目录内完成。当前核实：2026-11-04T17:04:04.829516+00:00。

正式名“灵符对弈”，英文短名Talisman Duel，稳定标识lingfu-duiyi。以灵符召灵、施法、法器和双人回合对弈为核心；[命名依据](docs/naming.md)。用户没有功能GitHub地址，已授权按常规构筑卡牌设计原创首发范围并记录全部假设；未克隆功能源码，分支、提交、实现状态均未知。[玩法研究](docs/gameplay-research.md) · [内容合同](config/content-scope.json)。

## 当前可查看的成果

- [总预览入口](previews/index.html) · [53系统248张UI状态](previews/ui/index.html) · [121幅独立卡图](previews/cards/index.html)
- [正式Logo](delivery/branding/README.md)：透明组合、独立字标/图形、横版/紧凑版/深浅适配、应用图标与三种摆放预览。
- 通用控件33类81状态、三类卡框15状态、71图标及卡面部件用途文件、84个静态卡内肖像；均有真实文件和来源记录。
- 13张透明人物母图、9张半身肖像、2段角色动作及2项特效通过验收。 [动作包](delivery/animations/hero-01/front3q/attack/README.md) · [特效播放](previews/fx/index.html)

完整进度为478资源行及754用途变体，其中320行和532变体通过。卡图121/121，母图13/81，动作2/411，特效2/30，完整棋盘0/6。UI布局通过248张，静态美术通过181张。

## 接手续读

1. [当前真实状态与具体缺口](docs/current-delivery-status.md) · [核验JSON](qa/current-delivery-audit.json) · [本批生成证据](logs/builtin-generation-latest.json)
2. [美术总清单](docs/art-inventory.md)：[机器JSON](records/art-inventory.json)、[754行CSV](records/art-inventory.csv)。
3. [UI清单](docs/ui-inventory.md)、[248行CSV](records/ui-inventory.csv)、[静态布局与验收](qa/ui/state-layout-acceptance.json)。
4. [81实体与动作方向](docs/character-action-inventory.md)、[411行动作CSV](records/character-actions.csv)、[直接2D制作合同](docs/action-production.md)。
5. [来源与项目关联](docs/image-reference-associations.md)、[逐图索引](records/image-provenance-index.json)、[本项目图像配置](config/image-generation.json)、[型号证据边界](docs/model-evidence-audit.md)。
6. [资源规格](docs/resource-specifications.md)、[Unity下一阶段事项](docs/unity-handoff.md)、[当前局部正式资源入口](delivery/README.md)。

## 目录与边界

`references/game`功能研究资料（无源码）；`references/agent-sprite-forge`固定commit必要文档副本（clone未成功）；`references/art`实际风格参考/规则快照；`branding`Logo母版设计；`art`当前原画与状态设计；`animations`动作合同与有效来源；`delivery`按验收索引取用的正式资源；`previews/qa`预览与检查；`docs/records/config/prompts/scripts/logs`说明、来源、配置、提示词、加工与日志。

没有搭建Unity工程、C#、Animator、Prefab或业务功能。引擎显示、压缩、播放控制和业务联调留待下一阶段。新增配置与关联只写本项目，未改根README/AGENTS或共享配置；未提交、推送或发布。早期失败clone的共享Git元数据边界事件保留在 [记录](logs/boundary-incident.json)，不宣称历史完全没有Git操作。成果远端仍待用户后续提供，公共根目录不是本项目成果仓库。
