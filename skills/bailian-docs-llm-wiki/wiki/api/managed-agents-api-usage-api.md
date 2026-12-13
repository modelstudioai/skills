# managed agents api usage api

Usage API 用于查询 Managed Agents 的用量数据，包括 Token 消耗、模型调用次数、工具调用次数和运行时长。它提供两个接口：`POST /usage/summary`（汇总）与 `POST /usage/trend`（趋势分页），支持工作空间、Agent、Session 三种查询维度。本文汇总接口能力、参数约束、调用方式与常见坑点，详细定义见 [Usage](../../raw/application-api-reference/managed-agents-api/usage-api.md) 及其子文档。

## 功能与接口

| 接口 | 用途 | 支持维度 | 分页 |
| --- | --- | --- | --- |
| `POST /usage/summary` | 查询用量汇总及模型、工具明细 | `workspace`、`agent`、`session` | 无 |
| `POST /usage/trend` | 按时间段查询用量变化，每段含汇总与明细 | `workspace`、`agent` | 有（游标） |

两个接口的用量对象结构一致：`total`（汇总指标）、`models`（按 `model_name` 分组）、`tools`（按 `source` + `tool_name` 分组，同名不同来源分别返回）。工具明细只有 `call_count`、`failed_count`，不含 Token 与运行时长。

> **注意**：`session` 维度仅汇总接口支持，且固定返回 Session 生命周期累计用量，不接受 `time_range` 与 `granularity`；趋势接口传 `session` 会返回 400 / `invalid_parameter`。参见 [查询用量汇总](../../raw/application-api-reference/managed-agents-api/usage-api/usage-summary.md)。

## 前提与鉴权

需先完成工作空间与 API Key 配置。基地址按工作空间划分：

```bash
export AGENTSTUDIO_URL="https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio"
export DASHSCOPE_API_KEY="<your-api-key>"
```

一次请求只能查询 Endpoint 对应工作空间的用量，账号与空间身份由鉴权网关提供，请求体中的账号/空间字段无法覆盖网关身份。

## 关键参数

### 汇总接口（/usage/summary）

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `dimension` | string，必填 | `workspace` / `agent` / `session`，区分大小写 |
| `agent_id` | string，条件必填 | `dimension=agent` 时必填，非空单值 |
| `agent_version` | string，可选 | 仅 agent 维度；不传或 `null` 合并全部版本；不可为空串或纯空白，精确匹配不去空格 |
| `session_id` | string，条件必填 | `dimension=session` 时必填，使用创建 Session 返回的 ID |
| `time_range.start_time` / `end_time` | string，条件必填 | workspace/agent 必填；session 不接受 |
| `granularity` | string，可选 | `hour` / `day` / `month`，不传自动选择；不接受显式 `null` |

维度与参数组合：workspace 只传 `time_range`（+可选 `granularity`）；agent 追加 `agent_id`（+可选 `agent_version`）；session 只传 `dimension` + `session_id`。多传不适用的参数一律 400 / `invalid_parameter`。

### 趋势接口（/usage/trend）

在汇总参数基础上（去掉 session 相关）增加：

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `page_size` | integer，可选 | 每页时间段数量，`1`～`100`，默认 `100` |
| `page_token` | string，可选 | 首页不传；续页原样回传上页 `next_page_token`，不接受 `null`、空串、纯空白 |

### 时间格式与粒度

- 起止时间为**带时区的秒级 RFC 3339**，如 `2026-11-02T10:00:30+08:00` 或 `2026-11-02T02:00:30Z`；秒可非零。不接受 Unix 时间戳、无时区字符串、小数秒。
- 省略 `granularity` 时自动选择：区间 ≤ 72 小时用 `hour`；> 72 小时且终点不晚于起点在 UTC+8 下加 3 个日历月用 `day`；否则 `month`。
- 服务按 UTC+8 将开始时间向前、结束时间向后对齐到完整时间段（整点 / 每日 00:00 / 每月 1 日 00:00），实际区间由响应 `query_range` 给出。区间左闭右开。
- 响应时间统一 `+08:00`，运行时长单位为毫秒。

完整规则见 [Usage 概览](../../raw/application-api-reference/managed-agents-api/usage-api/usage-api-overview.md)。

## 指标说明

每个指标为 `{"value": ..., "unit": ...}` 结构，`unit` 取 `tokens` / `count` / `ms` / `ratio`。

`total` 主要指标：

| 字段 | 单位 | 含义 |
| --- | --- | --- |
| `input_tokens` / `output_tokens` / `total_tokens` | tokens | 输入、输出及两者之和；任一未知则 `total_tokens` 为 `null` |
| `cache_read_tokens` / `cache_creation_tokens` | tokens | 缓存读取 / 创建的输入 Token |
| `cache_hit_ratio` | ratio | `cache_read_tokens / input_tokens`，保留 8 位小数；分母为 0 或未知时为 `null` |
| `model_call_count` | count | 按模型请求结束事件统计，含成功与失败 |
| `tool_call_count` | count | 按调用开始统计，含成功、失败与未结束调用 |
| `builtin_tool_call_count` / `mcp_tool_call_count` / `custom_tool_call_count` | count | 按工具来源分类的调用次数 |
| `turns` | count | `role=user` 事件数 |
| `steps` | count | 每次模型请求结束、每次工具调用开始各计一步 |
| `interrupt_error_count` | count | 非模型/工具类错误事件数 |
| `model_failed_count` / `tool_failed_count` | count | 模型失败次数 / 已确认的工具失败次数 |
| `runtime_ms` | ms | 已结算运行片段累计时长，未结算片段不计入 |

`models[].usage` 含 Token、缓存、`cache_hit_ratio`、`call_count`、`failed_count`；`tools[].usage` 仅 `call_count`、`failed_count`。

> **注意**：`null` 表示"未知"，不等于 0；已知零用量才返回 `0`。缓存读取/创建 Token 已包含在输入用量中，计算 `total_tokens` 时不要重复叠加；`total` 与 `models`/`tools` 是同一范围的不同视图，不可相加。比例指标必须先合计分子分母再重算，不能直接相加或求平均。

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

响应顶层为 `request_id`、`data`；`data` 含 `query_range`（session 维度不返回）、`data_updated_at`、`usage`。上例实际统计区间对齐为 UTC+8 10:00—15:00。

### 查询 Session 累计用量

```bash
curl -X POST "$AGENTSTUDIO_URL/usage/summary" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"dimension": "session", "session_id": "sesn_xxx"}'
```

服务先校验 Session 归属再统计。Session 存在但无记录时指标 `value` 为 `null`、明细为 `[]`，不会误报 `not_found`。

### 查询趋势并分页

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

响应含 `data.granularity`（实际粒度）、`data.points[]`（按 `start_time` 升序，每项含 `start_time`、`end_time`、`usage`）、`data.has_more`、`data.next_page_token`。续页把 `next_page_token` 原样填入 `page_token`，其余条件保持不变。分页细节见 [查询用量趋势](../../raw/application-api-reference/managed-agents-api/usage-api/usage-trend.md)。

分页要点：

- 续页必须保持同一主账号、工作空间、维度、Agent、版本、**原始起止时间**、实际粒度与 `page_size`。等价时区写法可互换，但不能改成对齐后的 `query_range` 边界。
- 游标有效期 15 分钟，重试不延长；失效返回 410 / `page_token_expired`，需去掉 `page_token` 从首页重查。
- `page_size` 只限制时间段数量，一个时间段内的模型/工具明细整体返回。
- 只返回有汇总记录的时间段，缺失段不补零；游标不锁定数据快照，后补到已翻过时间段的数据不会在后续页重复出现。
- `data.query_range` 是整次查询区间（各页一致），`data.data_updated_at` 是当前页的更新时间，各页可能不同。

## 限制与注意事项

- **明细上限**：模型与工具明细项合计上限 100,000（`total` 不计入）。汇总按整个查询范围计算，趋势按当前页计算；超出返回 400 / `query_limit_exceeded`，不返回截断结果。汇总可缩小时间范围或换更细维度，趋势可减小 `page_size` 或改用更细粒度。
- **数据延迟**：统计持续更新，最近的调用可能尚未入统；结果可能短暂命中缓存。`data_updated_at` 只表示已知来源的最新更新时间，**不代表该时刻之前的数据已全部统计完成**，也不是请求时间。
- **空结果**：汇总无记录时保留 `usage.total` 结构与单位、`value` 为 `null`、明细为 `[]`、`data_updated_at` 为 `null`；趋势无记录时 `points=[]`、`has_more=false`、`next_page_token=null`，仍返回 `query_range` 与 `granularity`。
- **顺序**：汇总不保证 `models`/`tools` 数组顺序；趋势 `points` 按时间升序。名称或来源未知时保留明细项，字段可为 `null`。
- **限流**：两个用量接口共用主账号 + 工作空间维度的频率限制，429 时降低并发后重试。
- **对比口径**：比较汇总与趋势时使用相同查询条件，并核对 `query_range` 是否一致。

### 错误码

| HTTP | code | 处理 |
| --- | --- | --- |
| 400 | `invalid_parameter` | 维度/粒度/时间格式/分页大小或参数组合非法，按 `error.message` 修正 |
| 400 | `invalid_page_token` | 游标格式错误或续页条件不匹配（仅趋势） |
| 400 | `query_limit_exceeded` | 明细项超过 100,000 |
| 404 | `not_found` | Session 不存在或不属于当前账号/空间（仅 Session 汇总） |
| 410 | `page_token_expired` | 游标失效，从首页重查（仅趋势） |
| 429 | `rate_limit` | 降低并发后重试 |
| 503 | `service_unavailable` | 稍后重试 |
| 500 | `internal_error` | 保留 `request_id` 排查 |

> **注意**：业务错误与网关错误结构不同。业务错误为 `{"type":"error","error":{"code","message"},"request_id"}`；认证或工作空间路由错误由网关返回顶层 `{"request_id","code","message"}`（如 401 / `InvalidApiKey`）。客户端解析错误时需兼容两种结构。

## 来源文档

- [Usage](../../raw/application-api-reference/managed-agents-api/usage-api.md) · [官网](https://help.aliyun.com/zh/model-studio/usage-api)
- [Usage 概览](../../raw/application-api-reference/managed-agents-api/usage-api/usage-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/usage-api-overview)
- [查询用量汇总](../../raw/application-api-reference/managed-agents-api/usage-api/usage-summary.md) · [官网](https://help.aliyun.com/zh/model-studio/usage-summary)
- [查询用量趋势](../../raw/application-api-reference/managed-agents-api/usage-api/usage-trend.md) · [官网](https://help.aliyun.com/zh/model-studio/usage-trend)


