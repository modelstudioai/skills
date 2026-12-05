# managed agents api usage api

Usage API 用于查询 Managed Agents 的 Token 消耗、模型调用次数、工具调用次数和运行时长等用量数据。支持按工作空间（workspace）、Agent 或 Session 维度获取汇总，以及按小时/天/月查看用量变化趋势。本文整合了 [Usage](../../raw/application-api-reference/managed-agents-api/usage-api.md) 总览及其两个子接口的核心信息，供开发者快速接入。

## 接口列表

| 接口 | 方法 | 用途 |
|------|------|------|
| `/usage/summary` | POST | 查询工作空间、Agent 或 Session 的用量汇总及模型/工具明细 |
| `/usage/trend` | POST | 分页查询工作空间或 Agent 的用量趋势，每个时间段包含汇总及明细 |

详细参数与示例分别见 [查询用量汇总](../../raw/application-api-reference/managed-agents-api/usage-api/usage-summary.md) 和 [查询用量趋势](../../raw/application-api-reference/managed-agents-api/usage-api/usage-trend.md)。

## 前提条件

- 已完成工作空间和 API Key 配置。
- API 基地址格式：`https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio`
- 请求头需携带 `Authorization: Bearer $DASHSCOPE_API_KEY`。
- 一次请求只查询 Endpoint 对应工作空间的用量，账号和空间由鉴权网关确定，不可通过请求体覆盖。

## 查询维度与关键参数

### 维度对比

| dimension | summary 支持 | trend 支持 | 说明 |
|-----------|:---:|:---:|------|
| `workspace` | ✅ | ✅ | 当前工作空间整体用量 |
| `agent` | ✅ | ✅ | 指定 Agent 的用量，可选限定版本 |
| `session` | ✅ | ❌ | 指定 Session 的生命周期累计用量 |

> **注意**：`session` 维度仅 summary 接口支持，trend 接口不支持。Session 查询不接受 `time_range` 和 `granularity` 参数，传入会返回 HTTP 400。

### 公共参数

| 参数 | 类型 | 必填性 | 说明 |
|------|------|--------|------|
| `dimension` | string | 必填 | `workspace` / `agent` / `session`（区分大小写） |
| `agent_id` | string | agent 维度必填 | 非空单值字符串 |
| `agent_version` | string | 可选 | 仅 agent 维度可用；不传时合并全部版本；精确匹配，不自动 trim |
| `session_id` | string | session 维度必填 | 创建 Session 时返回的 ID |
| `time_range.start_time` | string | workspace/agent 必填 | RFC 3339 带时区秒级时间，如 `2026-11-02T10:15:30+08:00` |
| `time_range.end_time` | string | workspace/agent 必填 | 必须晚于 start_time |
| `granularity` | string | 可选 | `hour` / `day` / `month`；不传时自动选择 |

### trend 专有参数

| 参数 | 类型 | 说明 |
|------|------|------|
| `page_size` | integer | 每页时间段数量，1～100，默认 100 |
| `page_token` | string | 续页游标，首次不传；原样传入上页 `next_page_token` |

## 时间范围与粒度规则

### 时间格式要求

- 必须为带时区的秒级 RFC 3339 字符串，支持 `Z` 或数字偏移。
- **不接受** Unix 时间戳、缺少时区的字符串或小数秒。
- 响应时间统一使用 `+08:00`。

### 自动粒度选择

省略 `granularity` 时按原始区间长度自动决定：

| 原始区间 | 粒度 |
|----------|------|
| ≤ 72 小时 | `hour` |
| > 72 小时且终点不超过起点 + 3 个日历月（UTC+8） | `day` |
| 其他 | `month` |

### 区间对齐

服务按 UTC+8 将起止时间向外扩展到完整时间段边界（左闭右开）：

- `hour`：对齐到整点
- `day`：对齐到每日 00:00
- `month`：对齐到每月 1 日 00:00

例如请求 `10:15:30 ~ 14:00:01`（hour 粒度），实际统计 `10:00:00 ~ 15:00:00`。结束时间已在边界上时不再扩展。

## 用量数据结构

summary 的 `data.usage` 与 trend 的 `data.points[].usage` 结构一致，包含三部分：

### total（汇总指标）

| 指标 | 单位 | 说明 |
|------|------|------|
| `input_tokens` | tokens | 模型输入 Token |
| `output_tokens` | tokens | 模型输出 Token |
| `total_tokens` | tokens | 输入 + 输出之和 |
| `cache_read_tokens` | tokens | 缓存读取的输入 Token |
| `cache_creation_tokens` | tokens | 创建缓存的输入 Token |
| `cache_hit_ratio` | ratio | cache_read / input，保留 8 位小数 |
| `model_call_count` | count | 模型调用次数（含成功和失败） |
| `tool_call_count` | count | 工具调用次数（含未结束的调用） |
| `builtin_tool_call_count` | count | 内置工具调用次数 |
| `mcp_tool_call_count` | count | MCP 工具调用次数 |
| `custom_tool_call_count` | count | 自定义工具调用次数 |
| `turns` | count | 交互轮数（role=user 事件计数） |
| `steps` | count | 执行步骤数 |
| `interrupt_error_count` | count | 非模型/工具类错误事件数 |
| `model_failed_count` | count | 模型调用失败次数 |
| `tool_failed_count` | count | 工具调用失败次数 |
| `runtime_ms` | ms | 已结算运行片段累计时长 |

每个指标为 `{"value": <number|null>, "unit": "<unit>"}` 结构。**`null` 表示未知，不等于零**。

### models（模型明细）

按 `model_name` 分组，每项包含 `input_tokens`、`output_tokens`、`total_tokens`、`cache_read_tokens`、`cache_creation_tokens`、`cache_hit_ratio`、`call_count`、`failed_count`。

### tools（工具明细）

按 `source`（`builtin` / `mcp` / `custom`）和 `tool_name` 分组，每项包含 `call_count`、`failed_count`。工具明细不含 Token 或运行时长指标。

## 使用示例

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

### 分页查询趋势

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

续页时将上页返回的 `next_page_token` 传入 `page_token`，保持其余参数不变。

## 限制与注意事项

### 明细项上限

单次返回的模型与工具明细项合计上限为 **100,000**（`total` 不计入）。超出返回 HTTP 400 / `query_limit_exceeded`，不会截断结果。处理方式：缩小时间范围、查询更具体维度，或减小 `page_size`。

### 分页约束（trend）

- 游标有效期 **15 分钟**，过期返回 HTTP 410 / `page_token_expired`，需从第一页重查。
- 续页必须保持同一主账号、工作空间、维度、Agent、版本、原始起止时间、粒度和 `page_size`。
- 只返回有统计记录的时间段，不自动补零。
- 分页期间数据可能继续更新，游标不锁定快照。

### 数据时效性

- 统计数据持续异步更新，最近发生的调用可能尚未出现。
- `data_updated_at` 表示本次结果中最近的已知来源更新时间，不代表该时刻前数据已全部就绪。
- 连续请求可能短暂命中缓存。

### 计算注意

- `cache_read_tokens` 和 `cache_creation_tokens` 已包含在 `input_tokens` 中，不要重复叠加。
- `total`、`models`、`tools` 是同一范围的不同视图，不应将总量与明细相加。
- 比例指标（如 `cache_hit_ratio`）跨范围合并时需重新计算分子/分母，不能直接平均。

### 错误码速查

| HTTP | code | 处理 |
|------|------|------|
| 400 | `invalid_parameter` | 检查参数格式和维度组合 |
| 400 | `invalid_page_token` | 使用上页返回的游标，保持条件一致 |
| 400 | `query_limit_exceeded` | 缩小范围或减小 page_size |
| 404 | `not_found` | Session 不存在或不属于当前空间 |
| 410 | `page_token_expired` | 去掉 page_token 从首页重查 |
| 429 | `rate_limit` | 两接口共用频率限制，降低并发重试 |
| 503 | `service_unavailable` | 稍后重试 |

完整错误码定义参见 [Usage](../../raw/application-api-reference/managed-agents-api/usage-api.md) 的错误码章节。

## 来源文档

- [查询用量汇总](../../raw/application-api-reference/managed-agents-api/usage-api/usage-summary.md) · [官网](https://help.aliyun.com/zh/model-studio/usage-summary)
- [查询用量趋势](../../raw/application-api-reference/managed-agents-api/usage-api/usage-trend.md) · [官网](https://help.aliyun.com/zh/model-studio/usage-trend)
- [Usage](../../raw/application-api-reference/managed-agents-api/usage-api.md) · [官网](https://help.aliyun.com/zh/model-studio/usage-api)


