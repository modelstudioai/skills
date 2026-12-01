# service announcements

百炼平台的服务公告是面向开发者的重要信息渠道，用于同步模型上下线、功能升级、计费调整、网关变更等影响 API 调用与服务集成的关键变更。所有公告均按发布时间倒序排列，开发者应定期查阅以确保服务稳定性与兼容性。公告内容直接关联生产环境行为，建议在版本迭代或上线前主动核对 [原文标题](../../raw/product-updates/service-announcements/product-announcements.md) 中的最新条目。

## 支持的模型/功能

- **模型上下线**：持续淘汰老旧模型，例如 `qwen-turbo` 资源包、`Qwen3.5` 系列旧版本、`GTE-RERANK`、`kimi/kimi-k2.5`、`decision-model-preview` 等已明确下线；同时新增或升级如 `Qwen-Image-2.0-Pro`、`Qwen3.8-Max`、`DeepSeek-V4.1-Flash` 等模型。  
- **MCP 相关功能**：MCP 广场经历多次服务下线（如 `WebParser`、`天气通MCP`、`4个MCP服务` 等）与升级（如 [2026年12月百炼MCP广场MCP服务升级通知](https://www.aliyun.com/notice/118861)），部分 MCP 服务已整体退市（见 [MCP下线通知](https://www.aliyun.com/notice/118614)）。  
- **配套能力**：智能体长期记忆（Agent1.0）、夸克搜索组件、DMS-数据库安全访问、灵汐快速图片识别等能力已终止支持；知识库（旧）、星尘知识库、Managed Agents 等已全面商业化或迁移至新架构。

## 关键参数

- **时间标识**：所有公告含精确日期锚点（如 `<a id="2026-11-28"></a>`），用于定位生效时间。  
- **类型标签**：每条公告标注“产品调整”“升级”“调价”“其他”“网络优化”等类型，反映变更性质与影响范围。  
- **影响范围字段**：部分公告明确限定地域（如“北京地域公网出口 IP”）、业务空间（如“美国（弗吉尼亚）业务空间”）、用户类型（如“虚商客户”）或套餐（如“[Token](../concepts/token.md) Plan个人版”）。  
- **模型/服务标识符**：使用标准模型名（如 `DeepSeek-V4-Flash-0731`）、组件名（如 `WebParser`）、商品名（如 `析言GBI`）等唯一标识，避免歧义。

## 使用方式

- **订阅与监控**：开发者可通过阿里云控制台「百炼 > 服务公告」页面查看实时列表，或订阅 [原文标题](../../raw/product-updates/service-announcements/product-announcements.md) 的 RSS/邮件通知（若平台支持）。  
- **自动化集成**：建议将公告页面 URL 加入 CI/CD 流程的前置检查项，或通过爬取锚点 ID（如 `#2026-11-28`）解析结构化变更日志，触发模型白名单更新、计费策略校验等动作。  
- **回溯验证**：当遇到 `404 model not found` 或 `403 billing error` 等异常时，应优先检索 [原文标题](../../raw/product-updates/service-announcements/product-announcements.md) 中对应日期附近的公告，确认是否为模型下线或商业化导致。

## 限制和注意事项

- **时效性风险**：公告中部分下线操作存在“延期”情况（如 [部分老旧模型延期下线通知](https://www.aliyun.com/notice/118420)），需交叉比对前后公告，不可仅依赖首次下线声明。  
- > **注意**：多条公告涉及同一能力但状态矛盾。例如 `MCP` 相关公告中，[MCP下线通知](https://www.aliyun.com/notice/118614) 宣布整体下线，而 [2026年12月百炼MCP广场MCP服务升级通知](https://www.aliyun.com/notice/118861) 又提及“升级”，表明 MCP 并非完全废弃，而是服务形态重构。开发者应以最新升级类公告为准，并关注其附带的迁移指南链接。  
- **网关与域名变更**：`DashScope 域名进入维护状态`、`网关变更通告`（共出现 4 次）、`智能路由入口调整` 等公告直接影响请求 endpoint，必须同步更新客户端配置，否则将导致连接失败。  
- **计费边界模糊**：`Token Plan`、`PTU`、`Managed Agents` 等多次调价公告未统一说明计费粒度（如 per token / per request / per hour），实际计费逻辑需以控制台价格计算器或账单明细为准，不可仅依据公告标题推断。

## 来源文档

- [产品公告](../../raw/product-updates/service-announcements/product-announcements.md)


