# service announcements

百炼平台的 service announcements 是面向开发者的重要信息通道，用于同步模型生命周期变更、功能升级、计费调整、网络与网关变更等影响服务可用性与集成方式的关键事项。所有公告均按时间倒序发布，开发者需定期查阅以确保应用兼容性与成本可控性。公告内容覆盖产品调整、升级、调价、其他四类，其中模型下线、MCP服务变更、网关调整等直接影响 API 调用行为。

## 支持的模型/功能

- **已下线模型**：`decision-model-preview`（[百炼decision-model-preview模型下线通知](https://www.aliyun.com/notice/118907)）、`qwen-turbo` 资源包（[qwen-turbo 资源包启动退市通知](https://www.aliyun.com/notice/118392)）、`GTE-RERANK`（[GTE-RERANK模型下线通知](https://www.aliyun.com/notice/118217)）、`kimi/kimi-k2.5`（[百炼kimi/kimi-k2.5模型启动退市通知](https://www.aliyun.com/notice/118574)）、`Qwen3.5` 旧版本（[部分Qwen3.5系列旧版本模型下线通知](https://www.aliyun.com/notice/118728)）及多批历史主线/快照模型（如 [部分历史主线模型下线通知](https://www.aliyun.com/notice/118344)、[部分历史快照模型下线通知](https://www.aliyun.com/notice/118345)）。
- **已下线功能/组件**：网页解析（WebParser）（[百炼MCP广场网页解析（WebParser）下线通知](https://www.aliyun.com/notice/118829)）、夸克搜索组件（[百炼产品夸克搜索组件下线通知](https://www.aliyun.com/notice/118713)）、天气通MCP（[天气通MCP下线通知](https://www.aliyun.com/notice/118324)）、Agent1.0 长期记忆（[Agent1.0长期记忆功能下线](https://www.aliyun.com/notice/118642)）、DMS-数据库安全访问（[DMS-数据库安全访问下线通知](https://www.aliyun.com/notice/118624)）、企业知识库（旧）（[企业知识库（旧）下线通知](https://www.aliyun.com/notice/118448)）。
- **已升级模型**：`Qwen-Image-2.0-Pro`（[Qwen-Image-2.0-Pro模型更新通知](https://www.aliyun.com/notice/118257)）、`Qwen3-VL-Flash`（[Qwen3-VL-Flash模型更新通知](https://www.aliyun.com/notice/118064)）、`DeepSeek-V4.1-Flash`（[DeepSeek-V4.1-Flash升级通知](https://www.aliyun.com/notice/118742)）、`Qwen3.8-Max`（[Qwen3.8-Max升级通知](https://www.aliyun.com/notice/118616)）。

## 关键参数

- **模型标识变更**：部分模型字段发生变更（如输入/输出 schema、metadata 字段），详见 [部分模型字段变更通知](https://www.aliyun.com/notice/118165) 和 [部分模型字段变更通知](https://www.aliyun.com/notice/118137)；> **注意**：两份公告发布时间相同（2026-04-09 和 2026-04-01），但未说明是否为同一轮变更，建议以最新文档 [部分模型字段变更通知](../../raw/product-updates/service-announcements/product-announcements.md) 中的 2026-04-09 版本为准。
- **域名与入口变更**：`DashScope` 域名进入维护状态（[百炼DashScope 域名进入维护状态通知](https://www.aliyun.com/notice/118679)）；智能路由入口及权限调整（[大模型服务平台百炼智能路由入口及权限调整通知](https://www.aliyun.com/notice/118764)）；控制台访问入口切换（[关于百炼控制台升级及访问入口切换的通知](https://www.aliyun.com/notice/118831)）。
- **SLA 与协议**：《大模型服务平台百炼模型推理服务等级协议（SLA）》已更新（[《大模型服务平台百炼模型推理服务等级协议（SLA）》变更公告](https://www.aliyun.com/notice/118594)）。

## 使用方式

- 所有公告均通过阿里云官网 notice 页面发布，原始汇总页为 [产品公告](../../raw/product-updates/service-announcements/product-announcements.md)，开发者应订阅该页面或配置 RSS/邮件提醒。
- 模型下线类公告通常包含明确的生效日期（如 `2026-12-01` 下线老旧模型），调用方需在截止日前完成模型迁移并验证新模型兼容性。
- 网关与域名变更类公告（如 [网关变更通告](https://www.aliyun.com/notice/118792)、[有损变更通告](https://www.aliyun.com/notice/118375)）要求开发者同步更新客户端 endpoint、DNS 解析策略及重试逻辑。
- 计费变更（如 [Token Plan个人版套餐降价通知](https://www.aliyun.com/notice/118815)、[记忆库商业化通知](https://www.aliyun.com/notice/118464)）需及时核对账单配置与用量监控阈值。

## 限制和注意事项

- **模型下线无回滚**：已下线模型（如 `decision-model-preview`、`GTE-RERANK`）不可恢复调用，且不提供兼容性代理层；请务必参考 [百炼decision-model-preview模型下线通知](../../raw/product-updates/service-announcements/product-announcements.md) 等原始公告确认替代方案。
- **MCP 服务非全量迁移**：MCP 广场多次出现服务下线（如 [百炼MCP广场部分MCP服务下线通知](https://www.aliyun.com/notice/118686)、[百炼MCP广场4个MCP服务下线通知](https://www.aliyun.com/notice/118111)），但未统一说明替代路径；建议结合 [2026年12月百炼MCP广场MCP服务升级通知](https://www.aliyun.com/notice/118861) 综合评估。
- **网关变更具“有损”特性**：多次通告（如 [有损变更通告](https://www.aliyun.com/notice/118375)、[MSE有损变更通告](https://www.aliyun.com/notice/118327)）明确标注“有损”，意味着可能引发瞬时连接中断或请求失败，需在客户端实现幂等重试与降级逻辑。
- **地域与出口依赖**：北京地域公网出口 IP 扩容（[大模型服务平台百炼北京地域公网出口 IP扩容升级通知](https://www.aliyun.com/notice/118753)）及美国（弗吉尼亚）部署模式变更（[百炼美国（弗吉尼亚）业务空间部署模式变更通知](https://www.aliyun.com/notice/118646)）会影响白名单、防火墙策略与延迟敏感型场景，需主动适配。

## 来源文档

- [产品公告](../../raw/product-updates/service-announcements/product-announcements.md)


