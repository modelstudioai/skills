# model monitoring

model monitoring 是百炼平台面向开发者提供的模型调用可观测性能力，覆盖实时指标监控、异常告警、审计与推理日志三大核心能力。它支持分钟级数据延迟，按业务空间维度隔离，用于保障服务稳定性、优化成本、快速定位故障。监控数据**不作为计费依据**，对账请以[费用与成本](https://bailian.console.aliyun.com/cn-beijing/costing-balance/overview)和[模型用量](https://bailian.console.aliyun.com/cn-beijing/costing-balance/usage-statistics)页面为准。

## 支持的模型与功能

- **支持范围**：全部在模型列表中可见的模型（含调优后模型）均支持基础监控；但语音、图片、视频生成及三方直连等部分模型**不支持监控与告警**，需在控制台确认实际可用性 [监控告警](../../raw/model-user-guide/model-monitoring/model-telemetry.md)。
- **核心功能**：
  - **监控指标**：调用次数、失败次数、失败率、调用时长、首 Token 延时、限流错误次数（429）、内容安全错误次数等（详见[模型监控详情](../../raw/model-user-guide/model-monitoring/model-telemetry.md#h2-sec-detail)）；
  - **告警能力**：支持为调用次数、失败次数、失败率、调用时长、首 Token 延时、限流错误次数、模型消耗 TotalToken 数等关键指标配置告警（见[告警](../../raw/model-user-guide/model-monitoring/model-telemetry.md#h2-sec-alert)）；
  - **日志能力**：默认开启审计日志（含 Request ID、状态码、Token 用量、延时等，不含 Prompt/Response）；推理日志需手动开启，记录完整 Prompt/Response 及中间步骤，仅在北京和新加坡地域可用 [监控告警](../../raw/model-user-guide/model-monitoring/model-telemetry.md#h2-sec-log)。

> **注意**：文档 1 中提到“失败次数、失败率、限流错误次数和内容安全拦截次数已移至[模型监控](model-telemetry.md)页面”，而文档 2 明确说明“内容安全错误次数”和“RPM/TPM”等指标**不支持告警**。二者无矛盾——前者指数据展示位置迁移，后者指告警能力限制。但需注意：内容安全错误次数虽可查看，但无法配置告警。

## 关键参数

| 参数 | 说明 | 是否必填 | 备注 |
|------|------|----------|------|
| `时间范围` | 支持快捷选择或自定义，审计日志最长查 30 天；监控图表支持按分钟/小时/天/月查询（按分钟最多 1 天） | 是 | 监控数据延迟约 1 分钟（调用次数）至 10 分钟（Token 用量） |
| `推理类型` | 在线推理、批量离线推理（Batch File）、批量在线推理（Batch Chat） | 否（默认全部） | 批量推理不展示调用次数 [模型用量](../../raw/model-user-guide/model-monitoring/model-usage-statistics.md#text-token-usage) |
| `API Key` | 按 API Key ID 筛选，仅展示当前业务空间下已存在的 Key | 否 | Batch Chat 调用的 API Key ID 为空 |
| `告警检查周期` | 默认 60 秒，单位为秒，必须为 ≥0 的整数（0 表示触发即告警） | 是 | 影响告警灵敏度与通知频率 |
| `持续时间` | 告警触发需连续满足阈值的时长（分钟） | 是 | 防止瞬时抖动误报 |

## 使用方式

1. **访问入口**：登录百炼控制台 → 左侧导航栏 **运维管理 > 模型监控**（概览页）[监控告警](../../raw/model-user-guide/model-monitoring/model-telemetry.md#h2-sec-overview)；
2. **查看监控**：
   - 概览页查看整体调用规模与健康度（总调用次数、失败率、平均调用时长等）；
   - 点击模型进入**详情页**，查看分指标图表、设置筛选条件（时间精度、推理类型、API Key）；
   - 点击图表中带铃铛图标的指标，快速配置该模型/该指标的告警规则；
3. **配置告警**：
   - 进入 **运维管理 > 模型告警** 页面；
   - 先完成[监控数据投递](../../raw/model-user-guide/model-monitoring/model-telemetry.md#h2-sec-delivery)中的云监控服务角色授权（否则创建按钮禁用）；
   - 使用预置模板（如“模型调用失败占比1分钟总和大于1%”）或自定义模板创建规则；
4. **查看日志**：
   - 概览页点击模型操作列 **查看日志** → 进入审计日志页签（默认开启）；
   - 切换至**推理日志**页签 → 点击**开始配置**完成 SLS 授权与日志库创建（需先开启审计日志投递）。

## 限制和注意事项

- **地域限制**：美国（弗吉尼亚）地域暂不支持查看模型用量；推理日志仅支持北京和新加坡地域 [模型用量](../../raw/model-user-guide/model-monitoring/model-usage-statistics.md#01d8ea429btm9)；
- **数据时效性**：监控数据延迟约 1–10 分钟；审计日志最长保留 30 天；2026年9月3日前的告警历史需前往[云监控控制台](https://cloudmonitor.console.aliyun.com/)查看 [监控告警](../../raw/model-user-guide/model-monitoring/model-telemetry.md#h2-sec-alert)；
- **权限与依赖**：
  - 创建告警规则前**必须授权云监控服务角色**，否则按钮不可用；
  - 开启推理日志**必须先开启审计日志投递**，且关闭审计日志投递将同步关闭推理日志投递；
- **计费说明**：监控与告警功能本身免费；但开启监控数据投递（至 Prometheus）或日志投递（至 SLS）将产生对应云产品费用；
- **模型差异**：语音、图片、视频生成及三方直连模型可能不支持全部监控指标或告警能力，以控制台实际界面为准；
- **空值说明**：图表或明细中出现“-”或空值，常见原因为模型不支持该计量方式、数据延迟未同步、或 Batch Chat 调用导致 API Key ID 为空 [模型用量](../../raw/model-user-guide/model-monitoring/model-usage-statistics.md#accordion-为什么图表或明细中会出现-或空值)。

## 来源文档

- [模型用量](../../raw/model-user-guide/model-monitoring/model-usage-statistics.md)
- [监控告警](../../raw/model-user-guide/model-monitoring/model-telemetry.md)


