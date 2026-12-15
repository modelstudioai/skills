# model monitoring

百炼平台提供全方位的模型监控能力，涵盖用量统计、实时性能监控、异常告警及详细日志审计。开发者可通过控制台查看各模型的调用规模、延迟分布及错误率，并支持将监控数据与日志投递至云监控 Prometheus 或日志服务 SLS，以实现长期留存和自定义运维集成。

## 核心功能模块

模型监控体系主要由以下四个子模块组成，分别对应不同的运维场景：

1.  **模型用量**：用于核对费用、查看 Token 消耗趋势及免费额度使用情况。
2.  **模型监控**：实时监控调用健康度（成功率、延迟、QPS/TPS），支持性能指标分析。
3.  **模型告警**：基于监控指标配置规则，在异常发生时通知联系人。
4.  **模型日志**：记录请求详情，包括审计日志（元数据）和推理日志（完整 Prompt/Response）。

> **注意**：不同文档对“监控”的定义略有侧重。[模型用量](../../raw/model-user-guide/model-monitoring/model-usage-statistics.md)侧重于计费维度的统计，而[模型监控](../../raw/model-user-guide/model-monitoring/model-telemetry.md)侧重于技术维度的健康度观测。两者数据源独立，监控数据仅供参考，不作为计费依据。

## 关键参数与指标

### 1. 监控指标 (Telemetry Metrics)
在[模型监控](../../raw/model-user-guide/model-monitoring/model-telemetry.md)页面，主要关注以下两类指标：

*   **调用统计类**：
    *   `调用次数` / `失败次数` / `失败率`：反映业务波动与服务稳定性。
    *   `限流错误次数`：触发 429 错误的次数，需重点关注以优化并发策略。
    *   `内容安全错误次数`：被内容安全拦截的请求数。
*   **性能指标类**：
    *   `首Token延时` (TTFT)：从请求发起到返回首个 Token 的时间，影响用户感知速度。
    *   `调用时长`：请求到响应的总时间。
    *   `非首Token延时` / `单次请求输出Token速度TPS`：反映生成阶段的吞吐效率。
    *   `缓存命中率`：上下文缓存命中的比例，直接影响成本与延迟。

> **注意**：部分指标如 `RPM`、`TPM`、`平均单次请求调用量` 等仅展示不支持直接配置告警；具体是否支持告警取决于预置模板，详见[模型告警](../../raw/model-user-guide/model-monitoring/model-alert.md)。

### 2. 用量统计维度 (Usage Statistics)
在[模型用量](../../raw/model-user-guide/model-monitoring/model-usage-statistics.md)中，数据按以下维度聚合：
*   **分组维度**：模型、API Key、业务空间、地域、规格（输入/输出/缓存命中、思考模式等）。
*   **推理类型**：在线推理、批量离线推理 (Batch File)、批量在线推理 (Batch Chat)。
*   **统计单位**：文本模型按 Token，图像按张，视频/音频按时长或字符数。

### 3. 日志字段 (Log Fields)
审计日志包含 25+ 个标准字段，关键字段如下：
*   `request_id`：唯一标识，用于追踪。
*   `status_code`：0 (中断), 200 (成功), 4XX (客户端错误), 5XX (服务端错误)。
*   `extras.custom_data`：通过请求头 `X-DashScope-Custom-Data` 传入的业务关联标识。

## 使用方式

### 查看用量与免费额度
1.  进入控制台 [模型用量](https://bailian.console.aliyun.com/cn-beijing/costing-balance/usage-statistics) 页面。
2.  选择时间范围（分钟/小时/天/月）和分组维度。
3.  查看 Token 消耗、调用次数及对应的预估费用。
4.  在 [免费额度](https://bailian.console.aliyun.com/cn-beijing/costing-balance/free-quota) 页面管理“用完即停”开关，避免超额扣费。

### 配置实时监控与告警
1.  **开启监控投递**（可选）：若需长期存储或对接自有系统，在[模型监控](../../raw/model-user-guide/model-monitoring/model-telemetry.md)页面开启投递至云监控 Prometheus。
2.  **创建告警规则**：
    *   进入 [模型告警](https://bailian.console.aliyun.com/cn-beijing/model/alert) 页面。
    *   选择预置模板（如“失败率 > 1%”）或自定义条件。
    *   绑定告警联系人/组，设置通知时段和重复策略。
    *   **前置条件**：首次使用需授权云监控服务角色。

### 排查问题与日志分析
1.  **定位异常**：在监控页发现失败率突增后，点击“查看日志”跳转至[模型日志](../../raw/model-user-guide/model-monitoring/model-log.md)。
2.  **查询审计日志**：默认开启，保留 30 天。可按 Request ID、状态码、模型筛选。
3.  **开启推理日志**：
    *   需先开启审计日志投递至 SLS。
    *   在日志页面开启“推理日志”，记录完整的 Prompt 和 Response。
    *   **限制**：目前仅支持北京和新加坡地域；单条日志上限 128K，超出截断。

## 限制与注意事项

1.  **数据延迟**：
    *   调用次数：约 1 分钟延迟。
    *   Token 用量与费用：约 10 分钟延迟。
    *   监控图表：调用发生后数分钟内可见。
2.  **地域支持**：
    *   美国（弗吉尼亚）地域暂不支持查看模型用量。
    *   推理日志仅支持北京和新加坡地域。
3.  **计费说明**：
    *   监控数据本身不收费，但开启投递至云监控 Prometheus 或日志服务 SLS 会产生相应产品的费用。
    *   告警规则免费，但通知渠道（如短信）可能产生运营商费用。
4.  **业务标识透传**：
    *   使用 `X-DashScope-Custom-Data` 时，确保中间网关/代理完整透传该 Header。
    *   值最大支持 512 字符，建议使用 ASCII 编码的 JSON 字符串以避免解析错误。
5.  **历史数据迁移**：
    *   2026 年 9 月之前的用量数据请前往阿里云费用中心查看。
    *   存量高级监控用户的告警规则支持一键迁移至百炼平台，但云监控侧手动创建的规则不支持迁移。

## 来源文档

- [用量监控](../../raw/model-user-guide/model-monitoring.md) · [官网](https://help.aliyun.com/zh/model-studio/model-monitoring)
- [模型用量](../../raw/model-user-guide/model-monitoring/model-usage-statistics.md) · [官网](https://help.aliyun.com/zh/model-studio/model-usage-statistics)
- [模型监控](../../raw/model-user-guide/model-monitoring/model-telemetry.md) · [官网](https://help.aliyun.com/zh/model-studio/model-telemetry)
- [模型告警](../../raw/model-user-guide/model-monitoring/model-alert.md) · [官网](https://help.aliyun.com/zh/model-studio/model-alert)
- [模型日志](../../raw/model-user-guide/model-monitoring/model-log.md) · [官网](https://help.aliyun.com/zh/model-studio/model-log)


