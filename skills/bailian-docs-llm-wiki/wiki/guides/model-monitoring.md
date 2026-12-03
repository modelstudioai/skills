# model monitoring

模型监控是百炼平台提供的核心运维能力，用于实时观测模型调用规模、健康度与性能表现，支撑成本控制、稳定性保障与问题排查。它由三类能力组成：**监控指标（telemetry）** 提供实时图表与趋势分析；**告警（alerting）** 支持基于阈值的主动通知；**日志（logging）** 记录调用元数据与完整请求/响应。三者协同构成可观测性闭环，面向生产环境提供可落地的运维依据。

## 支持的模型与功能

- **支持范围**：全部在模型列表中可见的模型（含调优后模型）均支持基础监控指标（调用次数、失败率、调用时长、首Token延时等），但语音、图片、视频生成及三方直连等部分模型不支持全部指标，具体以[模型监控](../../raw/model-user-guide/model-monitoring/model-telemetry.md)控制台实际展示为准。
- **核心功能**：
  - **监控指标**：提供调用统计（调用次数、失败次数、Token用量等）与性能指标（首Token延时、P50/P95分位耗时等），数据延迟通常低于10分钟 [原文标题](../../raw/model-user-guide/model-monitoring/model-telemetry.md)。
  - **告警配置**：支持为关键指标（如失败率、429限流次数、Token消耗突增）创建告警规则，并通过邮件等渠道通知；预置12条模板覆盖常见场景 [原文标题](../../raw/model-user-guide/model-monitoring/model-alert.md)。
  - **日志记录**：默认开启审计日志（含Request ID、用量、状态码等元数据）；推理日志（含完整Prompt/Response）需手动开启并依赖日志投递 [原文标题](../../raw/model-user-guide/model-monitoring/model-log.md)。

> **注意**：文档1中“模型用量”页面明确说明“失败次数、失败率、限流错误次数和内容安全拦截次数已移至[模型监控](model-telemetry.md)页面”，而文档3的监控指标表中仍包含“内容安全错误次数”，但标注“不支持告警”。这表明内容安全错误虽被采集，但不可用于告警配置——开发者应以文档3的指标表为准，避免误配。

## 关键参数

| 参数类别 | 参数名 | 说明 | 可配置性 |
|----------|--------|------|----------|
| **监控维度** | 时间范围 | 支持按分钟/小时/天/月查询，精度影响最大查询跨度（如按分钟最多查1天） | 控制台选择 |
| | 推理类型 | 在线推理、批量离线推理（Batch File）、批量在线推理（Batch Chat） | 控制台筛选 |
| | API Key / 业务空间 / 模型Code | 用于多维下钻分析 | 控制台筛选 |
| **告警规则** | 持续时间 | 告警条件满足后持续多少分钟才触发（0表示立即触发） | 必填 |
| | 告警检查周期 | 检查频率（默认60秒） | 必填 |
| | 阈值与比较符 | 如 `失败率 > 1%`、`Token消耗 > 10000` | 必填 |
| **日志** | `X-DashScope-Custom-Data` 请求头 | 用于注入业务标识（如订单ID），写入审计日志 `extras.custom_data` 字段，长度上限512字符 | 调用时传入 |

## 使用方式

1. **查看监控**：登录控制台 → **运维管理** > **模型监控**，在概览页查看整体调用规模与健康度卡片；点击单个模型进入详情页，切换“调用统计”或“性能指标”页签查看图表。
2. **配置告警**：
   - 首先完成[监控数据投递](../../raw/model-user-guide/model-monitoring/model-telemetry.md#h2-md-delivery)的云监控服务角色授权；
   - 进入 **运维管理** > **模型告警** → **告警规则** → 点击“创建告警规则”，选择预置模板（如“模型调用失败占比在1分钟内 > 1%”）或自定义指标组合；
   - 或在模型监控详情页的指标图表上直接点击蓝色/红色告警铃铛快速配置。
3. **使用日志**：
   - 审计日志默认可用：**运维管理** > **模型日志** → **审计日志** 页签；
   - 开启推理日志：需先完成[日志投递](../../raw/model-user-guide/model-monitoring/model-log.md#h2-sec-delivery)配置（授权SLS角色、开通日志服务、创建Logstore），再在**推理日志**页签点击“开始配置”；
   - 关联业务请求：调用时在请求头添加 `X-DashScope-Custom-Data: <your-biz-id>`，后续通过Request ID在审计日志JSON详情中核对 `extras.custom_data` 字段。

## 限制和注意事项

- **地域与时间限制**：模型用量数据仅支持查询2026年9月及之后的数据；美国（弗吉尼亚）地域暂不支持查看模型用量 [原文标题](../../raw/model-user-guide/model-monitoring/model-usage-statistics.md)。
- **数据延迟**：调用次数统计延迟约1分钟，Token用量和费用延迟约10分钟；批量离线/在线推理不展示调用次数。
- **投递依赖**：监控数据投递需授权云监控服务角色，且仅支持投递至云监控Prometheus实例（不支持自建Prometheus）；日志投递需授权SLS服务角色，且关闭投递后期间日志无法补录。
- **模型差异**：语音模型的调用方式字段可能为空；部分模型的地域信息为空；Batch Chat调用的API Key ID相关数据为空。
- **安全警告**：`X-DashScope-Custom-Data` 请求头严禁传入AccessKey、API Key、密码等敏感信息；建议使用不含敏感信息的替代标识，并在业务侧维护映射关系。

## 来源文档

- [模型用量](../../raw/model-user-guide/model-monitoring/model-usage-statistics.md)
- [模型告警](../../raw/model-user-guide/model-monitoring/model-alert.md)
- [模型监控](../../raw/model-user-guide/model-monitoring/model-telemetry.md)
- [模型日志](../../raw/model-user-guide/model-monitoring/model-log.md)


