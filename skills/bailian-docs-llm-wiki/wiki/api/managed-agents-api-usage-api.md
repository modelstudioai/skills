# managed agents api usage api

Usage API 用于查询 Managed Agents 的 Token 消耗、模型调用、工具调用和运行时长，支持工作空间（workspace）、Agent 与 Session 三种维度。它提供两个接口：`POST /usage/summary` 返回指定范围的用量汇总及模型、工具明细；`POST /usage/trend` 按小时、UTC+8 自然日或自然月分页返回用量趋势。本文汇总接入方式、关键参数、时间对齐规则与限制，细节以 [Usage](../../raw/application-api-reference/managed-agents-api/usage-api.md) 为准。

## 前提与认证

- 已完成工作空间和 API Key 配置，API Key 必须有权访问目标工作空间。
- 基地址通过环境变量 `AGENTSTUDIO_URL` 表示，一次请求只查询 Endpoint 对应工作空间的用量，账号和空间由鉴权网关确定，**请求体中的账号或空间字段不能覆盖网关身份**。

```bash
export AGENTSTUDIO_URL="https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio"
```

请求头统一携带 `Authorization: Bearer $DASHSCOPE_API_KEY` 和 `Content-Type: application/json`。

## 接口一览

| 接口 | 用途 | 支持维度 | 分页 |
| --- | --- | --- | --- |
| `POST /usage/summary` | 用量汇总 + 模型/工具明细 | `workspace`、`agent`、`session` | 无 |
| `POST /usage/trend` | 按时间段返回用量变化 | `workspace`、`agent` | 有（游标） |

> **注意**：`session` 维度仅 [查询用量汇总](../../raw/application-api-reference/managed-agents-api/usage-api/usage-summary.md) 支持，且固定统计 Session 自创建以来的生命周期累计用量，不接受 `time_range` 和 `granularity`；[查询用量趋势](../../raw/application-api-reference/managed-agents-api/usage-api/usage-trend.md) 传入 `session` 会返回 HTTP 400 / `invalid_parameter`。

## 关键参数

### 维度与筛选

`dimension` 必填、区分大小写，取值仅为小写 `workspace`、`agent`、`session`。三个维度的参数组合：

| dimension | 必传 | 可选 | 禁止传入 |
| --- | --- | --- | --- |
| `workspace` | `time_range` | `granularity` | `agent_id`、`agent_version`、`session_id` |
| `agent` | `agent_id`、`time_range` | `agent_version`、`granularity` | `session_id` |
| `session` | `session_id` | — | Agent 筛选、`time_range`、`granularity` |

- `agent_id`、`session_id` 必须为非空、非纯空白的单个字符串；`session_id` 使用创建 Session 时返回的 ID。
- `agent_version` 不传或为 `null` 时合并全部版本；不能是空字符串或纯空白，按原始字符串精确匹配，**不自动去除首尾空格**。
- `time_range`、`granularity` 不接受显式 `null`。违反组合约束返回 HTTP 400 / `invalid_parameter`。

### 时间范围与粒度

`time_range.start_time` / `end_time` 使用带时区的秒级 RFC 3339 字符串（支持 `Z` 或数字偏移），秒可以非零，无需对齐整分钟；结束时间必须晚于开始时间。不接受 Unix 时间戳、缺少时区的字符串或小数秒。响应时间统一使用 `+08:00`。

省略 `granularity` 时按原始请求区间自动选择：

| 原始区间 | 使用粒度 |
| --- | --- |
| ≤ 72 小时 | `hour` |
| > 72 小时，且终点不晚于起点在 UTC+8 下加 3 个日历月 | `day` |
| 其他 | `month` |

服务按 UTC+8 将开始时间向前、结束时间向后对齐到完整时间段（`hour` 对齐整点，`day` 对齐每日 00:00，`month` 对齐每月 1 日 00:00），实际区间由响应的 `query_range` 给出，均为**左闭右开**。例如指定 `hour` 查询 10:15:30—14:00:01，实际统计 10:00:00—15:00:00；结束时间已在边界上时不再扩展。

### 分页参数（仅 trend）

- `page_size`：每页时间段数量，`1`～`100`，默认 `100`，不接受显式 `null`。
- `page_token`：首次不传；续页原样传入上一页的 `next_page_token`，不要解析或自行拼接。
- 续页必须保持同一主账号、工作空间、维度、Agent、版本、**原始起止时间**、实际粒度及 `page_size`。等价时区写法可互换，但即使对齐后的 `query_range` 相同，也不能修改原始时间边界。
- 游标自生成起有效期 15 分钟，重试不延长有效期；失效返回 HTTP 410 / `page_token_expired`，需去掉 `page_token` 从第一页重查。

## 使用方式

### 查询工作空间汇总

```bash
curl -X POST "$AGENTSTUDIO_URL/usage/summary" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "dimension": "workspace",
    "time_range": {
      "start_time": "2026-11-02T10:15:30+08:00",
      "end_time": "2026-11-02T14:00:01+08:00"
    },
    "granularity": "hour"
  }'
```

查询指定 Agent 时改为 `"dimension": "agent"` 并添加 `agent_id`（可选 `agent_version`）；查询 Session 累计用量只需 `dimension` 和 `session_id` 两个字段。

### 查询用量趋势并翻页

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

响应中 `has_more=true` 时，将 `next_page_token` 原样填入下一次请求的 `page_token`，其余条件保持不变；末页 `has_more=false`、`next_page_token=null`。

### 响应结构

两个接口的用量对象结构一致（summary 的 `data.usage` 与 trend 的 `data.points[].usage`）：

- `total`：汇总指标，含 `input_tokens`、`output_tokens`、`total_tokens`、`cache_read_tokens`、`cache_creation_tokens`、`cache_hit_ratio`、`model_call_count`、`tool_call_count`（及 builtin/mcp/custom 分项）、`turns`、`steps`、`interrupt_error_count`、`model_failed_count`、`tool_failed_count`、`runtime_ms`。
- `models[]`：按 `model_name` 分组，含 Token、缓存指标及 `call_count`、`failed_count`。
- `tools[]`：按 `source`（`builtin` / `mcp` / `custom`）和 `tool_name` 分组，仅含 `call_count`、`failed_count`，不含 Token 或时长指标。

每个指标为 `{"value": ..., "unit": ...}` 结构，`unit` 取 `tokens`、`count`、`ms`、`ratio`。其他顶层字段：

- `query_range`：对齐后的实际区间（summary 的 session 维度不返回；trend 各页保持一致，是整次查询区间而非当前页范围）。
- `data_updated_at`：本次结果中最近的已知来源更新时间，可能为 `null`；trend 不同页的值可能不同。
- trend 额外返回 `granularity`、`points[]`（按 `start_time` 升序）、`has_more`、`next_page_token`。

## 限制和注意事项

- **明细上限 100,000**：单次模型与工具明细项合计上限为 100,000（`total` 不计入），summary 按整个查询范围计算，trend 按当前页计算。超出返回 HTTP 400 / `query_limit_exceeded`，不返回截断结果；可缩小时间范围、改用更细维度、减小 `page_size` 或改用更细粒度。
- **`null` 不等于 0**：指标未知时保留对象和单位（如 `{"value": null, "unit": "tokens"}`），已知零用量才返回 `0`。Session 存在但尚无统计记录时同样返回 `null` 指标和空明细数组，不会误报 Session 不存在。
- **Token 口径**：缓存读取和缓存创建 Token 已属于输入用量，计算 `total_tokens` 时不要再次叠加；`total`、`models`、`tools` 是同一范围的不同视图，不应重复相加。比例指标（如 `cache_hit_ratio`）需合计分子、分母后重新计算，不能直接相加或平均。
- **计数口径差异**：`model_call_count` 按模型请求结束事件统计（含成功和失败）；`tool_call_count` 按调用开始统计（含尚未结束的调用），而 `tool_failed_count` 仅计已确认的失败。`runtime_ms` 只累计已结算的运行片段。
- **数据延迟**：统计随用量处理持续更新，最近发生的调用可能尚未出现在结果中，连续请求可能短暂命中缓存。`data_updated_at` 不代表该时刻之前的数据已全部统计完成。
- **趋势分页不锁定快照**：只返回有统计记录的时间段，缺失时间段不补零；续页从上一页最后一个时间段之后开始，后补到已翻过时间段的数据不会重复返回，需要刷新时从第一页重查。
- **频率限制**：两个接口共用主账号和工作空间维度的频率限制，收到 HTTP 429 / `rate_limit` 时降低并发并稍后重试。
- **错误码速查**：400 `invalid_parameter` / `invalid_page_token` / `query_limit_exceeded`；404 `not_found`（仅 Session 汇总）；410 `page_token_expired`（仅趋势）；429 `rate_limit`；503 `service_unavailable`；500 `internal_error`（保留 `request_id` 排查）。业务错误为 `type=error` 嵌套结构，认证/路由错误由网关返回顶层 `code`、`message`，详见 [Usage](../../raw/application-api-reference/managed-agents-api/usage-api.md) 的错误码章节。

## 来源文档

- [查询用量汇总](../../raw/application-api-reference/managed-agents-api/usage-api/usage-summary.md) · [官网](https://help.aliyun.com/zh/model-studio/usage-summary)
- [查询用量趋势](../../raw/application-api-reference/managed-agents-api/usage-api/usage-trend.md) · [官网](https://help.aliyun.com/zh/model-studio/usage-trend)
- [Usage](../../raw/application-api-reference/managed-agents-api/usage-api.md) · [官网](https://help.aliyun.com/zh/model-studio/usage-api)


