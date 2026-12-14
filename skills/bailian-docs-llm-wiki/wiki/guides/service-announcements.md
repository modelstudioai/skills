# service announcements

阿里云百炼平台通过服务公告机制，实时同步产品功能变更、模型上下线、计费调整及基础设施升级等关键信息。开发者需定期查阅 [产品公告](../../raw/product-updates/service-announcements/product-announcements.md) 以获取最新的服务状态，确保业务逻辑与 API 调用符合当前平台规范。本文档汇总了近期核心变更类别及注意事项，帮助开发者快速评估对现有应用的影响。

## 核心变更类别

根据 [服务公告](../../raw/product-updates/service-announcements.md) 的指引，平台变更主要涵盖以下四个维度：

### 1. 模型生命周期管理
平台持续优化模型矩阵，涉及新模型上线、版本迭代及老旧模型下线。
*   **下线通知**：包括 `decision-model-preview`、部分 Qwen3.5 系列旧版本、Kimi/K2.5 以及多个历史主线/快照模型（如 qwen-turbo 资源包）。
*   **升级通知**：涉及 DeepSeek-V4.1-Flash、Qwen3.8-Max、Qwen-Image-2.0-Pro 等模型的版本更新或能力增强。
*   **退市商品**：如“析言GBI”、“全妙”等特定垂直场景商品启动退市流程。

> **注意**：模型下线通常伴随明确的截止日期，请检查代码中硬编码的模型名称，及时迁移至推荐的新版本或替代模型。

### 2. 计费与套餐调整
价格变动直接影响成本预算，主要包含降价、涨价及商业化收费模式变更。
*   **降价优惠**：Token Plan 个人版套餐、部分语音系列模型、GLM-5.2 Fast mode、Qwen3-VL-Rerank 等均有调价通知。
*   **涨价调整**：DeepSeek-V4-Flash-0731、glm-5.1 PTU 服务及部分模型单元服务出现价格上涨。
*   **商业化进程**：记忆库、Managed Agents、千问联网检索 Agent 等功能从免费/测试阶段转入正式商业化收费。

### 3. 功能组件与服务变更
平台内部组件及第三方集成服务的可用性发生变化。
*   **组件下线**：百炼应用广场部分轻应用组件、夸克搜索组件、WebParser（网页解析）、天气通 MCP 等已下线或停止维护。
*   **功能升级**：智能体服务平台联网搜索免费额度适用范围变更、DMS 产品 MCP 功能升级、百炼控制台访问入口切换。
*   **新增能力**：新加坡地域全球（Global）服务部署范围新增、Agent Studio for Hardware [多模态交互](../concepts/multimodal-interaction.md)开发套件变更。

### 4. 基础设施与安全运维
涉及网络、网关及安全策略的底层变更。
*   **网络优化**：北京地域公网出口 IP 扩容、MSE 有损变更通告、DashScope 域名进入维护状态。
*   **安全合规**：发布 API Key 安全使用指南、API Key 加密存储升级、业务空间专属推理 API 域名升级。
*   **SLA 变更**：《大模型服务平台百炼模型推理服务等级协议（SLA）》条款更新。

## 开发者应对建议

基于 [产品公告](../../raw/product-updates/service-announcements/product-announcements.md) 中的高频变更类型，建议采取以下措施：

1.  **监控依赖项**：定期检查应用中引用的模型 ID、MCP 服务及插件组件是否在最新下线列表中。
2.  **适配计费变化**：关注 Token Plan 及按量付费模型的单价波动，重新评估高并发场景下的成本结构。
3.  **更新接入配置**：若收到网关变更或域名维护通知，需确认客户端 SDK 是否支持自动重试或域名切换，避免请求失败。
4.  **阅读安全指南**：遵循最新的 API Key 安全使用规范，特别是针对加密存储和权限隔离的要求。

> **注意**：部分公告标题中包含具体日期（如“2026年12月...”），请以公告正文中的实际生效时间为准，而非发布日期。

## 来源文档

- [服务公告](../../raw/product-updates/service-announcements.md) · [官网](https://help.aliyun.com/zh/model-studio/service-announcements)
- [产品公告](../../raw/product-updates/service-announcements/product-announcements.md) · [官网](https://help.aliyun.com/zh/model-studio/product-announcements)


