# managed agents api usage api

Usage API 用于查询 Managed Agents 的 Token 消耗、模型调用、工具调用和运行时长，支持工作空间（workspace）、Agent 与 Session 三种统计维度。接口共两个：`POST /usage/summary` 返回指定范围的用量汇总，`POST /usage/trend` 按小时 / UTC+8 自然日 / 自然月分页返回用量趋势。两者共用同一套用量对象结构与错误码，详见 [Usage 概览](../../raw/application-api-reference/managed-agents-api/usage-api/usage-api-overview.md)。

## 功能与适用范围

| 接口 | 用途 | 支持维度 | 分页 |
| --- | --- | --- | --- |
| `POST /usage/summary` | 查询用量汇总及模型、工具明细 | `workspace`、`agent`、`session` | 无 |
| `POST /usage/trend` | 按时间段查询用量变化，每段含汇总与明细 | `workspace`、`agent` | 有（游标） |

> **注意**：目录页 [Usage](../../raw/application-api-reference/managed-agents-api/usage-api.md) 概述中笼统写为"支持工作空间、Agent 与 Session 维度"，但 Session 维度**仅汇总接口支持**，且固定返回 Session 生命周期累计用量，不接受 `time_range` 与 `granularity`；趋势接口传入 `session` 会返回 400 / `invalid_parameter`。

## 前提与基地址

需先完成工作空间与 API Key 配置。请求基地址按工作空间划分：

```bash
export AGENTSTUDIO_URL="https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio"
export DASHSCOPE_API_KEY="<your-api-key>"
```

一次请求只能查询 Endpoint 对应工作空间的用量；账号与空间身份由鉴权网关提供，请求体中的账号 / 空间字段无法覆盖网关身份。

## 关键参数

### 汇总接口 `POST /usage/summary`

| 参数 | 类型 | 必填性 | 说明 |
| --- | --- | --- | --- |
| `dimension` | string | 必填 | `workspace` / `agent` / `session`，区分大小写 |
| `agent_id` | string | `dimension=agent` 必填 | 非空单值，其他维度不传 |
| `agent_version` | string | 可选 | 仅 `agent` 维度；不传或 `null` 合并全部版本；按原始字符串精确匹配，不去首尾空格，不接受空串 / 纯空白 |
| `session_id` | string | `dimension=session` 必填 | 创建 Session 时返回的 ID |
| `time_range.start_time` / `end_time` | string | `workspace`、`agent` 必填 | 带时区的秒级 RFC 3339；`end_time` 必须晚于 `start_time` |
| `granularity` | string | 可选 | `hour` / `day` / `month`，不传时自动选择；`session` 维度不传 |

维度组合约束：`workspace` 不得传 Agent 筛选；`session` 只传 `dimension` + `session_id`。`time_range`、`granularity` 不接受显式 `null`。完整字段说明见 [查询用量汇总](../../raw/application-api-reference/managed-agents-api/usage-api/usage-summary.md)。

### 趋势接口 `POST /usage/trend`

在汇总参数基础上去掉 `session_id`，增加分页参数：

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `page_size` | integer | 每页时间段数量，`1`～`100`，默认 `100`，不接受 `null` |
| `page_token` | string | 首页不传；续页原样回传上页 `next_page_token`，不解析、不拼接，不接受 `null` / 空串 / 空白 |

所有字段直接放在 JSON 根对象中。

### 时间格式与粒度

- 起止时间为带时区的秒级 RFC 3339，如 `2026-11-02T10:15:30+08:00` 或 `2026-11-02T02:15:30Z`（同一时刻）。**不接受** Unix 时间戳、无时区字符串、小数秒。
- 省略 `granularity` 时按原始区间自动选择：≤72 小时用 `hour`；>72 小时且终点不晚于起点在 UTC+8 下加 3 个日历月用 `day`；其余用 `month`。
- 服务按 UTC+8 将开始时间向前、结束时间向后对齐到完整时间段（整点 / 每日 00:00 / 每月 1 日 00:00），实际区间由响应 `query_range` 给出。区间左闭右开。
- 例：`hour` 粒度查询 10:15:30—14:00:01，实际统计 10:00:00—15:00:00；若结束时间已在边界上则不再扩展。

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

改为 Agent 维度时增加 `"dimension": "agent"`、`"agent_id": "agent_xxx"`，可选 `"agent_version": "1"`；查询 Session 累计用量只需 `{"dimension":"session","session_id":"sesn_xxx"}`。

### 查询趋势并翻页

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

续页时保持同一主账号、工作空间、维度、Agent、版本、**原始起止时间**、实际粒度与 `page_size`，仅追加 `page_token`。等价时区写法可互换（按绝对时刻比较），但即使 `query_range` 相同也不能修改原始时间边界，否则返回 400 / `invalid_page_token`。分页规则详见 [查询用量趋势](../../raw/application-api-reference/managed-agents-api/usage-api/usage-trend.md)。

## 响应结构

汇总响应为 `request_id` + `data`，`data` 含 `query_range`（Session 维度不返回）、`data_updated_at`、`usage`。趋势响应额外含 `granularity`、`points[]`（按 `start_time` 升序）、`has_more`、`next_page_token`；其 `query_range` 是整次查询区间，各页一致，`data_updated_at` 按当前页计算，不同页可能不同。

`usage` 对象在两个接口中结构一致：

| 字段 | 说明 |
| --- | --- |
| `total` | 当前范围的汇总指标 |
| `models[]` | 按 `model_name` 分组，含 `input/output/total_tokens`、缓存 Token、`cache_hit_ratio`、`call_count`、`failed_count` |
| `tools[]` | 按 `source`（`builtin`/`mcp`/`custom`）+ `tool_name` 分组，仅含 `call_count`、`failed_count`，无 Token 与时长 |

每个指标为 `{"value": ..., "unit": ...}`，`unit` 取 `tokens` / `count` / `ms` / `ratio`。

`total` 主要指标：`input_tokens`、`output_tokens`、`total_tokens`、`cache_read_tokens`、`cache_creation_tokens`、`cache_hit_ratio`、`model_call_count`、`tool_call_count`、`builtin_tool_call_count`、`mcp_tool_call_count`、`custom_tool_call_count`、`turns`、`steps`、`interrupt_error_count`、`model_failed_count`、`tool_failed_count`、`runtime_ms`。

统计口径要点：

- `model_call_count` 按已记录的模型请求结束事件统计（含失败）；`tool_call_count` 按调用开始统计（含失败与未结束调用）。
- `turns` 按 `role=user` 事件计数；`steps` = 模型请求结束次数 + 工具调用开始次数。
- `cache_hit_ratio` = `cache_read_tokens / input_tokens`，保留 8 位小数四舍五入；输入为 0 或任一量未知时为 `null`。
- `runtime_ms` 仅累计已结算的运行片段。

## 限制与注意事项

- **明细上限 100,000**：模型与工具明细项合计上限，汇总按整个查询范围计算、趋势按当前页计算，`total` 不计入。超出返回 400 / `query_limit_exceeded`，不返回截断结果，也不做 Top N。汇总可缩小时间范围或换更细维度，趋势可减小 `page_size` 或改用更细粒度。
- **游标有效期 15 分钟**：自生成起计时，重试不延长；失效返回 410 / `page_token_expired`，需去掉 `page_token` 从第一页重查。游标不锁定数据快照，后补到已翻过时间段的数据不会在后续页重复返回。
- **`null` 不等于 0**：指标未知时保留对象与单位（`{"value":null,"unit":"tokens"}`），已知零用量才返回 `0`。`total_tokens` 在输入或输出任一未知时为 `null`。
- **不要重复相加**：缓存读取 / 创建 Token 已包含在输入用量中；`total`、`models`、`tools` 是同一范围的不同视图，不应叠加。
- **比例指标不可直接相加或平均**：跨时间段合并 `cache_hit_ratio` 需先合计分子分母再重算。比较汇总与趋势时使用相同查询条件并核对 `query_range`。
- **数据存在延迟与缓存**：`data_updated_at` 只表示结果中最近的已知来源更新时间，不代表该时刻前数据已全部统计完成，也不是请求时间；连续请求可能短暂命中缓存。
- **空结果行为**：汇总无记录时保留 `total` 结构与单位（`value=null`）、`models`/`tools` 为 `[]`、`data_updated_at=null`，workspace/agent 仍返回 `query_range`；趋势返回 `points=[]`、`has_more=false`、`next_page_token=null`，缺失时间段不补零。Session 存在但无统计记录时返回 `null` 指标，而非 404。
- **顺序**：汇总不保证 `models`/`tools` 数组顺序；趋势 `points` 按时间升序。名称或来源未知时保留明细项，相关字段可为 `null`。
- **频率限制**：两个用量接口共用主账号 + 工作空间维度的限流，收到 429 应降低并发后重试。

### 错误码

| HTTP | code | 处理 |
| --- | --- | --- |
| 400 | `invalid_parameter` | 维度 / 粒度 / 时间格式 / 分页大小 / 请求体不合法，按 `error.message` 修正 |
| 400 | `invalid_page_token` | 游标格式错误或续页身份、查询条件、粒度、`page_size` 不匹配（仅趋势） |
| 400 | `query_limit_exceeded` | 明细项超过 100,000 |
| 404 | `not_found` | Session 不存在或不属于当前账号 / 工作空间（仅 Session 汇总） |
| 410 | `page_token_expired` | 游标失效，从第一页重查（仅趋势） |
| 429 | `rate_limit` | 降低并发后重试 |
| 500 | `internal_error` | 保留 `request_id` 排查 |
| 503 | `service_unavailable` | 稍后重试 |

业务错误结构为 `{"type":"error","error":{"code","message"},"request_id"}`；认证与工作空间路由错误由网关返回顶层 `request_id`、`code`、`message`（如 401 / `InvalidApiKey`）。

> **注意**：`data.query_range` 在趋势接口中是整次查询的对齐区间，而非当前页范围；若按页累加用量，应以 `points[].start_time/end_time` 为准，避免误用 `query_range` 造成重复计算。

## 来源文档

- [Usage](../../raw/application-api-reference/managed-agents-api/usage-api.md) · [官网](https://help.aliyun.com/zh/model-studio/usage-api)
- [Usage 概览](../../raw/application-api-reference/managed-agents-api/usage-api/usage-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/usage-api-overview)
- [查询用量汇总](../../raw/application-api-reference/managed-agents-api/usage-api/usage-summary.md) · [官网](https://help.aliyun.com/zh/model-studio/usage-summary)
- [查询用量趋势](../../raw/application-api-reference/managed-agents-api/usage-api/usage-trend.md) · [官网](https://help.aliyun.com/zh/model-studio/usage-trend)


