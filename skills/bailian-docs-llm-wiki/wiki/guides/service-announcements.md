# service announcements

服务公告（Service Announcements）是百炼平台面向开发者发布的关于模型、功能、计费、架构及合规性等关键变更的权威信息源。所有正式变更均通过此渠道提前通知，开发者需定期查阅以确保服务稳定性与兼容性。公告按时间倒序排列，涵盖升级、调价、产品调整、网络变更及其他类目，原始信息统一归档于 [产品公告](../../raw/product-updates/service-announcements/product-announcements.md)。

## 支持的模型/功能

公告覆盖全栈能力变更，包括：
- **模型生命周期管理**：如 `Qwen3.5` 系列旧版本下线（[部分Qwen3.5系列旧版本模型下线通知](../../raw/product-updates/service-announcements/product-announcements.md)）、`DeepSeek-V4.1-Flash` 升级、`Qwen-Image-2.0-Pro` 更新等；
- **MCP 相关服务**：`MCP广场` 多次调整，含 `WebParser` 下线、`天气通MCP` 下线、以及多批次 MCP 服务下线（如 2026-09-23、2026-09-11、2026-04-13 等），详见 [百炼MCP广场网页解析（WebParser）下线通知](../../raw/product-updates/service-announcements/product-announcements.md)；
- **智能体与记忆能力**：`Agent1.0长期记忆功能下线`、`Managed Agents 商业化通知`、`记忆库商业化通知`；
- **知识库与检索**：`星尘知识库和网络搜索功能迁移至百炼并正式商业化收费通知`、`企业知识库（旧）下线通知`、`虚商客户百炼知识库（RAG）下线通知`。

> **注意**：文档中存在模型下线时间重叠或延期情况，例如 `部分老旧模型下线通知`（2026-07-14）与后续的 `部分老旧模型延期下线通知`（2026-07-06）存在矛盾，实际执行请以最新公告为准。

## 关键参数

公告本身不定义运行时参数，但涉及多项影响 API 行为的关键配置变更：
- **域名与入口**：`DashScope 域名进入维护状态通知`、`智能路由入口及权限调整通知`、`控制台升级及访问入口切换通知`，直接影响请求 endpoint 和鉴权方式；
- **SLA 与协议**：`《大模型服务平台百炼模型推理服务等级协议（SLA）》变更公告` 明确了可用性承诺与赔偿条款；
- **字段与接口**：`部分模型字段变更通知`（2026-04-09、2026-04-01）指出响应结构可能调整，需检查 `model_id`、`usage` 等字段兼容性；
- **PTU 与限流**：`PTU（预置吞吐）能力升级公告`、`多模态交互开发套件默认限流调整通知` 影响资源预留策略与突发流量处理。

## 使用方式

- 所有公告均在阿里云官网发布，可通过 [产品公告](../../raw/product-updates/service-announcements/product-announcements.md) 页面按日期或类型筛选；
- 开发者应订阅「百炼服务公告」邮件列表或配置控制台通知，避免遗漏关键变更；
- 对于模型/功能下线类公告（如 `qwen-turbo 资源包启动退市通知`），需在截止日前完成迁移，并验证新模型的 `model_id`、输入格式与输出 schema；
- 网关与域名类变更（如 `网关变更通告` 多次出现）要求同步更新客户端 DNS 缓存、HTTP client 配置及反向代理规则。

## 限制和注意事项

- 公告无实时推送机制，依赖开发者主动轮询；建议将 [产品公告](../../raw/product-updates/service-announcements/product-announcements.md) 加入 CI/CD 检查流程，自动扫描近期 `product-adjustment` 和 `deprecation` 类条目；
- 多数调价公告（如 `DeepSeek-V4-Flash-0731 模型涨价通知`、`Token Plan个人版套餐降价通知`）自发布日起 30 日后生效，但部分商业化通知（如 `千问联网检索 Agent` 商业化）设定了明确生效日（2026-06-30），需严格对齐；
- “其他”类公告常含重大基础变更，例如 `API Key 加密存储与业务空间专属推理 API 域名升级公告` 涉及凭证安全机制重构，不可忽略；
- 所有下线操作均为**不可逆终止服务**，未迁移资源将无法恢复，务必在公告标注的“下线日”前完成替代方案验证。

## 来源文档

- [产品公告](../../raw/product-updates/service-announcements/product-announcements.md)


