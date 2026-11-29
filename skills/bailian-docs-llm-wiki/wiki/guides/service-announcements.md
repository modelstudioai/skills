# service announcements

服务公告（Service Announcements）是百炼平台面向开发者发布的、影响 API 行为、计费模型、功能可用性或基础设施的正式变更通知。所有公告均按发布日期倒序排列，涵盖模型升级、产品下线、调价、网关/域名变更、SLA 调整等关键事件。开发者需定期查阅以确保集成稳定性与合规性。最新公告可直接在控制台或通过 [原文标题](../../raw/product-updates/service-announcements/product-announcements.md) 获取完整列表。

## 支持的模型/功能

公告覆盖以下核心能力范围：
- **模型生命周期管理**：包括 Qwen 系列（如 `qwen3-max`、`Qwen3-VL-Rerank`、`Qwen3.8-Max`）、DeepSeek-V4 系列（如 `DeepSeek-V4.1-Flash`、`DeepSeek-V4-Pro`）、GLM-5 系列（如 `GLM-5.2 Fast mode`）、GTE-RERANK 等模型的上线、升级、降价、涨价及下线；
- **MCP 相关服务**：MCP 广场工具（如 WebParser、天气通）、联网搜索组件、夸克搜索组件等的下线或商业化调整；
- **基础设施与路由**：智能路由入口变更、北京地域公网出口 IP 扩容、美国（弗吉尼亚）业务空间部署模式变更、DashScope 域名维护等；
- **配套能力**：Token Plan 套餐调整、PTU（预置吞吐）能力升级、知识库 Metadata 抽取计费变更、记忆库商业化、Managed Agents 商业化等。

> **注意**：部分历史主线/快照模型存在多轮下线通知（如 `announcement-118344`、`announcement-118177`、`announcement-118434`），但 [原文标题](../../raw/product-updates/service-announcements/product-announcements.md) 中 `2026-07-06` 的「部分老旧模型延期下线通知」（`announcement-118420`）明确推迟了原定下线时间，实际生效以该延期公告为准。

## 关键参数

公告本身不定义运行时参数，但涉及以下影响调用的关键上下文字段：
- **`model` 名称**：必须与公告中指定的模型标识完全一致（如 `qwen3.5-72b-chat` 已下线，不可再用于 `/v1/chat/completions`）；
- **`region`**：地域变更直接影响 endpoint 可用性（如 `2026-10-28` 北京 IP 扩容、`2026-09-16` 美国弗吉尼亚部署变更）；
- **`endpoint` / `domain`**：`2026-09-20` 起 DashScope 域名进入维护状态，`2026-08-05` 起启用业务空间专属推理域名，旧域名将逐步失效；
- **`pricing tier` / `plan`**：Token Plan 个人版（`announcement-118815`）、Coding Plan Lite（`announcement-118175`）、Qwen3-VL-Rerank 单独计费（`announcement-118607`）等均需匹配对应套餐权限；
- **`service type`**：区分 `MCP`、`RAG`、`Agent`、`ASR` 等服务类型，例如 `2026-03-27` 星尘知识库迁移后，原 RAG 接口路径与计费归属已变更。

## 使用方式

- **获取最新公告**：访问控制台「服务公告」页，或直接查阅 [原文标题](../../raw/product-updates/service-announcements/product-announcements.md)；
- **订阅变更**：在百炼控制台「账号设置 > 订阅通知」中开启「产品公告」邮件/站内信推送；
- **程序化检查**：建议在 CI/CD 流程中集成对 `raw/product-updates/service-announcements/` 目录的 Git diff 监控，重点关注 `product-announcements.md` 文件的新增 `<a id="YYYY-MM-DD">` 锚点；
- **兼容性验证**：当公告涉及模型下线（如 `announcement-118728` Qwen3.5 旧版本下线）或字段变更（如 `announcement-118165`）时，需同步更新 SDK 版本并执行端到端回归测试。

## 限制和注意事项

- 公告生效时间以文中明确标注的日期为准（如 `2026-11-13` 下线 WebParser），非发布时间；未注明具体时间的，按公告发布次日零点起算；
- 多数调价类公告（如 `announcement-118827` DeepSeek-V4.1-Flash 缓存价格调整）仅影响新产生的账单周期，历史用量仍按原价结算；
- 网关变更类通告（如 `announcement-118792`、`announcement-118670`、`announcement-118436`）属于有损变更，要求客户端在指定窗口期内完成 endpoint 切换，否则将触发连接拒绝或超时；
- 模型下线公告（如 `announcement-118614` MCP 下线、`announcement-118574` kimi/kimi-k2.5 退市）不提供兼容层或代理转发，调用将直接返回 `404 Not Found` 或 `400 Bad Request`；
- 所有 SLA、服务协议类变更（如 `announcement-118594` SLA 协议变更、`announcement-117998` 服务协议更新）具有法律效力，开发者须主动确认接受，否则可能影响服务续订。

## 来源文档

- [产品公告](../../raw/product-updates/service-announcements/product-announcements.md)


