# managed agents api usage api

Managed Agents 的 Usage API 用于查询 Token 消耗、模型调用、工具调用和运行时长等用量数据，提供 `POST /usage/summary`（汇总）和 `POST /usage/trend`（趋势）两个接口。汇总支持工作空间、Agent、Session 三个维度，趋势支持工作空间与 Agent 维度并按时间段分页返回。指标口径、时间对齐规则与错误码在两个接口间共用，详见 [Usage 概览](../../raw/application-api-reference/managed-agents-api/usage-api/usage-api-overview.md)。

## 功能与接口

| 接口 | 用途 | 支持维度 | 分页 |
| --- | --- | --- | --- |
| `POST /usage/summary` | 查询用量汇总及模型、工具明细 | `workspace`、`agent`、`session` | 无 |
| `POST /usage/trend` | 按时间段查询用量变化，每段含汇总与明细 | `workspace`、`agent` | 有 |

接口清单与导航见 [Usage](../../raw/application-api-reference/managed-agents-api/usage-api.md)。

> **注意**：索引页与概览中"支持工作空间、Agent 与 Session 维度"的表述是对整个 Usage API 的概括。`session` 维度**仅** `usage/summary` 支持，且固定返回 Session 生命周期累计用量，不接受 `time_range` 与 `granularity`；`usage/trend` 传入 `dimension=session` 会返回 HTTP 400 / `invalid_parameter`。

## 前提与认证

- 已完成工作空间与 API Key 配置。
- 基地址按工作空间划分，一次请求只查询 Endpoint 对应工作空间的用量；账号与空间身份由鉴权网关提供，请求体中的账号/空间字段**不能**覆盖网关身份。
- 请求头使用 `Authorization: Bearer $DASHSCOPE_API_KEY`。

```bash
export AGENTSTUDIO_URL="https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio"
```

## 关键参数

### `POST /usage/summary`

| 参数 | 类型 | 必填性 | 说明 |
| --- | --- | --- | --- |
| `dimension` | string | 必填 | `workspace` / `agent` / `session`，区分大小写 |
| `agent_id` | string | `dimension=agent` 必填 | 单个非空 Agent ID，其他维度不传 |
| `agent_version` | string | 可选 | 仅 `agent` 维度可用；不传或 `null` 合并全部版本；不能为空或纯空白，按原始字符串精确匹配，不去首尾空格 |
| `session_id` | string | `dimension=session` 必填 | 创建 Session 时返回的 ID，非空单值 |
| `time_range` | object | `workspace`/`agent` 必填 | `session` 维度不接受，且不接受显式 `null` |
| `time_range.start_time` / `end_time` | string | 使用 `time_range` 时必填 | 带时区的秒级 RFC 3339；`end_time` 必须晚于 `start_time` |
| `granularity` | string | 可选 | `hour` / `day` / `month`；不传时自动选择；`session` 维度不传，不接受显式 `null` |

维度与参数组合：

| dimension | 必传 | 禁止传入 |
| --- | --- | --- |
| `workspace` | `time_range` | `agent_id`、`agent_version`、`session_id` |
| `agent` | `agent_id`、`time_range`（可选 `agent_version`） | `session_id` |
| `session` | `dimension`、`session_id` | Agent 筛选、`time_range`、`granularity` |

违反组合约束返回 HTTP 400 / `invalid_parameter`。完整字段说明见 [查询用量汇总](../../raw/application-api-reference/managed-agents-api/usage-api/usage-summary.md)。

### `POST /usage/trend`

| 参数 | 类型 | 必填性 | 说明 |
| --- | --- | --- | --- |
| `dimension` | string | 必填 | 仅 `workspace` / `agent`（小写） |
| `agent_id` | string | `dimension=agent` 必填 | 非空单值 |
| `agent_version` | string | 可选 | 规则同汇总接口 |
| `time_range.start_time` / `end_time` | string | 必填 | 秒级 RFC 3339，带时区，不接受小数秒 |
| `granularity` | string | 可选 | `hour` / `day` / `month`，不接受显式 `null` |
| `page_size` | integer | 可选 | `1`～`100`，默认 `100`，不接受显式 `null` |
| `page_token` | string | 可选 | 首页不传；续页原样传入上页 `next_page_token`，不接受 `null`、空串、纯空白 |

所有字段直接放在 JSON 根对象中。字段与响应结构见 [查询用量趋势](../../raw/application-api-reference/managed-agents-api/usage-api/usage-trend.md)。

### 时间格式、粒度与区间对齐

- 时间必须是带时区的秒级 RFC 3339，如 `2026-11-02T10:15:30+08:00` 或 `2026-11-02T02:15:30Z`；**不接受** Unix 时间戳、无时区字符串、小数秒。响应时间统一 `+08:00`，运行时长单位为毫秒。
- 省略 `granularity` 时按**原始请求区间**自动选择：

| 原始区间 | 粒度 |
| --- | --- |
| ≤ 72 小时 | `hour` |
| > 72 小时，且终点不晚于起点在 UTC+8 下加 3 个日历月 | `day` |
| 其他 | `month` |

- 服务按 UTC+8 将开始时间向前、结束时间向后对齐到完整时间段（整点 / 每日 00:00 / 每月 1 日 00:00），实际区间由响应 `query_range` 给出；结束时间已在边界上则不扩展。
- 区间为**左闭右开**。例如 `hour` 粒度查询 10:15:30—14:00:01，实际统计 10:00:00—15:00:00。

## 用量数据结构

汇总的 `data.usage` 与趋势的 `data.points[].usage` 结构一致：

- `total`：当前范围汇总指标；
- `models[]`：按 `model_name` 分组，含 `input_tokens`、`output_tokens`、`total_tokens`、`cache_read_tokens`、`cache_creation_tokens`、`cache_hit_ratio`、`call_count`、`failed_count`；
- `tools[]`：按 `source`（`builtin` / `mcp` / `custom`）+ `tool_name` 分组，仅含 `call_count`、`failed_count`，不含 Token 与运行时长。同名不同来源的工具分别返回。

每个指标为 `{"value": ..., "unit": ...}`，`unit` 取值 `tokens` / `count` / `ms` / `ratio`（`ratio` 为小数，如 `0.4` 表示 40%）。

`total` 主要指标：

| 字段 | 单位 | 口径 |
| --- | --- | --- |
| `input_tokens` / `output_tokens` / `total_tokens` | tokens | 输入、输出及其和；任一项未知时 `total_tokens` 为 `null` |
| `cache_read_tokens` / `cache_creation_tokens` | tokens | 缓存读取 / 创建的输入 Token，已包含在输入用量中 |
| `cache_hit_ratio` | ratio | `cache_read_tokens / input_tokens`，保留 8 位小数四舍五入；输入为 0 或任一项未知时为 `null` |
| `model_call_count` | count | 按模型请求结束事件统计，含成功与失败 |
| `tool_call_count` | count | 按调用开始统计，含成功、失败与未结束调用 |
| `builtin_tool_call_count` / `mcp_tool_call_count` / `custom_tool_call_count` | count | 按工具来源分类的调用次数 |
| `turns` | count | `role=user` 事件数 |
| `steps` | count | 每次模型请求结束、每次工具调用开始各计一步 |
| `interrupt_error_count` | count | 非模型、非工具调用类错误事件数 |
| `model_failed_count` / `tool_failed_count` | count | 模型失败次数 / 已确认的工具失败次数 |
| `runtime_ms` | ms | 已结算运行片段累计时长，未结算片段不计入 |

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

响应顶层为 `request_id`、`data`；`data` 含 `query_range`、`data_updated_at`、`usage`。`session` 维度不返回 `query_range`，也不返回 Session 标题、状态等元数据。

### 查询 Session 累计用量

```bash
curl -X POST "$AGENTSTUDIO_URL/usage/summary" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"dimension": "session", "session_id": "sesn_xxx"}'
```

### 查询趋势并分页

```bash
# 首页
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

续页在相同请求体上追加 `"page_token": "<上页 next_page_token>"`。响应中：

- `data.query_range` 是**整次查询**对齐后的区间，各页一致，不是当前页范围；
- `data.granularity` 为实际使用粒度；
- `data.points[]` 按 `start_time` 升序，每段含 `start_time`、`end_time`、`usage`；
- `data.has_more` 与 `data.next_page_token`（末页为 `null`）控制翻页；
- `data.data_updated_at` 为**当前页**记录的最近已知更新时间，不同页可能不同。

分页约束：

- 续页必须保持同一主账号、工作空间、维度、Agent、版本、**原始起止时间**、实际粒度与 `page_size`。起止时间按绝对时刻比较，等价时区写法可互换，但即使 `query_range` 相同也不能改动原始边界。
- 游标有效期 15 分钟，重试不延长有效期；失效返回 HTTP 410 / `page_token_expired`，需去掉 `page_token` 从第一页重查。
- 分页单位是完整时间段，`page_size` 只限制时间段数量，一个时间段内的模型与工具明细整体返回。
- 游标不锁定数据快照；后补到已翻过时间段的数据不会在后续页重复返回，需要刷新时从第一页重查。

## 限制和注意事项

- **明细项上限 100,000**：模型与工具明细项合计上限，汇总按整个查询范围计算，趋势按当前页计算，`total` 不计入。超出返回 HTTP 400 / `query_limit_exceeded`，不返回截断结果；汇总可缩小时间范围或改用更具体维度，趋势可减小 `page_size` 或改用更细粒度。
- **不保证明细顺序**：汇总接口不保证 `models`、`tools` 数组顺序；趋势 `points` 按时间升序。名称或来源未知时保留明细项，相关字段可为 `null`。
- **`null` ≠ 0**：指标未知时保留对象与单位（`{"value":null,"unit":"tokens"}`），已知零用量返回 `0`。
- **不要重复累加**：缓存读取/创建 Token 已属于输入用量，计算总量时不再叠加；`total`、`models`、`tools` 是同一范围的不同视图，不应相加。
- **比例指标需重算**：跨时间段或跨维度合并 `cache_hit_ratio` 时，先合计分子与分母再计算，不能直接相加或求平均。
- **空结果语义**：汇总无匹配记录时保留 `usage.total` 与单位、`value=null`，`models`/`tools` 为 `[]`，`data_updated_at=null`，工作空间/Agent 维度仍返回 `query_range`；趋势返回 `points=[]`、`has_more=false`、`next_page_token=null`，缺失时间段不补零。
- **数据延迟**：统计持续更新且可能短暂命中缓存，最近调用可能尚未体现；`data_updated_at` 只表示已知来源更新时间，不代表该时刻前数据已全部统计完成，也不是请求时间。
- **频率限制**：两个用量接口共用主账号与工作空间维度的限流，收到 HTTP 429 应降低并发并稍后重试。

> **注意**：Session 存在但尚无统计记录时，汇总返回指标 `value=null`、明细为空数组，**不会**返回 404；只有 Session 不存在或不属于当前账号与工作空间时才返回 HTTP 404 / `not_found`。不要用"指标为空"判断 Session 是否存在。

> **注意**：对比汇总与趋势数据时，必须使用相同查询条件并核对 `query_range`；趋势只返回有汇总统计记录的时间段，直接对各页 `total` 求和可能与汇总口径不一致（缺失时间段不补零、分页期间数据仍在更新）。

## 错误码

业务错误结构为 `{"type":"error","error":{"code","message"},"request_id"}`；认证与工作空间路由错误由网关返回顶层 `request_id`、`code`、`message`（如 HTTP 401 / `InvalidApiKey`）。

| HTTP | 错误码 | 处理方式 |
| --- | --- | --- |
| 400 | `invalid_parameter` | 维度、粒度、时间格式、分页大小或请求体不合法，按 `error.message` 修正 |
| 400 | `invalid_page_token` | 游标格式错误或续页身份/查询条件/粒度/`page_size` 与游标不匹配（仅趋势） |
| 400 | `query_limit_exceeded` | 明细项合计超 100,000，缩小范围或减小 `page_size` |
| 404 | `not_found` | Session 不存在或不属于当前账号与工作空间（仅 Session 汇总） |
| 410 | `page_token_expired` | 游标失效，移除 `page_token` 从第一页重查（仅趋势） |
| 429 | `rate_limit` | 降低并发后重试 |
| 503 | `service_unavailable` | 用量查询或分页服务暂不可用，稍后重试 |
| 500 | `internal_error` | 保留 `request_id` 便于排查 |

## 来源文档

- [Usage](../../raw/application-api-reference/managed-agents-api/usage-api.md) · [官网](https://help.aliyun.com/zh/model-studio/usage-api)
- [Usage 概览](../../raw/application-api-reference/managed-agents-api/usage-api/usage-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/usage-api-overview)
- [查询用量汇总](../../raw/application-api-reference/managed-agents-api/usage-api/usage-summary.md) · [官网](https://help.aliyun.com/zh/model-studio/usage-summary)
- [查询用量趋势](../../raw/application-api-reference/managed-agents-api/usage-api/usage-trend.md) · [官网](https://help.aliyun.com/zh/model-studio/usage-trend)


