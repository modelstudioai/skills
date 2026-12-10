# managed agents api usage api

Managed Agents 用量 API 用于查询 Token 消耗、模型调用、工具调用和运行时长，支持工作空间（workspace）、Agent、Session 三个维度。接口分为两类：`POST /usage/summary` 返回一次性汇总及模型/工具明细，`POST /usage/trend` 按小时、UTC+8 自然日或自然月分页返回趋势数据。本文汇总两个接口的参数、指标口径与使用限制，便于开发者快速接入。

## 功能概览

| 接口 | 用途 | 支持维度 | 分页 |
| --- | --- | --- | --- |
| `POST /usage/summary` | 查询用量汇总及模型、工具明细 | `workspace`、`agent`、`session` | 无 |
| `POST /usage/trend` | 按时间段查询用量变化，每段含汇总及明细 | `workspace`、`agent` | 有（游标） |

- Session 维度仅支持汇总，固定返回该 Session 自创建以来的生命周期累计用量，不接受时间范围与粒度。
- 趋势结果按时间段升序返回；汇总接口不保证模型、工具明细数组的顺序。

详见 [Usage](../../raw/application-api-reference/managed-agents-api/usage-api.md) 与 [Usage 概览](../../raw/application-api-reference/managed-agents-api/usage-api/usage-api-overview.md)。

## 前提与认证

需先完成工作空间和 API Key 配置。请求使用两个环境变量：

```bash
export AGENTSTUDIO_URL="https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio"
export DASHSCOPE_API_KEY="<your-api-key>"
```

将 `{workspace_id}` 替换为工作空间 ID，请求头携带 `Authorization: Bearer $DASHSCOPE_API_KEY`。

一次请求只查询 Endpoint 对应工作空间的用量，账号与空间身份由鉴权网关提供，**请求体中的账号或空间字段不能覆盖网关身份**。

## 关键参数

### 公共参数

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `dimension` | string，必填 | 区分大小写。汇总支持 `workspace`/`agent`/`session`；趋势仅支持 `workspace`/`agent` |
| `agent_id` | string，条件必填 | `dimension=agent` 时必填，非空单值；其他维度不传 |
| `agent_version` | string，可选 | 仅 `agent` 维度可用。不传或 `null` 合并全部版本；不允许空字符串或纯空白，按原始字符串精确匹配，不去除首尾空格 |
| `time_range.start_time` / `end_time` | string | 带时区的秒级 RFC 3339，结束必须晚于开始 |
| `granularity` | string，可选 | `hour`、`day`、`month`；不传时自动选择，不接受显式 `null` |

维度与参数组合（汇总接口）：

| dimension | 必传 | 禁止传入 |
| --- | --- | --- |
| `workspace` | `time_range` | `agent_id`、`agent_version`、`session_id` |
| `agent` | `agent_id`、`time_range`（可选 `agent_version`） | `session_id` |
| `session` | `session_id` | Agent 筛选、`time_range`、`granularity` |

违反组合规则返回 HTTP 400 / `invalid_parameter`。完整字段定义见 [查询用量汇总](../../raw/application-api-reference/managed-agents-api/usage-api/usage-summary.md)。

### 趋势接口专有参数

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `page_size` | integer，可选 | 每页时间段数量，`1`～`100`，默认 `100`，不接受 `null` |
| `page_token` | string，可选 | 首次不传；续页原样传入上页 `next_page_token`，不接受 `null`、空串、纯空白或自行拼接的游标 |

### 时间格式与区间对齐

- 起止时间必须是带时区的秒级 RFC 3339 字符串，支持 `Z` 或数字偏移，秒可非零。**不接受** Unix 时间戳、缺少时区的字符串或小数秒（如 `...T10:00:00.123+08:00`）。
- 省略 `granularity` 时按原始区间自动选择：≤72 小时用 `hour`；>72 小时且终点不晚于起点在 UTC+8 下加 3 个日历月用 `day`；其余用 `month`。
- 服务按 UTC+8 将开始时间向前、结束时间向后对齐到完整时间段（整点 / 每日 00:00 / 每月 1 日 00:00），实际区间以响应 `query_range` 为准。例如 `hour` 粒度查询 10:15:30—14:00:01，实际统计 10:00:00—15:00:00；结束时间已在边界上则不再扩展。
- 所有区间左闭右开。响应时间统一 `+08:00`，运行时长按毫秒返回。

## 用量对象与指标口径

汇总的 `data.usage` 与趋势的 `data.points[].usage` 结构一致，包含 `total`（汇总）、`models`（按 `model_name` 分组）、`tools`（按 `source` + `tool_name` 分组，同名不同来源分别返回）。

每个指标为 `{"value": ..., "unit": ...}` 结构，`unit` 取值 `tokens`、`count`、`ms`、`ratio`（小数比例，`0.4` 即 40%）。

主要汇总指标：

| 字段 | 单位 | 口径 |
| --- | --- | --- |
| `input_tokens` / `output_tokens` / `total_tokens` | tokens | 输入、输出及两者之和；任一未知时 `total_tokens` 为 `null` |
| `cache_read_tokens` / `cache_creation_tokens` | tokens | 缓存读取 / 创建的输入 Token，已包含在输入用量中 |
| `cache_hit_ratio` | ratio | `cache_read_tokens / input_tokens`，保留 8 位小数四舍五入；输入为 0 或任一项未知时为 `null` |
| `model_call_count` | count | 按模型请求**结束**事件统计，含成功与失败 |
| `tool_call_count` | count | 按调用**开始**统计，含成功、失败和未结束的调用 |
| `builtin_tool_call_count` / `mcp_tool_call_count` / `custom_tool_call_count` | count | 按工具来源拆分的调用次数 |
| `turns` | count | `role=user` 事件数 |
| `steps` | count | 每次模型请求结束、每次工具调用开始各计一步 |
| `interrupt_error_count` | count | 非模型/工具类错误事件数 |
| `model_failed_count` / `tool_failed_count` | count | 模型失败次数 / 已确认的工具失败次数 |
| `runtime_ms` | ms | 已结算运行片段累计时长，未结算片段暂不计入 |

模型明细含 Token、缓存、`call_count`、`failed_count`；工具明细仅含 `call_count`、`failed_count`，不含 Token 与运行时长。名称或来源未知时保留明细项，相关字段可为 `null`。

## 使用方式

### 查询汇总

```bash
curl -X POST "$AGENTSTUDIO_URL/usage/summary" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "dimension": "agent",
    "agent_id": "agent_xxx",
    "agent_version": "1",
    "time_range": {
      "start_time": "2026-11-02T10:15:30+08:00",
      "end_time": "2026-11-02T14:00:01+08:00"
    },
    "granularity": "hour"
  }'
```

Session 累计用量只需 `{"dimension": "session", "session_id": "sesn_xxx"}`。响应顶层为 `request_id`、`data`；`data` 含 `query_range`（Session 维度不返回）、`data_updated_at`、`usage`。

### 查询趋势与分页

```bash
curl -X POST "$AGENTSTUDIO_URL/usage/trend" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "dimension": "workspace",
    "time_range": {
      "start_time": "2026-11-02T10:15:30+08:00",
      "end_time": "2026-11-02T14:00:01+08:00"
    },
    "granularity": "hour",
    "page_size": 1
  }'
```

响应额外包含 `granularity`（实际粒度）、`points[]`（每段含 `start_time`、`end_time`、`usage`）、`has_more`、`next_page_token`。续页时将 `next_page_token` 原样填入 `page_token`，并保持主账号、工作空间、维度、Agent、版本、**原始起止时间**、实际粒度和 `page_size` 完全一致——即使对齐后的 `query_range` 相同，也不能修改原始时间边界（等价的时区写法可互换）。分页细节见 [查询用量趋势](../../raw/application-api-reference/managed-agents-api/usage-api/usage-trend.md)。

## 限制与注意事项

- **明细上限**：单次模型 + 工具明细项合计最多 100,000（`total` 不计入）。汇总按整个查询范围计算，趋势按当前页计算；超出返回 HTTP 400 / `query_limit_exceeded`，不会静默截断或返回 Top N。可缩小时间范围、细化维度，或减小 `page_size`、改用更细粒度。
- **游标有效期**：每个 `page_token` 自生成起 15 分钟有效，重试不延长有效期；失效返回 HTTP 410 / `page_token_expired`，需去掉 `page_token` 从第一页重查。
- **数据非实时**：统计持续更新，最近的调用可能尚未入库，结果可能短暂命中缓存。`data_updated_at` 是本次结果中最近的已知来源更新时间，不代表该时刻前数据已全部统计完成，也不是请求时间；趋势各页的值可能不同。
- **空结果语义**：汇总无记录时保留 `usage.total` 结构与单位，`value` 为 `null`，`models`/`tools` 为 `[]`；趋势无记录时 `points=[]`，缺失时间段不补零。已有记录的时间段即使指标为 `0` 或 `null` 也会返回。
- **分页不锁快照**：续页从上页最后一个时间段之后开始，后补到已翻过时间段的数据不会重复返回；需要刷新时从第一页重查。
- **频率限制**：两个用量接口共用主账号 + 工作空间维度的限流，收到 HTTP 429 应降低并发并稍后重试。

> **注意**：`null` 与 `0` 语义不同——`null` 表示指标未知或无统计记录，`0` 表示已知的零用量，不要将 `null` 当作零处理。同理，Session 存在但尚无统计记录时返回 `value=null` 的空汇总，而非 404；只有 Session 不存在或不属于当前账号/工作空间才返回 404 / `not_found`。

> **注意**：`cache_read_tokens` 与 `cache_creation_tokens` 已计入输入 Token，计算总量时不要再次叠加；`total`、`models`、`tools` 是同一范围的不同视图，不应把总量与明细相加。比例类指标（如 `cache_hit_ratio`）跨范围合并时需先合计分子分母再重新计算，不能直接相加或取平均。比较汇总与趋势时使用相同查询条件并核对 `query_range`。

## 错误码

业务错误结构为 `{"type":"error","error":{"code","message"},"request_id"}`；认证/路由错误由网关返回顶层 `request_id`、`code`、`message`（如 HTTP 401 / `InvalidApiKey`）。

| HTTP | 错误码 | 处理方式 |
| --- | --- | --- |
| 400 | `invalid_parameter` | 按 `error.message` 修正维度、粒度、时间格式、分页大小或请求体 |
| 400 | `invalid_page_token` | 游标格式错误或续页条件不匹配；使用上页游标并保持条件一致（仅趋势） |
| 400 | `query_limit_exceeded` | 明细超 100,000，缩小范围或减小 `page_size` |
| 404 | `not_found` | Session 不存在或归属不符（仅 Session 汇总） |
| 410 | `page_token_expired` | 移除 `page_token` 从第一页重查（仅趋势） |
| 429 | `rate_limit` | 降低并发稍后重试 |
| 503 | `service_unavailable` | 稍后重试 |
| 500 | `internal_error` | 保留 `request_id` 排查 |

## 来源文档

- [Usage](../../raw/application-api-reference/managed-agents-api/usage-api.md) · [官网](https://help.aliyun.com/zh/model-studio/usage-api)
- [Usage 概览](../../raw/application-api-reference/managed-agents-api/usage-api/usage-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/usage-api-overview)
- [查询用量汇总](../../raw/application-api-reference/managed-agents-api/usage-api/usage-summary.md) · [官网](https://help.aliyun.com/zh/model-studio/usage-summary)
- [查询用量趋势](../../raw/application-api-reference/managed-agents-api/usage-api/usage-trend.md) · [官网](https://help.aliyun.com/zh/model-studio/usage-trend)


