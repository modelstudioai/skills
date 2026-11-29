# billing api

billing api 提供账单数据查询能力，支持按时间趋势和月度总览两种视角获取费用明细。开发者可通过分组、过滤、聚合等参数灵活定制查询结果，适用于成本分析、用量监控和财务对账等场景。所有接口均基于 RESTful 设计，返回结构化 JSON 数据。

## 支持的模型/功能

billing api 当前提供两个核心接口：

- `GetBillingTrend`：查询指定时间范围内（支持跨日/跨月）的账单趋势，可按天或按月聚合，并返回各周期内分组维度的费用分布及占比。适用于分析用量变化趋势和周期性波动。详见 [GetBillingTrend](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingtrend.md)。
- `GetBillingOverview`：查询单个月份（格式 `YYYY-MM`）的账单总览，返回该月费用总额、分组明细及各分组金额占比。适用于月度结算核对与资源归属归因。详见 [GetBillingOverview](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingoverview.md)。

两个接口支持的分组与过滤维度完全一致，包括 `MAAS_TYPE`、`BASE_MODEL`、`API_KEY_ID`、`WORKSPACE_ID`、`FEE_TYPE`、`CHARGE_TYPE`、`BUSINESS_REGION`、`SERVICE_SITE` 和 `ARTICLE_CODE` 等 9 类维度，且均支持传入 `DIMENSION_FILTER_NULL_VALUE` 匹配空值。

> **注意**：`GetBillingTrend` 的 `groupBy` 参数明确要求“必须且只能包含一个元素”，而 `GetBillingOverview` 文档中描述为“当前必须且只能传入一个分组维度”——二者语义一致，但后者措辞易被误解为未来可能支持多维分组。实际生产环境暂不支持多维 `groupBy`，请严格按单维使用。该约束已在 [GetBillingTrend](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingtrend.md) 中明确定义。

## 关键参数

| 参数名 | 类型 | 必填 | 说明 | 示例 |
|--------|------|------|------|------|
| `granularity`（仅 `GetBillingTrend`） | string | 是 | 时间粒度：`DAY` 或 `MONTH` | `"DAY"` |
| `timePeriod`（仅 `GetBillingTrend`） | object | 是 | 查询时间范围，含 `start`（`YYYY-MM-DD`）和 `end`（`YYYY-MM-DD`） | `{"start":"2026-08-01","end":"2026-08-31"}` |
| `billMonth`（仅 `GetBillingOverview`） | string | 是 | 账单月份，格式 `YYYY-MM` | `"2026-08"` |
| `groupBy` | array<object> | 是 | 分组维度，固定为单元素数组，`code` 字段取值见维度说明表 | `[{"code":"BASE_MODEL"}]` |
| `filter.dimensions` | array<object> | 否 | 过滤条件列表，每个元素含 `code`、`values`（string[]）、`selectType`（`IN`/`NOT`） | `[{"code":"MAAS_TYPE","values":["inference"],"selectType":"IN"}]` |
| `topNum` | integer | 否 | 返回 TopN 分组数量（1–20），默认 20；超出部分合并为“其他” | `10` |
| `zeroFilter` | boolean | 否 | 是否过滤金额为 0 的分组，默认 `true` | `false` |
| `regionId` | string | 否 | 地域 ID，用于限定账单数据范围 | `"cn-beijing"` |
| `locale` | string | 否 | 返回语言，`zh-CN` 或 `en-US`，影响 `name` 字段展示 | `"zh-CN"` |

## 使用方式

- **HTTP 方法与路径**  
  - `GET /modelstudio/billing/trend` → `GetBillingTrend`  
  - `GET /modelstudio/billing/overview` → `GetBillingOverview`

- **认证**：需在请求 Header 中携带有效的 `Authorization`（如 Bearer Token）及 `x-acs-signature-nonce` 等标准鉴权字段（具体参见平台通用认证文档）。

- **典型调用示例（curl）**：  
  ```bash
  # 查询 2026-08 全月按基础模型分组的账单总览
  curl -X GET "https://dashscope.aliyuncs.com/modelstudio/billing/overview?billMonth=2026-08&groupBy[0].code=BASE_MODEL" \
    -H "Authorization: Bearer <your_token>"
  ```

- **响应解析要点**：  
  - 所有接口均返回统一结构：`success: boolean`、`code: string`、`data: object`；  
  - `GetBillingTrend` 的 `data.resultByTime` 按时间升序排列，每项含 `periodDetails`（分组明细）和 `total`（周期合计）；  
  - `GetBillingOverview` 的 `data.groups` 按金额降序排列，不含时间维度，但包含 `percentage`（占 TopN 总额比）。

## 限制和注意事项

- **时间范围限制**：`GetBillingTrend` 的 `timePeriod.end` 与 `timePeriod.start` 间隔不得超过 92 天（约 3 个月），否则返回 `400` 错误。
- **分组数量限制**：`topNum` 最大为 20，设置过大将被截断；设为 1 时仅返回金额最高的单一分组。
- **空值处理**：`filter.dimensions.values` 中传入 `DIMENSION_FILTER_NULL_VALUE` 可匹配数据库中为 NULL 或空字符串的记录，该行为在两篇原始文档中定义一致。
- **币种差异**：`GetBillingTrend` 响应中 `data.costTotals.currency` 与 `GetBillingOverview` 的 `data.currency` 均为账单实际结算币种（如 `CNY` 或 `USD`），但**不保证同一账户下所有账单币种统一**，需以响应字段为准。
- **地域参数作用域**：`regionId` 仅用于筛选账单数据来源地域，不影响 API 接入点；若未指定，返回全地域聚合结果（非默认某特定 region）。

## 来源文档

- [GetBillingTrend](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingtrend.md)
- [GetBillingOverview](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingoverview.md)


