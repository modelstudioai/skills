# model monitoring

百炼平台的模型可观测能力由用量统计、指标监控、告警和日志四部分组成，统一在控制台 **运维管理** 相关页面下提供。用量数据用于核对费用，监控指标用于实时判断调用规模与健康度，日志用于定位单次调用，告警用于在指标异常时主动通知。所有数据均按**业务空间**隔离，监控与日志数据不作为计费依据。

## 功能组成与适用范围

[用量监控](../../raw/model-user-guide/model-monitoring.md) 是四个子功能的入口：

| 子功能 | 用途 | 控制台入口 |
| --- | --- | --- |
| 模型用量 | Token/张数/时长等计费用量与费用核对 | 费用与成本 > 模型用量 |
| 模型监控 | 调用次数、失败率、延时等实时指标 | 运维管理 > 模型监控 |
| 模型告警 | 基于监控指标的规则、模板与历史 | 运维管理 > 模型告警 |
| 模型日志 | 审计日志（默认开启）与推理日志（需开启） | 运维管理 > 模型日志 |

适用范围要点：

- **模型覆盖**：模型列表中的全部模型均支持用量统计，包含基于它们调优后的模型；但监控与告警的支持因模型而异，语音、图片、视频生成及三方直连等部分模型不支持，需在控制台确认。
- **地域**：推理日志仅北京和新加坡地域支持；模型用量不支持美国（弗吉尼亚）地域。
- **统计口径**：Token 等用量仅统计按 Token 后付费的调用，不含模型训练、预置吞吐单元、独占吞吐单元；调用次数则包含预置/独占吞吐单元调用。工具调用用量单独统计。

> **注意**：失败次数、失败率、限流错误次数、内容安全拦截次数已从模型用量详情迁移至模型监控页面；旧版“批量推理”已拆分为批量离线推理（Batch File）与批量在线推理（Batch Chat）。依赖旧页面字段做集成的代码需同步调整。

## 模型用量

详见 [模型用量](../../raw/model-user-guide/model-monitoring/model-usage-statistics.md)。

关键查询参数：

- **统计周期**：按分钟最多查 1 天，按小时最多 7 天，按天最多 31 天，按月最多 12 个月；按分钟/小时查看时趋势图不支持分组。
- **分组维度**：模型、API Key、业务空间、地域、服务区域、规格（输入/输出/缓存命中、上下文长度、思考模式、视频分辨率等影响单价的因素）。
- **筛选**：模型、API Key、业务空间、地域、服务区域、调用来源、推理类型（在线推理 / Batch File / Batch Chat）。
- **指标切换**：总量 ↔ 平均单次用量（用量 ÷ 成功调用次数）。

统计单位按收费量纲汇聚：大语言模型、全模态模型、向量模型按 Token；图像生成按张；视频生成按秒；语音模型按秒、字符或 Token（视模型而定）。

数据延迟：调用次数约 1 分钟可见，Token 用量与费用约延迟 10 分钟；批量离线/在线推理不展示调用次数。

> **注意**：用量页面仅支持查询 **2026 年 9 月及之后**的数据，更早数据需通过费用中心账单详情查看；页面不支持按阿里云账号维度汇总，账号级 Token 总量需导出账单统计。

免费额度侧可开启“免费额度用完即停”，开启后额度耗尽将返回 `403 AllocationQuota.FreeTierOnly`。该开关只能在仍有未消耗免费额度时开启，且需等额度完全消耗后才能关闭。

## 模型监控与指标

详见 [模型监控](../../raw/model-user-guide/model-monitoring/model-telemetry.md)。概览页提供模型总量、总调用次数、总失败次数、平均调用时长、平均首 Token 延时等卡片；点击模型的**查看详情**进入详情页，图表分**调用统计**与**性能指标**两个页签。筛选条件为时间（默认 6 小时）、时间精度（仅详情页）、推理类型、API-Key。

| 指标 | 含义 | 支持告警 |
| --- | --- | --- |
| 调用次数 / 调用量（Token 总量） | 调用规模 | 是 |
| 失败次数 / 失败率 | 失败次数、失败次数÷总次数 | 是 |
| 调用时长 / 首 Token 延时 | 总耗时、首个 Token 延时 | 是 |
| 限流错误次数 | 429 触发次数 | 是 |
| 模型调用总 Token 消耗 | 按模型维度的 Token 总量（预置模板专用） | 是 |
| 非首 Token 延时、平均单次请求调用量、内容安全错误次数、RPM、TPM、单次请求输出 Token 速度 TPS、缓存命中量/命中率 | 性能与成本细分 | 否 |

调用时长、首 Token 延时、非首 Token 延时、TPS 图表除平均值外提供 P50/P95/P99 分位。

排查建议：失败突增看失败次数、限流错误次数、失败率；性能退化看首 Token 延时与调用时长的持续上升趋势。

**监控数据投递**：可将指标投递到账号下云监控的 Prometheus 实例（不支持自建 Prometheus）。首次配置需授权云监控角色 → 开通云监控 → 创建 Prometheus 实例；开启后平台侧与用户侧双端存储，会产生云监控费用。状态标识为投递中（绿）/投递失败（红）/未配置（灰）。

> **注意**：存量已开启“高级监控”的用户会**默认开启**监控数据投递并自动迁移原配置，且不支持修改 Prometheus 实例；如不需要请手动在投递入口关闭，避免意外计费。

## 模型告警

详见 [模型告警](../../raw/model-user-guide/model-monitoring/model-alert.md)。配置路径：完成云监控角色授权（未授权时**创建告警规则**按钮不可点击）→ 选择告警模板创建规则 → 配置通知对象与时段。也可在监控详情页点击图表上的告警铃铛为单个模型/指标快速配置。

告警规则关键字段：

| 字段 | 约束 |
| --- | --- |
| 告警名称 | 必填，≤50 字符 |
| 告警模板 | 必选，预置或自定义 |
| 模型选择 | 必选，最多 50 个模型 |
| 持续时间 | 立即告警，或条件持续 N 分钟后告警 |
| 告警检查周期 | 默认 60 秒，非负整数，0 表示触发即告警 |
| 告警内容 | ≤200 字符，支持业务空间/模型/当前值等变量 |
| 告警等级 | 普通/警告/错误/紧急，默认普通 |
| 通知时段 | 24 小时内任意区间，可跨天 |
| 重复策略 | 只通知一次，或未恢复时按小时间隔重复 |

告警模板：系统预置 12 条（失败次数/占比、4xx、429、5xx、调用次数、平均耗时、首 Token 平均耗时、总 Token 消耗），预置模板只支持详情与复制，不可编辑删除。自定义模板最多 10 个条件参数，条件组合支持 `&&` / `||`，比较符 `> >= < <= == !=`，统计周期 1~10080 分钟，聚合方式可选求和/平均值等。

告警历史支持按时间（默认 6 小时）与状态（已恢复/告警中）筛选，详情状态仅有这两种。

> **注意**：预置模板中的指标名（如“模型调用失败占比”“模型调用平均耗时”）与监控指标表中的名称（“失败率”“调用时长”）不完全一致，配置时以控制台模板下拉项为准。另：2026 年 9 月 3 日前的告警历史需前往云监控控制台查看；由云监控侧自行创建的告警规则不支持一键迁移到百炼。

## 模型日志

详见 [模型日志](../../raw/model-user-guide/model-monitoring/model-log.md)。

- **审计日志**：默认开启、无需配置，存于平台侧保留 30 天，记录 Request ID、时间、模型、Token 用量、延迟、状态等，**不含 Prompt/Response**。自定义时间范围最长查询 30 天内日志，支持按模型、API-Key ID、状态（0/200/4XX/5XX）、推理类型筛选和 Request ID 精确匹配。
- **推理日志**：需手动开启，额外记录完整 Prompt/Response 与中间步骤，存储在自有 SLS 日志库；单条日志展示上限 128K，超出截断，完整内容需到 SLS 查看。可通过**日志回流**转为训练数据集。
- **日志投递**：开启后审计/推理日志写入自有 SLS Logstore，可自定义存储时长，会产生 SLS 费用。首次配置三步：授权日志服务角色 → 开通日志服务 → 创建日志库；存量配置自动沿用，不支持更换日志库。

常用日志字段（JSON 与投递到 SLS 后字段一致）：`request_id`、`start_time`、`start_unix_timestamp`、`duration`、`first_output_duration`（仅流式）、`status_code`、`error_code`/`error_message`、`model`、`region`、`usage.total_tokens`/`input_tokens`/`output_tokens`、`usage.prompt_tokens_details.cached_tokens`、`apikey_id`、`uid`、`client_ip`、`workspace_id`、`extras.custom_data`、`extras.protocol`（HTTP 非流式 / SSE 流式）等。

> **注意**：推理日志投递依赖审计日志投递，**关闭审计日志投递会同时关闭推理日志投递**；关闭投递期间产生的日志不会同步且无法补录。此外不要在 SLS 侧修改索引或删除百炼创建的 Logstore，否则查询/投递会失败。

### 关联业务标识

调用时通过请求头 `X-DashScope-Custom-Data` 传入业务标识，会原样写入审计日志 `extras.custom_data`：

```python
from openai import OpenAI
import os, json

client = OpenAI(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)

# 单标识
resp = client.chat.completions.create(
    model="qwen-plus",
    messages=[{"role": "user", "content": "你好"}],
    extra_headers={"X-DashScope-Custom-Data": "order-20261028-001"},
)

# 多字段：序列化为紧凑 ASCII JSON 字符串
custom = json.dumps({"biz_request_id": "order-20261028-001", "scene": "cs"},
                    ensure_ascii=True, separators=(",", ":"))
```

排查流程：记录响应中的 Request ID（[OpenAI 兼容接口](../concepts/openai-compatible-interface.md)在响应体 `id` 与响应头 `x-request-id`，原生 API 在 `request_id`）→ 在审计日志中按 Request ID 精确匹配 → 详情面板 JSON 页签查看 `extras.custom_data`。

限制：

- 仅支持 OpenAI 兼容 Chat（含流式）与百炼原生 `/api/v1/services/` 路径；Responses 接口与 Anthropic Messages 接口暂不支持。
- 仅保留值的**前 512 字符**，超出截断（可能导致 JSON 无法解析）；`custom_data` 始终是字符串，读取方需 `json.loads` 二次解析。
- 建议使用 ASCII 值，非 ASCII 请求头会在客户端/代理发送阶段失败；需确保网关、代理完整透传该头。
- 不支持按业务标识筛选；鉴权层被拒绝的调用（如 API Key 无效）不产生审计日志。
- 禁止传入 AccessKey、API Key、Token、密码、手机号等敏感信息。

## 生产环境建议

- 为“模型调用总 Token 消耗”配置突增告警控制成本，为“失败率”配置告警保障可用性，两者均可用预置模板快速创建。
- 通过 `max_tokens` 与思考长度限制控制单次输出规模；简单任务选轻量模型；非实时大批量任务使用批量推理。
- 需长期留存或对接自有运维系统时，开启监控数据投递（Prometheus）与日志投递（SLS），并评估相应产品费用。
- 对账以费用中心账单为准，监控/用量图表仅供参考。

## 来源文档

- [用量监控](../../raw/model-user-guide/model-monitoring.md) · [官网](https://help.aliyun.com/zh/model-studio/model-monitoring)
- [模型用量](../../raw/model-user-guide/model-monitoring/model-usage-statistics.md) · [官网](https://help.aliyun.com/zh/model-studio/model-usage-statistics)
- [模型日志](../../raw/model-user-guide/model-monitoring/model-log.md) · [官网](https://help.aliyun.com/zh/model-studio/model-log)
- [模型监控](../../raw/model-user-guide/model-monitoring/model-telemetry.md) · [官网](https://help.aliyun.com/zh/model-studio/model-telemetry)
- [模型告警](../../raw/model-user-guide/model-monitoring/model-alert.md) · [官网](https://help.aliyun.com/zh/model-studio/model-alert)


