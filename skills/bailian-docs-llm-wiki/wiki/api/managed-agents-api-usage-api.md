# managed agents api usage api

Managed Agents 用量 API 提供对 Token 消耗、模型调用、工具调用及运行时长的查询能力，支持按工作空间（Workspace）、Agent 或 Session 维度获取数据。开发者可通过该接口实现成本监控、性能分析及异常排查，主要包含“用量汇总”和“用量趋势”两个核心接口。

## 核心功能与接口

用量 API 主要分为两类查询场景，具体定义参见 [Usage 概览](../../raw/application-api-reference/managed-agents-api/usage-api/usage-api-overview.md)：

1.  **查询用量汇总 (`POST /usage/summary`)**
    *   **用途**：获取指定时间范围内工作空间或 Agent 的总量统计，以及单个 Session 自创建以来的累计用量。
    *   **返回内容**：包含 `total`（汇总指标）、`models`（按模型分组明细）和 `tools`（按工具来源和名称分组明细）。
    *   **特点**：一次性返回全部明细，不支持分页；Session 维度固定查询生命周期累计值，不使用时间范围参数。

2.  **查询用量趋势 (`POST /usage/trend`)**
    *   **用途**：按小时、自然日或自然月分页查询工作空间或 Agent 的用量变化趋势。
    *   **返回内容**：每个时间段（Point）包含该时段的 `total`、`models` 和 `tools` 明细。
    *   **特点**：支持分页，结果按时间升序排列；仅支持 `workspace` 和 `agent` 维度，不支持 `session`。

## 关键参数说明

### 通用参数
*   **认证与环境**：请求需携带有效的 API Key，基地址由环境变量 `AGENTSTUDIO_URL` 指定，格式为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio`。
*   **时间格式**：起止时间必须使用带时区的秒级 RFC 3339 字符串（如 `2026-11-02T10:00:30+08:00`），不接受 Unix 时间戳或缺少时区的字符串。响应中的时间统一转换为 UTC+8 (`+08:00`)。

### 维度与筛选 (`dimension`)
*   **`workspace`**：查询当前工作空间整体用量。必传 `time_range`，不传 `agent_id` 或 `session_id`。
*   **`agent`**：查询指定 Agent 的用量。必传 `agent_id` 和 `time_range`，可选 `agent_version`（不传则合并所有版本）。
*   **`session`**：查询指定 Session 的累计用量。仅用于 `/usage/summary`，必传 `session_id`，**不传** `time_range` 和 `granularity`。

### 粒度选择 (`granularity`)
若未显式指定 `granularity`，系统将根据时间区间自动选择：
*   **Hour**：区间不超过 72 小时。
*   **Day**：区间超过 72 小时，且终点在起点后 3 个日历月内（UTC+8）。
*   **Month**：其他情况。
> **注意**：实际统计区间会按 UTC+8 对齐到完整的时间段边界（如整点、每日 00:00、每月 1 日 00:00）。响应的 `query_range` 字段将返回对齐后的实际起止时间。

## 数据结构与指标解读

用量对象结构在汇总和趋势接口中保持一致，详见 [Usage 概览](../../raw/application-api-reference/managed-agents-api/usage-api/usage-api-overview.md)。每个指标包含 `value` 和 `unit` 两个字段。

### 主要指标 (`total`)
| 字段 | 单位 | 说明 |
| :--- | :--- | :--- |
| `input_tokens` / `output_tokens` | tokens | 输入/输出 Token 数 |
| `total_tokens` | tokens | 输入与输出之和（任一项未知则为 null） |
| `cache_read_tokens` | tokens | 缓存读取 Token 数（已包含在 input 中，勿重复叠加） |
| `cache_hit_ratio` | ratio | 缓存命中率 (0.4 表示 40%) |
| `model_call_count` | count | 模型调用次数（含成功与失败） |
| `tool_call_count` | count | 工具调用次数（含成功、失败及未结束） |
| `runtime_ms` | ms | 已结算的运行时长（毫秒） |
| `turns` | count | 交互轮数（基于 `role=user` 事件） |

### 明细数组 (`models` & `tools`)
*   **Models**：按 `model_name` 分组，包含该模型的 Token 消耗、调用次数及失败次数。
*   **Tools**：按 `source` (builtin/mcp/custom) 和 `tool_name` 分组，仅包含调用次数和失败次数，**不包含** Token 或运行时长指标。

## 限制与注意事项

1.  **数据更新延迟**：统计结果随用量处理持续更新，最近发生的调用可能尚未反映在结果中。`data_updated_at` 仅表示已知数据的最新更新时间，不代表数据完全同步。
2.  **空值处理**：指标未知时 `value` 为 `null`，已知零用量返回 `0`。**严禁**将 `null` 当作 `0` 进行计算。
3.  **明细上限**：单次请求返回的模型与工具明细项合计上限为 **100,000**。超出时返回 HTTP 400 `query_limit_exceeded`。建议缩小时间范围、切换更细粒度或减小 `page_size`。
4.  **分页游标有效期**：趋势接口的 `next_page_token` 有效期为 **15 分钟**。续页时必须保持原始查询条件（账号、空间、维度、Agent、时间边界等）完全一致，否则返回 HTTP 400 `invalid_page_token`。游标过期返回 HTTP 410 `page_token_expired`，需重新从第一页查询。
5.  **频率限制**：两个用量接口共用主账号和工作空间维度的 QPS 限制，收到 HTTP 429 时应降低并发并重试。

## 错误码参考

常见错误码及处理方式如下（详细列表见 [Usage 概览](../../raw/application-api-reference/managed-agents-api/usage-api/usage-api-overview.md)）：

*   **400 `invalid_parameter`**：参数格式错误、不支持的维度或粒度、时间格式非法。
*   **400 `query_limit_exceeded`**：明细项超过 100,000 上限。
*   **404 `not_found`**：Session ID 不存在或不属于当前工作空间（仅 Session 汇总）。
*   **410 `page_token_expired`**：分页游标失效。
*   **429 `rate_limit`**：触发频率限制。

## 来源文档

- [Usage](../../raw/application-api-reference/managed-agents-api/usage-api.md) · [官网](https://help.aliyun.com/zh/model-studio/usage-api)
- [Usage 概览](../../raw/application-api-reference/managed-agents-api/usage-api/usage-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/usage-api-overview)
- [查询用量汇总](../../raw/application-api-reference/managed-agents-api/usage-api/usage-summary.md) · [官网](https://help.aliyun.com/zh/model-studio/usage-summary)
- [查询用量趋势](../../raw/application-api-reference/managed-agents-api/usage-api/usage-trend.md) · [官网](https://help.aliyun.com/zh/model-studio/usage-trend)


