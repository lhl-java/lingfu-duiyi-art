# 松纹剑侍退场六帧 · 可恢复制作计划

仅新建 collectible-f01-minion-03/front3q/exit 工作组。既有 enter 文件与 owned 清单冻结；不修改 idle/hurt/attack、已验收母图、全局清单或 Git。

- 已验收身份参考：E:/work/lingfu-duiyi-art/art/characters/collectible-f01-minion-03-master-v1.png。每帧调用前重新实际 view_image 并以绝对 referenced_image_paths 输入。无未验收动作输入、其他角色或拼图。
- 六帧：降低携剑、转头、自然侧步、回望、收步、安静稳住。80/80/80/80/80/160ms 共560ms，custom:leave400ms，非循环。人物正常透明通道、全程完整可见，不淡出，不添加裸剑、第二武器或特效。
- 每帧最多2次实际生成；同一 exec 在 builtin 返回后先将原始回执、原生图及 generation sidecar 落盘，再展示。错误与中断照实记录，优先恢复同一结果。
- 原生实际尺寸照实报告。仅 alpha≤8→0（保留RGB），加45px透明边至1344；固定根 [620,1216]→[665,1261]。禁止逐帧对脚、fit、scale、平移图像、旋转、镜像、变形、复制和倒播。
- 封包提供6frames、atlas/map、timing/events、512/128明暗原速GIF、单轮HTML、联系表与脚网格，逐张真实参考记录、候选QA、review-minion03-exit-items.json与独立owned清单。全部保持candidate、userReviewConfirmed=false、Unity0。
