# managed agents api usage api

Managed Agents Usage API 用于查询工作空间、Agent 或 Session 的 Token 消耗、模型调用、工具调用和运行时长。它提供两个接口：`POST /usage/summary`（用量汇总）和 `POST /usage/trend`（用量趋势分页查询），支持按小时、UTC+8 自然日或自然月粒度统计。本文整合了 [Usage](../../raw/application-api-reference/managed-agents-api/usage-api.md)、[查询用量汇总](../../raw/application-api-reference/managed-agents-api/usage-api/usage-summary.md) 和 [查询用量趋势](../../raw/application-api-reference/managed-agents-api/usage-api/usage-trend.md) 三篇文档的核心内容。

## 前提条件

- 已完成工作空间和 API Key 配置。
- 设置环境变量：

```bash
export AGENTSTUDIO_URL="https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio"
export DASHSCOPE_API_KEY="your-api-key"
```

将 `{workspace_id}` 替换为实际工作空间 ID。一次请求只查询 Endpoint 对应工作空间的用量，请求体中的账号或空间字段不能覆盖网关身份。

## 接口总览

| 接口 | 用途 | 支持维度 |
| --- | --- | --- |
| `POST /usage/summary` | 查询用量汇总及模型、工具明细 | workspace、agent、session |
| `POST /usage/trend` | 分页查询用量趋势，每个时间段含汇总及明细 | workspace、agent |

> **注意**：Session 维度仅 summary 接口支持，trend 接口不支持 session 维度。Session 汇总固定查询生命周期累计用量，不使用时间范围和粒度参数。

## 关键参数

### 公共参数

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `dimension` | string | 是 | `workspace`、`agent` 或 `session`（仅 summary），区分大小写 |
| `agent_id` | string | 条件 | `dimension=agent` 时必填，非空单值 |
| `agent_version` | string | 否 | 仅 agent 维度可用；不传或 `null` 合并全部版本；按原始字符串精确匹配，不去除首尾空格 |
| `session_id` | string | 条件 | `dimension=session` 时必填（仅 summary） |
| `time_range` | object | 条件 | workspace/agent 维度必填；session 维度不接受 |
| `granularity` | string | 否 | `hour`、`day`、`month`；不传时自动选择；session 维度不传 |

### trend 专有参数

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `page_size` | integer | 否 | 每页时间段数量，1～100，默认 100 |
| `page_token` | string | 否 | 续页时传入上一页的 `next_page_token`，首次不传 |

### 各维度参数组合

| dimension | 必传参数 | 不可传参数 |
| --- | --- | --- |
| `workspace` | `time_range` | `agent_id`、`agent_version`、`session_id` |
| `agent` | `agent_id`、`time_range` | `session_id` |
| `session`（仅 summary） | `session_id` | `agent_id`、`agent_version`、`time_range`、`granularity` |

违反参数组合规则返回 HTTP 400 / `invalid_parameter`。

## 时间范围与粒度

详细规则见 [Usage](../../raw/application-api-reference/managed-agents-api/usage-api.md)。

### 时间格式

起止时间使用带时区的秒级 RFC 3339 字符串，支持 `Z` 或数字偏移。秒可以非零，无需对齐整分钟。**不接受** Unix 时间戳、缺少时区的字符串或小数秒。响应时间统一使用 `+08:00`。

### 自动选择粒度

省略 `granularity` 时按原始请求区间自动选择：

| 原始区间 | 粒度 |
| --- | --- |
| ≤ 72 小时 | `hour` |
| > 72 小时，且终点不晚于起点在 UTC+8 下加 3 个日历月 | `day` |
| 其他 | `month` |

### 实际统计区间

服务按 UTC+8 将开始时间向前、结束时间向后对齐到完整时间段边界（整点 / 每日 00:00 / 每月 1 日 00:00）。区间左闭右开。实际区间由响应的 `query_range` 给出。

例如指定 `hour` 查询 10:15:30—14:00:01，实际统计 10:00:00—15:00:00。

## 用量对象结构

汇总响应的 `data.usage` 与趋势响应的 `data.points[].usage` 使用相同结构，包含三个部分：

### total — 汇总指标

| 字段 | 单位 | 说明 |
| --- | --- | --- |
| `input_tokens` | tokens | 模型输入 Token 数 |
| `output_tokens` | tokens | 模型输出 Token 数 |
| `total_tokens` | tokens | 输入 + 输出之和；任一项未知时为 null |
| `cache_read_tokens` | tokens | 缓存读取的输入 Token 数 |
| `cache_creation_tokens` | tokens | 创建缓存的输入 Token 数 |
| `cache_hit_ratio` | ratio | cache_read / input，保留 8 位小数 |
| `model_call_count` | count | 模型调用次数（含成功和失败） |
| `tool_call_count` | count | 工具调用次数（含成功、失败和未结束） |
| `builtin_tool_call_count` | count | 内置工具调用次数 |
| `mcp_tool_call_count` | count | MCP 工具调用次数 |
| `custom_tool_call_count` | count | 自定义工具调用次数 |
| `turns` | count | 交互轮数（role=user 事件计数） |
| `steps` | count | 执行步骤数 |
| `interrupt_error_count` | count | 非模型/工具类错误事件数 |
| `model_failed_count` | count | 模型调用失败次数 |
| `tool_failed_count` | count | 工具调用失败次数 |
| `runtime_ms` | ms | 已结算运行片段累计时长 |

> **注意**：缓存读取和缓存创建 Token 已属于输入用量，计算 `total_tokens` 时不要再次叠加。`total`、`models`、`tools` 是同一范围的不同统计视图，不应将总量与明细重复相加。

### models — 模型明细

按 `model_name` 分组，每项包含 `input_tokens`、`output_tokens`、`total_tokens`、`cache_read_tokens`、`cache_creation_tokens`、`cache_hit_ratio`、`call_count`、`failed_count`。

### tools — 工具明细

按 `source`（`builtin` / `mcp` / `custom`）和 `tool_name` 分组，每项仅包含 `call_count` 和 `failed_count`，不含 Token 或运行时长指标。同名但来源不同的工具分别返回。

### 指标值约定

每个指标包含 `value` 和 `unit`。指标未知时 `value` 为 `null`（保留单位），已知零用量返回 `0`。**不要将 `null` 当作零**。比例指标需合计分子分母后重新计算，不能直接相加或平均。

## 使用示例

### 查询工作空间用量汇总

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

### 查询 Agent 指定版本汇总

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

### 查询 Session 累计用量

```bash
curl -X POST "$AGENTSTUDIO_URL/usage/summary" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "dimension": "session",
    "session_id": "sesn_xxx"
  }'
```

### 查询用量趋势（分页）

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

续页时将上一页返回的 `next_page_token` 原样传入 `page_token`，保持所有查询条件不变。详见 [查询用量趋势](../../raw/application-api-reference/managed-agents-api/usage-api/usage-trend.md)。

## 分页机制（trend 接口）

- 游标有效期 **15 分钟**，重试不延长有效期。失效返回 HTTP 410 / `page_token_expired`，需去掉 `page_token` 从第一页重查。
- 续页必须保持同一主账号、工作空间、维度、Agent、版本、原始起止时间、实际粒度及 `page_size`。等价时区写法可互换，但不能修改原始时间边界。
- 只返回有统计记录的时间段，缺失时间段不自动补零。
- 分页期间数据可能继续更新，游标不锁定快照。需要刷新时从第一页重查。
- `has_more=true` 时 `next_page_token` 为非空字符串；末页为 `null`。

## 限制与注意事项

### 明细项上限

模型与工具明细项合计上限 **100,000**（`total` 不计入）。汇总按整个查询范围计算，趋势按当前页计算。超出返回 HTTP 400 / `query_limit_exceeded`，不返回截断结果。处理方式：缩小时间范围、查询更具体维度，或减小 `page_size`。

### 数据时效性

- 统计结果持续更新，最近调用可能尚未出现。结果可能短暂命中缓存。
- `data_updated_at` 表示本次结果中最近的已知来源更新时间，不代表该时刻前数据已全部统计完成。

### 频率限制

两个用量接口共用主账号和工作空间维度的频率限制。收到 HTTP 429 时降低并发并稍后重试。

### 空结果处理

- **汇总无记录**：保留 `usage.total` 及各指标单位，`value` 为 `null`，`models`/`tools` 为 `[]`。
- **趋势无记录**：返回空 `points`、`has_more=false`、`next_page_token=null`。
- **Session 存在但无记录**：指标 `value` 为 `null`，不返回 404。

## 错误码速查

| HTTP | 错误码 | 说明 |
| --- | --- | --- |
| 400 | `invalid_parameter` | 参数不合法（维度、粒度、时间格式、分页大小等） |
| 400 | `invalid_page_token` | 游标格式错误或查询条件不匹配（仅 trend） |
| 400 | `query_limit_exceeded` | 明细项超过 100,000 |
| 404 | `not_found` | Session 不存在或不属于当前账号/空间（仅 session 汇总） |
| 410 | `page_token_expired` | 游标已失效，从第一页重查（仅 trend） |
| 429 | `rate_limit` | 频率超限，降低并发重试 |
| 500 | `internal_error` | 内部异常，保留 request_id 排查 |
| 503 | `service_unavailable` | 服务暂不可用，稍后重试 |

认证错误（如 HTTP 401 / `InvalidApiKey`）由网关返回，结构与业务错误不同（顶层 `request_id`、`code`、`message`）。

## 来源文档

- [Usage](../../raw/application-api-reference/managed-agents-api/usage-api.md) · [官网](https://help.aliyun.com/zh/model-studio/usage-api)
- [查询用量趋势](../../raw/application-api-reference/managed-agents-api/usage-api/usage-trend.md) · [官网](https://help.aliyun.com/zh/model-studio/usage-trend)
- [查询用量汇总](../../raw/application-api-reference/managed-agents-api/usage-api/usage-summary.md) · [官网](https://help.aliyun.com/zh/model-studio/usage-summary)


