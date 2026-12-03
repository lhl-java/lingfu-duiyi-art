# 初版审计历史：尚未校验PNG有效性

此目录是PNG验证前报告、owned、脚本与原origin的逐字节快照。初版将SHA/字节一致误作有效原图恢复，曾错误声称找回1份原图；该断言已被当前签名和Pillow verify/load结果推翻。该缓存全文件为0，无法解码，不是有效PNG，也不是成功找回的原图。

历史文件保留原文以便追溯，均已被同级current审计报告取代，不能据此认定图像有效或批准清理。全零负载保留为migration-recovery-20261203/corrupt-codex-cache-evidence下.bin损坏缓存证据；C文件未删除，听风当前有效源/选帧未改。
