# 定性判据表（步骤 5 必读）

> 判据全部来自源案例端到端实测（bailian-cli 2.6.2，2026-11-16，cn-beijing）。本包为蒸馏产物，本轮未用真实失败样本重测判据命中率——定性以实际报错原文优先，新发现按 SKILL.md「七、验证状态」的回写纪律补录。

## 1. 九级定性优先级

定性逐模型进行，统一写成「模型名（失败率）→ 定性」；**只看该模型最高频的错误码**，避免个别错误码掩盖整体。同时命中多级时取序号最小者：

| 优先级 | 定性 | 判据 |
|---|---|---|
| 1 | 模型名/地域不对 | 模型目录查不到（给最接近的在售模型名） |
| 2 | 欠费/服务停用 | `Arrearage` / `OUT_OF_SERVICE`（429 不是欠费） |
| 3 | 未开通 | 报错原文含 `The product is not activated` / `please confirm that you have activated`，改参数无效 |
| 4 | 权限或 API Key 不对 | `InvalidApiKey` / `AccessDenied` / 权限类错误码 |
| 5 | 音频内容不合格 | `ASR_RESPONSE_HAVE_NO_WORDS` / `have no audio`（无人声/空音频），不是调用参数问题 |
| 6 | 文件格式不支持 | `UNSUPPORTED_FORMAT` |
| 7 | 限流或额度不足 / 平台侧异常 | 429 族（`Throttling.ResourceExhausted` / `insufficient_quota` = 额度或 TPM 用尽 → 提额或 PTU；`Throttling.ServiceOverloaded` = 瞬时过载 → 退避重试、削峰；平台未返回错误码时按 429 子码构成再分：额度/token 族主导 = 额度或 TPM 用尽，超频族主导 = 瞬时过载）；5xx = 平台侧 |
| 8 | 请求参数不符 | `InvalidParameter` / `BadRequest` 且无上述语义 |
| 9 | 平台无错误明细 | 只有 400 且无错误码：WebSocket 场景给「重连并抓建连响应头与首个 error，核对 URL 里的 model 与鉴权头」；异步任务场景给「查任务详情」 |

## 2. URL 类报错先按报错原文分流

URL 类报错常挂 `InvalidParameter`/400，**先于上表 8 级定性**：

- 报错原文 `url error, please check url` = 模型类型与调用端点不匹配（多模态走 `multimodal-generation`，纯文本走 `text-generation`），**不是**文件地址错；
- `The provided URL does not appear to be valid` / `Wrong Content-Type of multimodal url` 才是文件 URL 问题，再按模型输入模态锁定字段：实时语音 → `base_url`；音频/文件 → `audio_url` / `file_urls`；视频 → `video_url`；图片 → `image_url`；纯文本 → `base_url`。

## 3. 等级与待办口径

- 失败率 ≥5% 或失败次数 ≥10,000 → alert（待办 P0）；
- 失败率 ≥1% 或失败次数 ≥100 → warning（待办 P1）；
- 其余为 info（待办 P2）；
- 偶发失败（占比 <1% 且绝对次数 <100）只在报告中作提示、不给提额建议；写入待办清单时另要求该模型 429 次数占窗口 429 总量 ≥5%。

## 4. 可执行建议的固定步序

每条建议 3–6 步：**排查范围 → 调用方 → 具体问题 → 改法 → 验证 → 参考文档**。待办清单标 owner：业务研发 / 平台运维 / 采购财务 / 阿里云技术支持。

**三条禁止**：并列猜测（"多半是未开通、参数不符或额度问题"式）；"建议关注""持续观察"这类无动作建议；把取数过程原样倒给用户。

## 5. 参考文档链接白名单（报告引用唯一来源）

建议中「参考文档」一步只从下表引用，不编造地址：

| 主题 | 链接 |
|---|---|
| 限流与配额 | https://help.aliyun.com/zh/model-studio/rate-limit |
| 错误码总览 | https://help.aliyun.com/zh/model-studio/error-code |
| 监控告警 | https://help.aliyun.com/zh/model-studio/model-telemetry |
| 用量统计与性能监控 | https://help.aliyun.com/zh/model-studio/model-monitoring |
| 免费额度 | https://help.aliyun.com/zh/model-studio/new-free-quota |
| PTU 部署 | https://help.aliyun.com/zh/model-studio/model-deployment-introduction |
| 上下文缓存 | https://help.aliyun.com/zh/model-studio/context-cache |
| 模型下线机制 | https://help.aliyun.com/zh/model-studio/model-deprecation |
| 百炼接入云监控 Prometheus/SLS | https://help.aliyun.com/zh/cms/cloudmonitor-2-0/integrate-the-model-studio-metrics-and-logs-with-cloud-monitor |
