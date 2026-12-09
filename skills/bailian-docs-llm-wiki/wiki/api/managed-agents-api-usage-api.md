# managed agents api usage api

Managed Agents Usage API 用于查询工作空间、Agent 和 Session 的 Token 消耗、模型调用次数、工具调用次数及运行时长。提供两个接口：用量汇总（`POST /usage/summary`）和用量趋势（`POST /usage/trend`），分别适用于获取指定范围的总量统计和按时间粒度分页查看变化趋势。

## 前提条件

- 已完成工作空间和 API Key 配置。
- 设置环境变量 `AGENTSTUDIO_URL`（格式：`https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio`）和 `DASHSCOPE_API_KEY`。
- 一次请求只查询 Endpoint 对应工作空间的用量，请求体中的账号或空间字段不能覆盖网关身份。

详细认证方式参见 [Usage 概览](../../raw/application-api-reference/managed-agents-api/usage-api/usage-api-overview.md)。

## 接口一览

| 接口 | 用途 | 支持维度 |
|------|------|----------|
| `POST /usage/summary` | 查询用量汇总及模型、工具明细 | workspace、agent、session |
| `POST /usage/trend` | 分页查询用量趋势，每个时间段含汇总及明细 | workspace、agent |

> **注意**：Session 维度仅支持汇总查询，不支持趋势查询；Session 汇总固定返回生命周期累计用量，不接受 `time_range` 和 `granularity` 参数。

## 关键参数

### 公共参数

| 参数 | 类型 | 说明 |
|------|------|------|
| `dimension` | string（必填） | 查询维度：`workspace`、`agent`、`session`（趋势接口不支持 session） |
| `agent_id` | string（条件必填） | `dimension=agent` 时必填 |
| `agent_version` | string（可选） | 仅 agent 维度可用，不传时合并全部版本；按原始字符串精确匹配 |
| `time_range.start_time` | string（条件必填） | 带时区的秒级 RFC 3339，如 `2026-11-02T10:15:30+08:00` |
| `time_range.end_time` | string（条件必填） | 同上，必须晚于开始时间 |
| `granularity` | string（可选） | `hour`、`day`、`month`；省略时自动选择 |

### 趋势接口额外参数

| 参数 | 类型 | 说明 |
|------|------|------|
| `page_size` | integer（可选） | 每页时间段数量，1～100，默认 100 |
| `page_token` | string（可选） | 续页时传入上一页的 `next_page_token`，首次不传 |

### 时间格式要求

- 必须使用带时区的秒级 RFC 3339 字符串，支持 `Z` 或数字偏移。
- **不接受** Unix 时间戳、缺少时区的字符串或小数秒。
- 响应时间统一使用 `+08:00`。

### 自动粒度选择

省略 `granularity` 时，系统根据请求区间自动决定：

| 原始区间 | 使用粒度 |
|----------|----------|
| ≤ 72 小时 | `hour` |
| > 72 小时，终点不超过起点 + 3 个日历月（UTC+8） | `day` |
| 其他 | `month` |

服务按 UTC+8 将起止时间对齐到完整时间段边界（整点 / 每日 00:00 / 每月 1 日 00:00），实际区间由响应的 `query_range` 给出，左闭右开。

## 用量指标结构

汇总响应的 `data.usage` 与趋势响应的 `data.points[].usage` 共用相同结构，包含 `total`（汇总）、`models`（模型明细）、`tools`（工具明细）三部分。每个指标为 `{value, unit}` 对象。

### 汇总指标（total）

| 字段 | 单位 | 说明 |
|------|------|------|
| `input_tokens` | tokens | 模型输入 Token 数 |
| `output_tokens` | tokens | 模型输出 Token 数 |
| `total_tokens` | tokens | 输入 + 输出之和 |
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
| `model_failed_count` | count | 模型调用失败次数 |
| `tool_failed_count` | count | 工具调用失败次数 |
| `interrupt_error_count` | count | 非模型/工具类错误事件数 |
| `runtime_ms` | ms | 已结算运行片段累计时长 |

> **注意**：`cache_read_tokens` 和 `cache_creation_tokens` 已包含在 `input_tokens` 中，计算 `total_tokens` 时不要重复叠加。`null` 表示未知，不等于零。比例指标需合计分子分母后重新计算，不能直接相加或平均。

### 模型明细（models）

按 `model_name` 分组，每项包含 `input_tokens`、`output_tokens`、`total_tokens`、缓存相关指标、`call_count`、`failed_count`。

### 工具明细（tools）

按 `source`（`builtin` / `mcp` / `custom`）和 `tool_name` 分组，仅包含 `call_count` 和 `failed_count`，不含 Token 或运行时长。

完整字段定义参见 [Usage 概览](../../raw/application-api-reference/managed-agents-api/usage-api/usage-api-overview.md)。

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

更多请求示例参见 [查询用量汇总](../../raw/application-api-reference/managed-agents-api/usage-api/usage-summary.md)。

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
    "page_size": 10
  }'
```

续页时将上一页返回的 `next_page_token` 传入 `page_token`，保持所有查询条件不变。详见 [查询用量趋势](../../raw/application-api-reference/managed-agents-api/usage-api/usage-trend.md)。

## 限制与注意事项

### 数据量限制

- 单次查询模型与工具明细项合计上限 **100,000**（汇总按整个查询范围计算，趋势按当前页计算）。超出返回 `query_limit_exceeded`，不会截断返回部分结果。
- 汇总接口不分页；趋势接口 `page_size` 最大 100 个时间段。

### 分页游标

- 游标有效期 **15 分钟**，重试不延长有效期。失效返回 HTTP 410 / `page_token_expired`，需从第一页重查。
- 续页必须保持同一主账号、工作空间、维度、Agent、版本、原始起止时间、实际粒度及 `page_size`。
- 分页期间数据可能继续更新，游标不锁定快照；已翻过时间段后补的数据不会在后续页重复返回。

### 数据时效性

- 最近发生的调用可能尚未出现在结果中，连续请求不保证立即反映最新统计。
- `data_updated_at` 表示本次结果中最近的已知来源更新时间，不代表该时刻之前的数据已全部统计完成。
- 趋势接口只返回有记录的时间段，缺失时间段不自动补零。

### 频率限制

两个用量接口共用主账号和工作空间维度的频率限制，收到 HTTP 429 时降低并发并稍后重试。

## 错误码速查

| HTTP 状态码 | 错误码 | 处理方式 |
|-------------|--------|----------|
| 400 | `invalid_parameter` | 根据 message 修正参数 |
| 400 | `invalid_page_token` | 使用上页返回的游标，保持条件一致（仅趋势） |
| 400 | `query_limit_exceeded` | 缩小时间范围或减小 page_size |
| 404 | `not_found` | Session 不存在或不属于当前工作空间（仅 Session 汇总） |
| 410 | `page_token_expired` | 去掉 page_token 从第一页重查（仅趋势） |
| 429 | `rate_limit` | 降低并发，稍后重试 |
| 503 | `service_unavailable` | 稍后重试 |
| 500 | `internal_error` | 保留 request_id 排查 |

## 来源文档

- [Usage](../../raw/application-api-reference/managed-agents-api/usage-api.md) · [官网](https://help.aliyun.com/zh/model-studio/usage-api)
- [Usage 概览](../../raw/application-api-reference/managed-agents-api/usage-api/usage-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/usage-api-overview)
- [查询用量汇总](../../raw/application-api-reference/managed-agents-api/usage-api/usage-summary.md) · [官网](https://help.aliyun.com/zh/model-studio/usage-summary)
- [查询用量趋势](../../raw/application-api-reference/managed-agents-api/usage-api/usage-trend.md) · [官网](https://help.aliyun.com/zh/model-studio/usage-trend)


