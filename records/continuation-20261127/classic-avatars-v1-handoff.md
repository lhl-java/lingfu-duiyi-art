# 九经典人物静态头像候选交接

项目：`E:/work/lingfu-duiyi-art`。本组新做9项头像、18张PNG，没有新AI、重绘脸或新增身份；未执行Git/index操作，交由项目主写入者保存。原经典母图包和冻结的松纹剑侍ATTACK包未修改。

## 审核入口

- `previews/continuation-20261127/classic-avatars-v1/index.html`
- `records/continuation-20261127/review-classic-avatars-v1-items.json`（9项）
- `records/continuation-20261127/classic-avatars-v1/reference-source-list.md` / `.json`
- `qa/continuation-20261127/classic-avatars-v1-candidate.json`
- `qa/continuation-20261127/classic-avatars-v1-visual-observation.json`
- `records/continuation-20261127/classic-avatars-v1/final-audit.json`
- `records/continuation-20261127/classic-avatars-v1-owned-files.json`（精确备份归属，自身排除）

## 派生与适用性

9位为关羽、张飞、诸葛亮、林冲、武松、鲁智深、孙悟空、猪八戒、唐三藏（项目canonical name唐僧）。名单和native/formal源链直接核自当前inventory、action contract及SHA绑定的用户通过receipt。每张派生前实看对应正式已验收母图、native像素源与同类hero01透明头像参照。

每位使用各自native的唯一人工方形crop，统一512RGBA及128RGBA输出；等比512scale范围[0.5389473684210526, 0.7314285714285714]，全程scale<=1。沿用现有透明上半身协议：alpha<=8统一清零，预缩放RGB保持，premultiplied Lanczos降采样；无圆形蒙版、底板、重绘、拉伸、镜像。所有PNG都有processing sidecar，含原acceptedMaster/native SHA、crop XYWH、scale与全部实际打开绝对输入路径/用途。

只适用于既有原单front3q静态头像/UI视窗。胸口、下身、外侧兵器/飘带/卷尾按各自记录有意截断，全貌由已验收全身母图保留。没有编造新卡牌、faction、技能、规则、3D或朝向；不完成45项经典角色动作。每张头像仍candidate，userReviewConfirmed=false，Unity未开始；90位母图接受状态不受此派生影响。

已实看全部512/128明暗contact：头冠、毛发、猪耳、猴脸双耳、关羽长须完整；细节和各角色脸部尺寸差异已逐图记在视觉观察中。原生/正式/生成链与原包sourceChain全部核验，未改变来源字节。

## 逐图实际来源及参考

完整逐图绝对路径/用途/历史AI参考链见 reference-source-list.md。每项512/128的唯一原始像素输入就是该项native，正式已验收母图提供身份接受依据，既有hero01头像仅为透明和上半身视窗协议参照，不做合成。母图原imagegen实际参考是历史记录链接，本次没有重新提交。无拼图。

## QA警告完整原文

```json
[
  {
    "id": "static_avatar_user_review_pending",
    "value": "Nine512 crops and128 previews are new candidates; mother approval does not automatically approve avatar composition.",
    "threshold": "Each avatar needs explicit human acceptance.",
    "files": [
      "delivery/characters/classic-sanguo-guanyu/portraits/candidates-v1/avatar-512.png",
      "delivery/characters/classic-sanguo-zhangfei/portraits/candidates-v1/avatar-512.png",
      "delivery/characters/classic-sanguo-zhugeliang/portraits/candidates-v1/avatar-512.png",
      "delivery/characters/classic-shuihu-linchong/portraits/candidates-v1/avatar-512.png",
      "delivery/characters/classic-shuihu-wusong/portraits/candidates-v1/avatar-512.png",
      "delivery/characters/classic-shuihu-luzhishen/portraits/candidates-v1/avatar-512.png",
      "delivery/characters/classic-xiyou-sunwukong/portraits/candidates-v1/avatar-512.png",
      "delivery/characters/classic-xiyou-zhubajie/portraits/candidates-v1/avatar-512.png",
      "delivery/characters/classic-xiyou-tangsanzang/portraits/candidates-v1/avatar-512.png"
    ]
  },
  {
    "id": "intentional_bust_and_equipment_viewport_crop",
    "value": "Lower body and outer weapon/ribbon/tail sections are intentionally clipped according to per-avatar crop notes; complete equipment remains in accepted masters.",
    "threshold": "Use as static UI avatar viewport only; do not replace full-body art or claim new direction/action.",
    "files": [
      "delivery/characters/classic-sanguo-guanyu/portraits/candidates-v1/avatar-512.png",
      "delivery/characters/classic-sanguo-zhangfei/portraits/candidates-v1/avatar-512.png",
      "delivery/characters/classic-sanguo-zhugeliang/portraits/candidates-v1/avatar-512.png",
      "delivery/characters/classic-shuihu-linchong/portraits/candidates-v1/avatar-512.png",
      "delivery/characters/classic-shuihu-wusong/portraits/candidates-v1/avatar-512.png",
      "delivery/characters/classic-shuihu-luzhishen/portraits/candidates-v1/avatar-512.png",
      "delivery/characters/classic-xiyou-sunwukong/portraits/candidates-v1/avatar-512.png",
      "delivery/characters/classic-xiyou-zhubajie/portraits/candidates-v1/avatar-512.png",
      "delivery/characters/classic-xiyou-tangsanzang/portraits/candidates-v1/avatar-512.png"
    ]
  },
  {
    "id": "source_color_encoding_unverified",
    "value": "Nine native master sources contain no declared ICC/sRGB profile; this derivative makes no profile or color-space verification claim.",
    "threshold": "Unity color sampling and import remain not_started.",
    "files": [
      "classic-expansion-20261129/guanyu-master-v1/source.png",
      "classic-expansion-20261129/zhangfei-master-v1/source.png",
      "classic-expansion-20261129/zhugeliang-master-v1/source.png",
      "classic-expansion-20261129/linchong-master-v1/source.png",
      "classic-expansion-20261129/wusong-master-v1/source.png",
      "classic-expansion-20261129/luzhishen-master-v1/source.png",
      "classic-expansion-20261129/sunwukong-master-v1/source.png",
      "classic-expansion-20261129/zhubajie-master-v1/source.png",
      "classic-expansion-20261129/tangsanzang-master-v1/source.png"
    ]
  },
  {
    "id": "Unity_runtime_unverified",
    "value": "512/128 PNG/contact/HTML files exist and are technically checked; no GUI/browser/Unity runtime verification occurred.",
    "threshold": "Actual runtime sampling/masking/integration remains not_started.",
    "files": [
      "delivery/characters/classic-sanguo-guanyu/portraits/candidates-v1/avatar-512.png",
      "delivery/characters/classic-sanguo-zhangfei/portraits/candidates-v1/avatar-512.png",
      "delivery/characters/classic-sanguo-zhugeliang/portraits/candidates-v1/avatar-512.png",
      "delivery/characters/classic-shuihu-linchong/portraits/candidates-v1/avatar-512.png",
      "delivery/characters/classic-shuihu-wusong/portraits/candidates-v1/avatar-512.png",
      "delivery/characters/classic-shuihu-luzhishen/portraits/candidates-v1/avatar-512.png",
      "delivery/characters/classic-xiyou-sunwukong/portraits/candidates-v1/avatar-512.png",
      "delivery/characters/classic-xiyou-zhubajie/portraits/candidates-v1/avatar-512.png",
      "delivery/characters/classic-xiyou-tangsanzang/portraits/candidates-v1/avatar-512.png"
    ]
  }
]
```
