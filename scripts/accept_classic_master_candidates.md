# 九张经典人物静态母图：真实人审后的采用入口

此说明配套 `scripts/accept_classic_master_candidates.py`。2026-11-30 已收到用户明确回复“这 9 张新增角色母图全部通过”，并按独立静态母图范围完成采用；原81位与当时已通过30套动作均保留，原始180个包文件和所有图片字节未改。实际回执见 [received-nine-classic-masters-reply.json](../records/user-reviews/20261130/received-nine-classic-masters-reply.json)。当前母图90/90通过；45段新增动作仍需制作和另审。脚本会拒绝重复覆盖这次验收。以下保留采用入口的操作说明和字段规范，不作为新的审批证据。

## 必须先有真实回复

由主窗口在用户实际看过九图审核页并明确批准全部九张静态母图后，将收到的原文、真实问题标识和观察时间记录为一个新的回执 JSON。不得把下面的占位模板直接存成审批证据，不得补写没有发生的回复。若用户只批准一部分、要求修改或表达不明确，本脚本拒绝整批采用，应继续保留待审状态。

人审范围仅为 `static_character_master_identity_and_silhouette_only`。45 段动作、卡面、玩法、色彩编码、Unity 接入和整款游戏完成度均没有随此批准。此组不要求已有卡面。

审批问题应明确链接以下真实文件，说明范围为九张当前母图，并列出关羽、张飞、诸葛亮、林冲、武松、鲁智深、孙悟空、猪八戒、唐僧。`questionItemId` 必须来自该实际提问，`userQuestion` 保存该提问原文，`userQuote` 保存实际用户答复原文。`messageId` 未知时用 `null`；不得发明消息服务时间。

- 审核快照：`E:/work/lingfu-duiyi-art/records/continuation-20261127/classic-master-overview.json`
- 快照 SHA256：`1154d6bbb099e694960beacf801953c12947649366fbaf66800b20bf67d9d0f9`
- 审核页面：`E:/work/lingfu-duiyi-art/previews/continuation-20261127/classic-master-overview.html`
- 页面 SHA256：`9e054f3e7b33586e66645f083801fde0954800933591eb832a969c613815a952`

字段结构如下。含 `<...>` 的字段必须由真实收到的当前聊天证据替换；这只是文档模板，不是人审记录。时间为记录者实际观察到批准回复的带时区 ISO 时间，且必须晚于审核快照及各候选 QA 的建立时间。

```json
{
  "schema": "lingfu-duiyi.human-classic-master-batch-review.v1",
  "source": "user_message_in_current_chat",
  "reviewerType": "human_user",
  "decision": "approved_all_nine_static_masters",
  "explicitUserConfirmation": true,
  "scope": "static_character_master_identity_and_silhouette_only",
  "userQuote": "<实际收到的用户批准原文>",
  "userQuestion": "<实际发送的九图静态母图审核问题原文>",
  "questionItemId": "<实际审核问题的标识>",
  "messageId": null,
  "observedAt": "<实际观察记录时间，含时区>",
  "timestampEvidence": "recorded_observation_time_not_message_service_time",
  "reviewedOverview": {
    "path": "records/continuation-20261127/classic-master-overview.json",
    "sha256": "1154d6bbb099e694960beacf801953c12947649366fbaf66800b20bf67d9d0f9"
  },
  "reviewedPage": "previews/continuation-20261127/classic-master-overview.html",
  "reviewedPageSha256": "9e054f3e7b33586e66645f083801fde0954800933591eb832a969c613815a952",
  "candidates": [
    {
      "entityId": "classic-sanguo-guanyu",
      "file": "classic-expansion-20261129/guanyu-master-v1/master.png",
      "sha256": "3a2a5956bb7a0385e836c1ada72660de7fba2dd00541944dfd0136a1a57608bc"
    },
    {
      "entityId": "classic-sanguo-zhangfei",
      "file": "classic-expansion-20261129/zhangfei-master-v1/master.png",
      "sha256": "2366cc0c47811c5e0124d49c9429722152ba4cf68be61423238afd6c911b6403"
    },
    {
      "entityId": "classic-sanguo-zhugeliang",
      "file": "classic-expansion-20261129/zhugeliang-master-v1/master.png",
      "sha256": "ce107268f063d8761b7f3a291548f53cbf54b310de61ccab5d77fb1a3edd34f4"
    },
    {
      "entityId": "classic-shuihu-linchong",
      "file": "classic-expansion-20261129/linchong-master-v1/master.png",
      "sha256": "e88c8c53dff8f118b8aff26eac510ef9fc86762cee915cf67fde610e2ee7aebf"
    },
    {
      "entityId": "classic-shuihu-wusong",
      "file": "classic-expansion-20261129/wusong-master-v1/master.png",
      "sha256": "bbdaf45487e90c26dbf2650168796f02a3397c31e17cb73f656c22acef1dd091"
    },
    {
      "entityId": "classic-shuihu-luzhishen",
      "file": "classic-expansion-20261129/luzhishen-master-v1/master.png",
      "sha256": "d1a13a758b90bb5222bb24728b60b389ad9d58f6128a6a00cae29b169c6672a9"
    },
    {
      "entityId": "classic-xiyou-sunwukong",
      "file": "classic-expansion-20261129/sunwukong-master-v1/master.png",
      "sha256": "46da1647e507694db863140be42c19bdd11e1d93f907a7ca1efdfccae17ac5be"
    },
    {
      "entityId": "classic-xiyou-zhubajie",
      "file": "classic-expansion-20261129/zhubajie-master-v1/master.png",
      "sha256": "9fdc47b6186cba168b730f42e3692d4545b48f59f5547df0032e5c22212dfe40"
    },
    {
      "entityId": "classic-xiyou-tangsanzang",
      "file": "classic-expansion-20261129/tangsanzang-master-v1/master.png",
      "sha256": "0b944a82e0c1d7658d5c4c873d084f69bd774d1d9630d2f01070d2ad04ab72df"
    }
  ]
}
```

脚本按集合验证以上九个完整 `entityId/file/sha256` 对象，拒绝缺少、重复、多出或更换的对象。快照、页面、171 个 manifest 成员、9 个原包 manifest、实际生成提示词/输入参考/调用参数/返回记录、编辑历史和桥接记录均再次核对。JSON 字段检查无法证明用户真的发过消息，真实回复来源仍由记录者核对；不得用合成测试数据执行实际采用。

## 调用

以下 `RECEIVED-APPROVAL.json` 是已经根据真实回复建立的回执路径占位名称，脚本不会生成它。所有命令在 `E:/work/lingfu-duiyi-art` 执行。

```powershell
python -B scripts/accept_classic_master_candidates.py --human-review records/user-reviews/RECEIVED-APPROVAL.json
```

默认只读：预检全部内容并在内存中生成拟写字节，输出 `written: false`，不会建立目录、临时文件或逐图证据。缺少 `--human-review`、回执不存在或内容不合格均硬拒绝。主窗口审阅预检结果后，只有在真实人审回执存在时才执行：

```powershell
python -B scripts/accept_classic_master_candidates.py --human-review records/user-reviews/RECEIVED-APPROVAL.json --apply
```

采用过程先准备全部写入字节并再次校验全部依赖，再替换文件；写入失败则回滚既有文件并删除本次新建证据。重复采用、部分已采用或不同 SHA 均明确拒绝，避免覆盖已有审批。若任何快照或桥接证据变更，应先明确处理并重新向用户提供实际版本，不得改旧审批以迁就新图。

## 实际采用的写入范围

- 9 份新逐图人审证据：`records/user-reviews/classic-master-adoption/<批量回执SHA前16位>/<entityId>.json`。每份均为 `decision=approved`，绑定实际图像路径/SHA、原批量回执路径/SHA及实际问题/答复，供 `check_user_review_batch.py` 现有新 accepted static 检查读取。
- 9 份规范源图桥接、9 份规范 processing、9 份顶层 QA：只追加采用元数据并传播新的 `generationRecordSha256`/`processingRecordSha256`。原始生成记录仍按原 SHA 绑定。
- `records/art-inventory.json`：仅九张母图行/default 变体采用及相关静态接受计数。实际正式路径指向原包 `master.png`，旧合同目标分别保存在 `originalFormalOutputPath`/`originalOutputPath`，因此 `formalFileExists=true` 与实际文件一致。
- `animations/action-contract.json`：9 实体变为 `accepted_master_identity`，原 `candidateMaster` 保留为 `reviewedCandidate`；45 动作仅填充确切 `approvedMaster` 并移除 `approved_character_master_missing`。不修改任何动作的完成状态、实际帧数、时长、锚点、RGBA 序列、模型或质量字段。

原 81 张母图、原 81 实体、其他库存行及全部已有动作记录按值保留，母图文件逐个重新核对 SHA。原有 13 段已通过动作保持完整；若此前新增了其他已通过动作，也同样保留。不会调用旧的卡面依赖采用器，不创建卡面，不复制或移动图像。原生 1254×1254 RGBA 到 1344×1344、每边 45px 透明补边、1:1 像素检查使用已存在的完整原包核验器；不做清边或色彩转换，实际模型/质量保持 `null`。

九个独立原包的 171 个 manifest 成员和 9 个 manifest 共 180 文件全部钉住并保留原字节；旧 overview JSON/HTML 和逐图参考报告也保留。采用后的规范元数据明确注明：原包和页面是审批前历史快照，包内 `pending` 状态不应被当作当前规范采用状态。

采用后，主窗口可按现有分工运行 `prepare_user_review.py --batch-date 20261127` 生成新的待审页版本，再运行 `check_user_review_batch.py --batch-date 20261127`。应使用新队列；旧队列/经典九图快照是不可改写的审批证据。此采用器不自行刷新总页、Git 提交或 Push，游戏整体完成标记保持 `false`。

## 本次验证

脚本未执行 `--apply`，未建立任何审批回执或逐图人审证据。使用 `python -B` 完成源码编译、16 项纯内存拒绝条件、缺回执/不存在回执拒绝测试；只读预检通过九原包、180 个原包文件、294 个依赖、90 实体/456 动作以及原 13 段已通过动作。此技术结果不等同于用户视觉通过。
