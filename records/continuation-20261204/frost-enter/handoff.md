# 霜眉剑师出场 · 2026-12-04 候选交接

已补齐6张真实原生姿势，560ms：80/80/80/120/100/100ms；reveal@240ms。旧01/02沿用；03真实透明返修v2，04/05/06新画。新增内置imagegen调用4次，实际模型和质量未披露，记录null。

- 完整包：`delivery/animations/collectible-f01-minion-07/front3q/enter/animation.json`。
- 独立审核预览：`previews/continuation-20261204/frost-enter/index.html`；正式包预览有单轮PNG播放器、明暗512与128实速GIF及逐帧图。
- 逐图实际参考清单：`records/continuation-20261204/frost-enter/reference-list.md` 与 `.json`。
- 原生测量：`qa/continuation-20261204/frost-enter/enter-native-measurements.json`；原生联系表和1:1靴部网格已实际打开核对。
- 技术复核：`qa/continuation-20261204/frost-enter/enter-final-verification.json`，6帧来源/提示词/参考/回执哈希、alpha<=8与45px补边、图集切片像素、GIF帧数与时序、事件和HTML链接通过。原生1254，交付1344，固定根[677.5,1225]→[722.5,1270]，不做平移、缩放、旋转、镜像或脚底吸附。
- 当前用户验收：待审核，新增通过数0；Unity未开始，releaseReady=false，技术release blocker=0。

画面左靴原生支持点x范围2.5px/y范围2px，画面右x范围2px/y范围3px。所有原画可见内容留边均>=24px。第四帧腰扣与金链的细节形状相较相邻帧有变化，已明确提示用户在原速审核。未把技术检查当作用户通过。

第三帧的实际出图成功；保存路径解析曾错误地把输出说明中两个C路径连到一起。错误回执保留为`frame-03-receipt-before-path-correction.json`；纠正后的回执明确captureSameExec=false、receiptOriginallyWrittenSameExec=true，原图在下一exec按真实返回路径逐字节复制到E并验证SHA256=4c22d61129fb83f3130c92c520585a82f6310cbe4687f00b409969c9457cfb44。打包/核验只为这个确切源和SHA绑定显式例外，不放宽其他帧的同exec捕获检查。未把旧prepared-not-called记录改成历史成功，也没有虚构生成失败。

原旧出场03v1背景wash原图、旧计划和旧prepared记录均未覆盖。新计划v4是03的出生绑定，v5只明确04致意峰值和05回收阶段，03出生计划继续保留。只修改本角色专属文件，未动全局contract/catalogue/inventory/PUBLICATION/README或共享参考台账，未Git提交。
