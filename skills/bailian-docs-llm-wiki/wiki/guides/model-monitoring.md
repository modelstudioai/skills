# model monitoring

model monitoring 是百炼平台面向生产环境提供的核心可观测性能力，用于实时跟踪模型调用行为、性能表现与健康状态。它包含用量统计、指标监控、告警配置、审计日志及推理日志五大能力模块，数据分钟级更新，按业务空间维度隔离，不作为计费依据（计费以账单为准）。开发者可通过控制台一站式完成排查、分析与告警闭环。

## 支持的模型与功能

- **支持范围**：全部在模型列表中可见的模型（含调优后模型）均支持用量查看与基础监控；但语音、图片/视频生成、三方直连等部分模型**不支持完整监控告警功能**，具体需以控制台实际可配置项为准 [监控告警](../../raw/model-user-guide/model-monitoring/model-telemetry.md)。
- **核心功能覆盖**：
  - **用量统计**：Token、调用次数、图像张数、视频秒数、语音时长/字符数等，按模型/API Key/地域/规格等多维分组 [模型用量 (raw/model-user-guide/model-monitoring/model-usage-statistics.md)](../../raw/model-user-guide/model-monitoring/model-usage-statistics.md)；
  - **实时监控**：调用次数、失败率、首 Token 延时、调用时长、限流错误次数、内容安全拦截次数等 15+ 指标，图表化展示趋势；
  - **告警管理**：支持为关键指标（如失败率、TotalToken 数、429 次数）配置阈值告警，提供预置模板与自定义规则 [监控告警](../../raw/model-user-guide/model-monitoring/model-telemetry.md)；
  - **日志能力**：审计日志（默认开启，含 Request ID/用量/延迟/状态）与推理日志（需手动开启，含完整 Prompt/Response）；
  - **数据投递**：支持将监控指标投递至云监控 Prometheus 实例，将日志投递至 SLS 日志库，用于长期留存或对接自有运维系统。

> **注意**：文档 1 中称“失败次数、失败率、限流错误次数和内容安全拦截次数已移至[模型监控](model-telemetry.md)页面”，而文档 2 的监控指标表明确列出这些指标并说明其支持告警；二者一致，无矛盾。但文档 1 提到“旧版‘批量推理’现拆分为批量离线推理（Batch File）和批量在线推理（Batch Chat）”，该分类已在文档 2 的筛选条件中体现，属同步更新，非过时信息。

## 关键参数

| 参数 | 说明 | 取值/约束 | 来源 |
|------|------|-----------|------|
| `时间精度` | 监控数据查询粒度 | 概览页支持快捷选择（近1h/6h/24h/7d），详情页支持自定义分钟级精度 | [监控告警](../../raw/model-user-guide/model-monitoring/model-telemetry.md) |
| `推理类型` | 筛选调用场景 | `在线推理`（默认）、`批量离线推理（Batch File）`、`批量在线推理（Batch Chat）` | [模型用量 (raw/model-user-guide/model-monitoring/model-usage-statistics.md)](../../raw/model-user-guide/model-monitoring/model-usage-statistics.md) |
| `告警检查周期` | 告警规则触发检测频率 | 必填，单位为秒；默认 60 秒；0 表示“触发即告警” | [监控告警](../../raw/model-user-guide/model-monitoring/model-telemetry.md) |
| `持续时间` | 告警触发需满足阈值的连续时长 | 必填，单位为分钟；例如设置为 `5` 表示指标连续 5 分钟超阈值才告警 | [监控告警](../../raw/model-user-guide/model-monitoring/model-telemetry.md) |
| `API Key ID` | 调用身份标识 | 仅显示当前业务空间下已创建的 API Key；Batch Chat 调用时该字段为空 | [模型用量 (raw/model-user-guide/model-monitoring/model-usage-statistics.md)](../../raw/model-user-guide/model-monitoring/model-usage-statistics.md) |

## 使用方式

1. **访问入口**：
   - 用量统计：[模型用量](https://bailian.console.aliyun.com/cn-beijing/costing-balance/usage-statistics)
   - 监控与告警：[模型监控](https://bailian.console.aliyun.com/cn-beijing/model/telemetry) → [模型告警](https://bailian.console.aliyun.com/cn-beijing/model/alert)
   - 日志：监控概览页 → “查看日志”

2. **快速上手路径**：
   - 查用量：进入[模型用量](../../raw/model-user-guide/model-monitoring/model-usage-statistics.md)，选周期/分组/筛选器 → 查看指标卡片与明细表；
   - 查健康：进入[模型监控](../../raw/model-user-guide/model-monitoring/model-telemetry.md)，在概览页看整体卡片，点击模型进详情页查指标趋势；
   - 配告警：在详情页图表点击告警铃铛（支持告警的指标）→ 或前往告警规则页签 → 选用预置模板（如“模型调用失败占比1分钟总和大于1%”）→ 配置通知对象与时段；
   - 开日志：审计日志默认可用；开启推理日志需先完成[日志投递](../../raw/model-user-guide/model-monitoring/model-telemetry.md)配置（授权 SLS 角色 + 创建日志库）→ 切换至推理日志页签 → 点击“开始配置”。

3. **生产建议**：
   - 为 `模型消耗 TotalToken 数` 配置环比突增告警，控制成本；
   - 为 `调用失败率` 和 `首 Token 延时` 配置基线告警，保障 SLA；
   - 批量任务优先使用 `Batch File` 接口，并在用量页按 `推理类型` 筛选验证效果；
   - 审计日志用于日常巡检，推理日志用于深度问题复现与 Prompt 优化。

## 限制和注意事项

- **地域限制**：模型用量数据仅支持查询 **2026 年 9 月及之后**的数据；美国（弗吉尼亚）地域暂不支持查看模型用量 [模型用量 (raw/model-user-guide/model-monitoring/model-usage-statistics.md)](../../raw/model-user-guide/model-monitoring/model-usage-statistics.md)。
- **数据延迟**：调用次数统计延迟约 1 分钟，Token 用量与费用延迟约 10 分钟；审计日志查询最长支持 30 天，推理日志仅在北京和新加坡地域可用 [监控告警](../../raw/model-user-guide/model-monitoring/model-telemetry.md)。
- **权限与依赖**：
  - 创建告警规则前，**必须完成云监控服务角色授权**，否则按钮不可点击；
  - 开启推理日志前，**必须先开启审计日志投递**；关闭审计日志投递将自动关闭推理日志投递；
  - 数据投递（监控/日志）会产生对应云产品（Prometheus/SLS）费用，平台侧查看免费。
- **模型兼容性**：语音、图片/视频生成、三方直连模型可能缺失部分监控指标或不支持告警配置，控制台界面会动态隐藏不可用选项，以实际展示为准。
- **空值说明**：用量/监控图表中出现 `-` 或空值，常见原因包括：模型不支持该计量方式、数据延迟未同步、API Key 为空（表示来自控制台调用）、Batch Chat 调用不携带 API Key ID 等 [模型用量 (raw/model-user-guide/model-monitoring/model-usage-statistics.md)](../../raw/model-user-guide/model-monitoring/model-usage-statistics.md)。

## 来源文档

- [模型用量](../../raw/model-user-guide/model-monitoring/model-usage-statistics.md)
- [监控告警](../../raw/model-user-guide/model-monitoring/model-telemetry.md)


