# model monitoring

model monitoring 是百炼平台提供的核心可观测性能力，用于实时跟踪模型调用行为、性能表现与健康状态。它覆盖调用统计、延迟指标、错误分析、缓存行为等维度，支持分钟级数据刷新，并可与告警、日志、费用系统联动，帮助开发者快速定位异常、优化成本与保障服务稳定性。监控数据按业务空间隔离，不作为计费依据，对账请以[费用与成本](https://bailian.console.aliyun.com/cn-beijing/costing-balance/overview)页面为准。

## 支持的模型与功能

- **模型覆盖范围**：所有在百炼模型列表中上线的模型均支持基础监控（调用次数、失败率、调用时长、首 [Token](../concepts/token.md) 延时等），但语音、图片、视频生成及三方直连等部分模型**不支持全部指标**，具体以控制台实际可选指标为准 [监控告警](../../raw/model-user-guide/model-monitoring/model-telemetry.md)。
- **核心功能模块**：
  - **实时监控图表**：展示调用次数、失败次数、失败率、调用时长、首 [Token](../concepts/token.md) 延时、限流错误次数、内容安全错误次数等 [监控告警](../../raw/model-user-guide/model-monitoring/model-telemetry.md)；
  - **审计日志**：默认开启，记录 Request ID、时间、模型、[Token](../concepts/token.md) 用量、状态码、延迟等，**不含 Prompt/Response**；
  - **推理日志**：需手动开启，记录完整 Prompt/Response 与中间步骤，仅支持北京和新加坡地域 [监控告警](../../raw/model-user-guide/model-monitoring/model-telemetry.md)；
  - **告警管理**：支持基于关键指标（如失败率、TotalToken 数、429 次数）配置阈值告警，提供预置模板与自定义规则；
  - **数据投递**：可将监控指标投递至云监控 Prometheus 实例，将日志投递至 SLS 日志库，用于长期留存或对接自有运维系统。

> **注意**：文档 1 中提到“失败次数、失败率、限流错误次数和内容安全拦截次数已移至[模型监控](model-telemetry.md)页面”，而文档 2 明确说明这些指标属于 `model-telemetry.md` 范畴；但文档 1 的标题“模型用量”与文档 2 的标题“监控告警”存在命名不一致问题——实际功能边界应以 `model-telemetry.md` 定义为准，`model-usage-statistics.md` 仅聚焦计费相关用量（Token、张数、秒数等），**不提供失败率等健康指标**。

## 关键参数

| 参数/指标 | 说明 | 是否支持告警 | 备注 |
|-----------|------|----------------|------|
| `调用次数` | 成功 + 失败的总请求次数 | ✅ | 包含在线推理、Batch File、Batch Chat |
| `失败次数` / `失败率` | HTTP 状态非 200 的调用占比 | ✅ | 排查突增首选指标 |
| `调用时长` | 请求到完整响应的总耗时 | ✅ | 单位：毫秒 |
| `首 Token 延时` | 请求发出到首个 Token 返回的延迟 | ✅ | 衡量首屏体验的关键指标 |
| `模型消耗 TotalToken 数` | 按模型维度聚合的 Token 总消耗量 | ✅ | **推荐用于成本突增告警**（见[监控告警](../../raw/model-user-guide/model-monitoring/model-telemetry.md)） |
| `限流错误次数`（429） | 触发速率限制的次数 | ✅ | 直接反映配额瓶颈 |
| `内容安全错误次数` | 被内容安全策略拦截的次数 | ❌ | 仅展示，不可配置告警 |
| `非首 Token 延时` | 首 Token 后每 Token 平均生成耗时 | ❌ | 不支持告警 |
| `缓存命中率` | 缓存命中 Token 数 / 输入 Token 数 | ❌ | 仅用于性能分析 |

## 使用方式

1. **访问入口**：登录百炼控制台 → 左侧导航栏 **运维管理 > 模型监控**（[概览页](https://bailian.console.aliyun.com/cn-beijing/model/telemetry)）；
2. **查看整体健康度**：概览页卡片展示模型总量、总调用次数、失败次数、平均调用时长、首包时长等；
3. **下钻单模型详情**：在模型列表点击 **查看详情**，进入该模型的监控图表页，支持按时间、推理类型、API Key 筛选；
4. **配置告警**：
   - 在指标图表上点击蓝色/红色告警铃铛，快速为当前模型+指标创建规则；
   - 或前往 [模型告警页面](https://bailian.console.aliyun.com/cn-beijing/model/alert) → **告警规则** 页签，使用预置模板（如“模型调用失败占比1分钟总和大于1%”）或自定义规则；
   - **前提**：必须先完成[监控数据投递](../../raw/model-user-guide/model-monitoring/model-telemetry.md#h2-sec-delivery)中的云监控服务角色授权；
5. **查看日志**：
   - 审计日志：默认可用，支持按 Request ID、模型、状态码（200/4XX/5XX）筛选，最长查询 30 天；
   - 推理日志：需先开启审计日志投递，再在日志页签点击 **开始配置**，授权并指定 SLS 日志库（仅北京、新加坡地域支持）。

## 限制和注意事项

- **数据时效性**：监控数据分钟级更新；审计日志查询最长支持 30 天；推理日志开启后才开始采集，**关闭期间日志无法补录**；
- **地域限制**：
  - 模型用量数据：美国（弗吉尼亚）地域暂不支持查看 [模型用量](../../raw/model-user-guide/model-monitoring/model-usage-statistics.md)；
  - 推理日志：仅北京、新加坡地域可用 [监控告警](../../raw/model-user-guide/model-monitoring/model-telemetry.md)；
- **权限与依赖**：
  - 告警规则创建前**必须授权云监控服务角色**，否则按钮置灰；
  - 开启推理日志**必须先开启审计日志投递**，且关闭审计投递会同步关闭推理投递；
- **计费与存储**：
  - 监控图表与审计日志在百炼平台侧免费查看；
  - 投递至云监控（Prometheus）或日志服务（SLS）将产生对应云产品费用；
  - SLS 日志库**不可删除或修改索引**，否则导致投递失败；
- **模型差异**：视觉/语音/视频类模型的部分性能指标（如首 Token 延时）可能无意义或不返回，控制台将自动隐藏不支持的指标；
- **免费额度联动**：监控本身不控制免费额度开关；“免费额度用完即停”功能在[免费额度](https://bailian.console.aliyun.com/cn-beijing/costing-balance/free-quota)页面独立管理，与监控告警解耦 [模型用量](../../raw/model-user-guide/model-monitoring/model-usage-statistics.md)。

## 来源文档

- [模型用量](../../raw/model-user-guide/model-monitoring/model-usage-statistics.md)
- [监控告警](../../raw/model-user-guide/model-monitoring/model-telemetry.md)


