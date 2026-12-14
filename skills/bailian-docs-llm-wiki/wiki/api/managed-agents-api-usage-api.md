# managed agents api usage api

Managed Agents 用量 API 提供对 Token 消耗、模型调用、工具调用及运行时长的查询能力，支持按工作空间（Workspace）、Agent 或 Session 维度进行统计。开发者可通过该接口获取指定时间范围内的用量汇总数据，或查看按小时、天、月粒度的用量趋势变化，以便进行成本监控与性能分析。

## 核心功能与接口

用量 API 主要包含两个核心接口，分别用于获取静态汇总数据和动态趋势数据：

| 接口 | 用途 | 适用维度 |
| :--- | :--- | :--- |
| `POST /usage/summary` | 查询用量汇总及模型、工具明细 | Workspace, Agent, Session |
| `POST /usage/trend` | 分页查询用量趋势，每个时间段包含详细指标 | Workspace, Agent |

> **注意**：Session 维度的汇总查询固定返回生命周期累计用量，不支持自定义时间范围和粒度选择；而 Workspace 和 Agent 维度则支持灵活的时间区间配置。详见 [Usage 概览](../../raw/application-api-reference/managed-agents-api/usage-api/usage-api-overview.md)。

## 关键参数说明

### 1. 查询维度 (`dimension`)
-   **取值**：`workspace`、`agent`、`session`（区分大小写）。
-   **约束**：
    -   `workspace`：必传 `time_range`，不传 `agent_id`、`session_id`。
    -   `agent`：必传 `agent_id` 和 `time_range`，可选 `agent_version`。
    -   `session`：仅传 `session_id`，**不接受** `time_range` 或 `granularity`。

### 2. 时间范围与格式 (`time_range`)
-   **格式要求**：必须使用带时区的秒级 RFC 3339 字符串（如 `2026-11-02T10:00:30+08:00`）。
-   **禁止项**：不接受 Unix 时间戳、缺少时区的字符串或包含小数秒的时间格式。
-   **对齐规则**：服务会根据 UTC+8 时区将起止时间自动对齐到完整的时间段（整点、自然日或自然月），实际统计区间以响应中的 `query_range` 为准。

### 3. 粒度选择 (`granularity`)
-   **取值**：`hour`、`day`、`month`。
-   **默认行为**：若省略该参数，系统根据查询区间长度自动选择：
    -   ≤ 72 小时：`hour`
    -   > 72 小时且跨度 ≤ 3 个日历月：`day`
    -   其他情况：`month`

### 4. 分页参数 (仅 Trend 接口)
-   `page_size`：每页返回的时间段数量，范围 1~100，默认 100。
-   `page_token`：续页游标，需原样传入上一页返回的 `next_page_token`。游标有效期为 15 分钟，失效后需重新从第一页查询。

## 使用方式示例

以下示例展示如何查询当前工作空间在指定时间段内的小时级用量趋势：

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

响应结构中包含 `total`（汇总指标）、`models`（按模型分组明细）和 `tools`（按工具来源和名称分组明细）。每个指标对象均包含 `value` 和 `unit` 字段，例如 `{"value": 1000, "unit": "tokens"}`。

## 限制与注意事项

1.  **数据更新延迟**：统计结果随用量处理持续更新，最近发生的调用可能尚未反映在结果中。`data_updated_at` 仅表示已知数据的最新更新时间，不代表数据已完全结算。
2.  **明细项上限**：单次请求返回的模型与工具明细项合计上限为 **100,000**。若超出此限制，接口将返回 HTTP 400 错误码 `query_limit_exceeded`。建议缩小时间范围、切换更细粒度或减小 `page_size` 以避免超限。
3.  **空值处理**：当指标未知时，`value` 返回 `null` 而非 `0`。计算比例指标（如缓存命中率）时，需先合计分子分母再重新计算，不能直接对子项的比例进行平均。
4.  **频率限制**：Summary 和 Trend 接口共用主账号和工作空间维度的频率限制。收到 HTTP 429 错误时，应降低并发请求数并稍后重试。
5.  **身份鉴权**：请求体中的账号或空间字段无法覆盖网关鉴权身份，一次请求仅能查询 Endpoint 对应工作空间的用量。具体认证配置请参考 [Usage 概览](../../raw/application-api-reference/managed-agents-api/usage-api/usage-api-overview.md) 中的前提条件部分。

## 来源文档

- [Usage](../../raw/application-api-reference/managed-agents-api/usage-api.md) · [官网](https://help.aliyun.com/zh/model-studio/usage-api)
- [Usage 概览](../../raw/application-api-reference/managed-agents-api/usage-api/usage-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/usage-api-overview)
- [查询用量趋势](../../raw/application-api-reference/managed-agents-api/usage-api/usage-trend.md) · [官网](https://help.aliyun.com/zh/model-studio/usage-trend)
- [查询用量汇总](../../raw/application-api-reference/managed-agents-api/usage-api/usage-summary.md) · [官网](https://help.aliyun.com/zh/model-studio/usage-summary)


