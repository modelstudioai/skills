# service announcements

service announcements 是百炼平台面向开发者发布的官方变更通知集合，涵盖模型上下线、功能升级、计费调整、网络与网关变更等关键运营动态。所有公告均按时间倒序排列，确保开发者能及时掌握影响服务稳定性和集成方式的最新变动。公告内容直接关联控制台行为、API 调用逻辑及资源生命周期，建议在版本迭代、模型选型或成本规划前必查。

## 支持的模型/功能

- **下线模型**：包括 `decision-model-preview`、`qwen-turbo` 资源包、`kimi/kimi-k2.5`、`GTE-RERANK`、`Qwen3.5` 旧版本、多批历史主线/快照模型（如 [部分历史主线模型下线通知](../../raw/product-updates/service-announcements/product-announcements.md)）、语音系列历史模型（如 [部分语音系列历史主线模型下线通知](../../raw/product-updates/service-announcements/product-announcements.md)）等。
- **下线功能/组件**：`MCP广场` 相关服务（如天气通MCP、夸克搜索组件、网页解析 WebParser）、`Agent1.0 长期记忆`、`DMS-数据库安全访问`、`企业知识库（旧）`、`灵汐快速图片识别` 等。
- **升级模型**：`Qwen-Image-2.0-Pro`、`Qwen3.8-Max`、`DeepSeek-V4.1-Flash`、`GLM-5.2 Fast mode` 等，详见 [模型升级通知](../../raw/product-updates/service-announcements/product-announcements.md)。
- **新增/迁移功能**：星尘知识库和网络搜索已迁移至百炼并商业化；`Managed Agents`、`记忆库` 已完成商业化。

## 关键参数

- **生效时间**：所有公告均标注精确日期（如 `2026-11-28`），模型下线、计费变更等操作严格按公告日期执行，无宽限期（除非明确说明延期，如 [部分老旧模型延期下线通知](../../raw/product-updates/service-announcements/product-announcements.md)）。
- **影响范围标识**：公告标题中明确分类为「产品调整」「升级」「调价」「其他」「网络优化」，便于快速判断技术影响层级。
- **SLA 变更**：《大模型服务平台百炼模型推理服务等级协议（SLA）》已更新，具体条款以 [《大模型服务平台百炼模型推理服务等级协议（SLA）》变更公告](../../raw/product-updates/service-announcements/product-announcements.md) 为准。

## 使用方式

- **获取渠道**：所有公告统一发布于阿里云官网 notice 页面，原始文档 [产品公告](../../raw/product-updates/service-announcements/product-announcements.md) 提供完整索引与跳转链接。
- **集成建议**：
  - 模型调用前，务必校验所用模型是否仍在支持列表（可参考控制台「模型中心」实时状态，但以公告为准）；
  - 计费类变更（如 `Token Plan 降价`、`DeepSeek-V4.1-Flash 缓存命中价格调整`）直接影响账单，需同步更新成本预估逻辑；
  - 网关/域名变更（如 `DashScope 域名进入维护状态`、`智能路由入口调整`）要求客户端及时更新 endpoint，否则将触发连接失败。

## 限制和注意事项

- **模型兼容性断裂**：多个公告涉及模型字段变更（如 [部分模型字段变更通知](../../raw/product-updates/service-announcements/product-announcements.md)），可能导致旧版 SDK 或自定义请求体解析失败，需检查响应 schema 并适配。
- > **注意**：`MCP广场` 相关公告存在表述不一致——`2026-09-11` 的 [MCP下线通知](../../raw/product-updates/service-announcements/product-announcements.md) 宣布全面下线，但 `2026-11-27` 的 [2026年12月百炼MCP广场MCP服务升级通知](../../raw/product-updates/service-announcements/product-announcements.md) 显示仍有服务在升级。实际以最新升级通知为准，旧下线公告可能仅针对特定子服务。
- **地域与网络依赖**：北京地域公网出口 IP 扩容、美国（弗吉尼亚）业务空间部署模式变更等通告，意味着跨地域调用延迟与连通性需重新验证。
- **API Key 安全要求强化**：[关于发布 API Key 安全使用指南的公告](../../raw/product-updates/service-announcements/product-announcements.md) 明确要求禁用明文存储与硬编码，且 [API Key 加密存储与业务空间专属推理 API 域名升级公告](../../raw/product-updates/service-announcements/product-announcements.md) 已强制启用加密存储机制，未适配将导致鉴权失败。

## 来源文档

- [产品公告](../../raw/product-updates/service-announcements/product-announcements.md)


