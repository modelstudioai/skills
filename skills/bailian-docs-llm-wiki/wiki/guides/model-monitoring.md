# model monitoring

模型监控是百炼平台提供的核心可观测性能力，用于实时掌握模型调用的规模、健康度与性能表现。它包含监控指标（如调用次数、失败率、首Token延时）、告警规则配置、日志审计与推理日志三大模块，数据按业务空间隔离，不作为计费依据，对账请以[模型用量](../../raw/model-user-guide/model-monitoring/model-usage-statistics.md)和费用中心为准。

## 支持的模型与功能

- **覆盖模型类型**：全部在模型列表中可见的模型均支持监控，包括大语言模型（文本生成、深度思考、视觉理解）、视觉模型（图像/视频生成）、语音模型（TTS/ASR）、全模态模型及向量模型；但语音、图片、视频生成及三方直连等部分模型**不支持告警**，具体以控制台实际展示为准 [原文标题](../../raw/model-user-guide/model-monitoring/model-telemetry.md)。
- **核心功能**：
  - **监控概览与详情**：提供调用次数、失败次数、失败率、调用时长、首Token延时等15+项指标图表，支持按时间、推理类型、API Key 筛选；
  - **告警管理**：基于监控指标配置规则，支持预置模板（如“失败率 > 1%”、“Token消耗突增 > 10,000”）快速创建 [原文标题](../../raw/model-user-guide/model-monitoring/model-alert.md)；
  - **日志审计与推理日志**：审计日志默认开启（含Request ID、用量、延迟等），推理日志需手动开启并投递至SLS，记录完整Prompt/Response [原文标题](../../raw/model-user-guide/model-monitoring/model-log.md)。

> **注意**：文档1中提及“失败次数、失败率、限流错误次数和内容安全拦截次数已移至[模型监控](model-telemetry.md)页面”，而文档2明确说明这些指标属于监控核心指标；但文档1的“模型用量”页面本身**不再展示**这些健康类指标——二者无矛盾，仅体现功能边界划分：用量页面专注计费维度（Token/张/秒），监控页面专注服务健康维度。

## 关键参数

| 参数类别 | 参数名 | 说明 | 是否必填 |
|----------|--------|------|----------|
| **告警规则** | 持续时间 | 告警条件需持续满足的分钟数（如“失败率 > 1% 持续5分钟”才触发） | 是 |
| | 告警检查周期 | 检查频率，默认60秒；设为0表示“触发即告警” | 是 |
| | 模型选择 | 最多可绑定50个模型；支持跨模型统一告警策略 | 是 |
| **日志标识** | `X-DashScope-Custom-Data` | 自定义请求头，用于在审计日志 `extras.custom_data` 字段关联业务ID | 否（可选） |
| | `custom_data` 长度限制 | 审计日志最多保留前512字符，超长截断 | — |

## 使用方式

1. **访问入口**：
   - 监控概览：控制台 → **运维管理** → **模型监控**（[https://bailian.console.aliyun.com/cn-beijing/model/telemetry](https://bailian.console.aliyun.com/cn-beijing/model/telemetry)）；
   - 日志查看：控制台 → **运维管理** → **模型日志**；
   - 告警配置：控制台 → **运维管理** → **模型告警**（[https://bailian.console.aliyun.com/cn-beijing/model/alert](https://bailian.console.aliyun.com/cn-beijing/model/alert)）。

2. **快速启用**：
   - 在模型监控详情页，点击指标图表旁的**告警铃铛**图标，即可为该指标一键配置告警规则；
   - 在模型日志页，点击右上角**日志投递配置**，完成SLS授权与日志库创建后，即可开启审计日志投递；推理日志需在此基础上额外开启 [原文标题](../../raw/model-user-guide/model-monitoring/model-log.md)。

3. **业务标识注入（推荐）**：
   - 调用API时，在请求头添加 `X-DashScope-Custom-Data: order-20261028-001`（或序列化JSON字符串）；
   - 在审计日志详情的JSON页签中，通过 `extras.custom_data` 字段核验关联性。

## 限制和注意事项

- **地域与时间限制**：
  - 模型用量数据仅支持查询**2026年9月及之后**的数据；更早数据需通过阿里云费用中心导出账单 [原文标题](../../raw/model-user-guide/model-monitoring/model-usage-statistics.md)；
  - 推理日志目前**仅在北京和新加坡地域支持**，其他地域暂不可用 [原文标题](../../raw/model-user-guide/model-monitoring/model-log.md)。

- **数据延迟与精度**：
  - 监控数据延迟约**数分钟**，不作为计费依据；
  - 模型用量中：调用次数延迟约1分钟，Token用量和费用延迟约10分钟；
  - 批量离线推理（Batch File）和批量在线推理（Batch Chat）**不展示调用次数**。

- **权限与依赖**：
  - 创建告警规则前，必须先完成**云监控服务角色授权**，否则按钮禁用；
  - 开启推理日志**必须先开启审计日志投递**；关闭审计日志投递将同步关闭推理日志投递。

- **敏感信息警告**：
  - `X-DashScope-Custom-Data` 请求头**严禁传入AccessKey、API Key、密码、手机号等敏感信息**；建议使用脱敏后的业务标识或维护映射关系。

## 来源文档

- [模型用量](../../raw/model-user-guide/model-monitoring/model-usage-statistics.md)
- [模型监控](../../raw/model-user-guide/model-monitoring/model-telemetry.md)
- [模型告警](../../raw/model-user-guide/model-monitoring/model-alert.md)
- [模型日志](../../raw/model-user-guide/model-monitoring/model-log.md)


