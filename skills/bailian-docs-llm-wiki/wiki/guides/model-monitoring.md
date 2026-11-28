# model monitoring

模型监控是百炼平台面向生产环境提供的核心可观测性能力，用于实时掌握模型调用规模、健康度与性能表现，支撑成本控制、故障排查与稳定性保障。监控数据分钟级更新，按业务空间隔离，不作为计费依据；计费以[模型用量](../../raw/model-user-guide/model-monitoring/model-usage-statistics.md)页面及账单为准。告警与日志功能需结合[数据投递](../../raw/model-user-guide/model-monitoring/model-telemetry.md)配置方可实现长期留存或对接自有运维系统。

## 支持的模型与功能

- **支持范围**：全部在模型列表中可见的模型（含调优后模型）均支持基础监控指标（调用次数、失败次数、失败率、调用时长、首 [Token](../concepts/token.md) 延时等），但语音、图片、视频生成及三方直连等部分模型不支持完整监控能力，具体以控制台实际展示为准 [原文标题](../../raw/model-user-guide/model-monitoring/model-telemetry.md)。
- **核心功能模块**：
  - **监控概览与详情**：查看整体调用规模、健康度卡片及单模型多维指标图表；
  - **告警管理**：支持基于预置/自定义模板为关键指标（如失败率、Total[Token](../concepts/token.md) 数、429 次数）配置阈值告警；
  - **审计日志**：默认开启，记录 Request ID、模型、用量、延迟、状态码等元信息，不含 Prompt/Response；
  - **推理日志**：需手动开启并完成日志投递，记录完整 Prompt/Response 及中间步骤，当前仅北京和新加坡地域支持 [原文标题](../../raw/model-user-guide/model-monitoring/model-telemetry.md)；
  - **数据投递**：监控指标可投递至云监控 Prometheus 实例；日志可投递至 SLS 日志库，是启用推理日志的前提 [原文标题](../../raw/model-user-guide/model-monitoring/model-telemetry.md)。

> **注意**：文档 1 中提到“失败次数、失败率、限流错误次数和内容安全拦截次数已移至[模型监控](model-telemetry.md)页面”，而文档 2 明确说明“内容安全错误次数”和“RPM/TPM”等指标**不支持告警**，且“内容安全错误次数”未出现在预置告警模板中。二者无矛盾，但需注意：监控页面展示 ≠ 告警可配 —— 告警能力严格受限于[模型监控详情](../../raw/model-user-guide/model-monitoring/model-telemetry.md)节所列“是否支持告警”列。

## 关键参数

| 参数 | 说明 | 约束/备注 |
|------|------|-----------|
| **时间精度** | 支持分钟/小时/天/月粒度筛选；详情页支持更细时间精度 | 模型用量页面按分钟查询最多 1 天，按小时最多 7 天 [原文标题](../../raw/model-user-guide/model-monitoring/model-usage-statistics.md) |
| **分组维度** | 模型、API Key、业务空间、地域、服务区域、规格（如上下文长度、是否开启思考模式） | API Key 为空通常表示调用来自控制台页面；Batch Chat 调用的 API Key ID 可能为空 [原文标题](../../raw/model-user-guide/model-monitoring/model-usage-statistics.md) |
| **告警检查周期** | 默认 60 秒，最小为 0（触发即告警） | 必须为 ≥0 的整数；持续时间以分钟填写 |
| **推理日志长度限制** | Prompt/Response 单条最大 128KB，超长部分被截断 | 如需完整内容，需在客户端自行记录原始请求/响应 |

## 使用方式

1. **访问入口**：
   - 监控概览页：[百炼控制台 → 运维管理 → 模型监控](https://bailian.console.aliyun.com/cn-beijing/model/telemetry)
   - 模型用量页：[模型用量](https://bailian.console.aliyun.com/cn-beijing/costing-balance/usage-statistics)
   - 免费额度页：[免费额度](https://bailian.console.aliyun.com/cn-beijing/costing-balance/free-quota)

2. **快速配置告警**：
   - 在模型监控详情页图表中点击支持告警的指标旁的蓝色铃铛图标，直接打开规则配置侧边面板；
   - 或前往[模型告警页面](https://bailian.console.aliyun.com/cn-beijing/model/alert)，使用预置模板（如“模型调用失败占比1分钟总和大于1%”）一键创建。

3. **开启推理日志**：
   - 先确保已开启[审计日志投递](../../raw/model-user-guide/model-monitoring/model-telemetry.md)；
   - 进入日志页面 → 切换至“推理日志”页签 → 点击“开始配置”完成 SLS 授权与日志库绑定。

4. **排查异常**：
   - 失败突增：重点查看**失败次数、限流错误次数、失败率**三指标趋势；
   - 性能退化：关注**首 [Token](../concepts/token.md) 延时、平均调用时长**持续上升；
   - 成本异常：监控**模型消耗 TotalToken 数**环比突增（推荐使用预置模板告警）。

## 限制和注意事项

- **数据时效性**：监控数据分钟级更新，但**不作为计费依据**；计费以[模型用量](../../raw/model-user-guide/model-monitoring/model-usage-statistics.md)页面及阿里云账单为准。用量统计存在延迟：调用次数约 1 分钟可见，Token 用量和费用约 10 分钟可见。
- **地域限制**：美国（弗吉尼亚）地域暂不支持查看模型用量；推理日志仅在北京和新加坡地域可用。
- **权限与依赖**：
  - 创建告警规则前，必须先在[数据投递](../../raw/model-user-guide/model-monitoring/model-telemetry.md)中授权云监控服务角色，否则按钮不可点击；
  - 开启推理日志必须先开启审计日志投递，关闭审计日志投递将同步关闭推理日志投递；
  - 投递至 SLS 后，**禁止删除百炼创建的日志库**，否则导致投递失败；SLS 侧不支持修改索引，否则查询失败。
- **模型用量统计范围**：仅统计按 Token 后付费的模型调用；不含模型训练、预置吞吐单元、独占吞吐单元等调用（但调用次数包含后者）；工具调用用量单独统计。
- **免费额度用完即停**：开启后免费额度耗尽时服务自动返回 `403 AllocationQuota.FreeTierOnly` 错误；**只能在仍有未消耗额度时开启**，关闭需待额度完全耗尽后操作。

## 来源文档

- [模型用量](../../raw/model-user-guide/model-monitoring/model-usage-statistics.md)
- [监控告警](../../raw/model-user-guide/model-monitoring/model-telemetry.md)


