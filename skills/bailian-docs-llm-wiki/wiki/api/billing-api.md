# billing api

Billing API 提供账单数据查询能力，支持按月获取费用总览（`GetBillingOverview`）和按时间趋势分析（`GetBillingTrend`），适用于成本监控、分账统计与资源使用审计等场景。所有接口均基于 HTTPS 的 RESTful 设计，需通过阿里云统一认证鉴权。返回数据为 JSON 格式，金额字段均为字符串类型以避免浮点精度问题。

## 支持的模型/功能

Billing API 当前提供两个核心接口：

- `GetBillingOverview`：查询**单个月份**的账单总览，返回按指定维度聚合后的 TopN 分组及金额占比。适用于快速掌握某月费用结构，例如按 `MAAS_TYPE` 查看推理/训练费用分布。详见 [GetBillingOverview](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingoverview.md)。
- `GetBillingTrend`：查询**连续时间段内**（按天或按月粒度）的费用趋势，返回周期性明细（`resultByTime`）与分组汇总（`groupByTotal`）。适用于监控费用波动、识别异常增长。详见 [GetBillingTrend](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingtrend.md)。

两个接口支持的维度 Code 完全一致（如 `MAAS_TYPE`, `BASE_MODEL`, `API_KEY_ID` 等），且均支持 `filter.dimensions[].selectType` 为 `IN` 或 `NOT` 的筛选逻辑。> **注意**：两篇原始文档中关于 `filter.dimensions[].values` 支持 `DIMENSION_FILTER_NULL_VALUE` 的说明完全一致，但实际调用时该值必须严格传入字符串 `"DIMENSION_FILTER_NULL_VALUE"`（含引号），而非空值或 `null` —— 此行为在 [GetBillingTrend](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingtrend.md) 示例中未体现，需以 [GetBillingOverview](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingoverview.md) 的补充说明为准。

## 关键参数

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| `billMonth`（仅 `GetBillingOverview`） | string | 是 | 账单月份，格式 `YYYY-MM`，如 `2026-08` |
| `granularity`（仅 `GetBillingTrend`） | string | 是 | 取值 `DAY` 或 `MONTH` |
| `timePeriod.start` / `.end`（仅 `GetBillingTrend`） | string | 是 | 时间范围，格式 `YYYY-MM-DD`，最大跨度 366 天 |
| `groupBy` | array<object> | 是 | 必须且仅允许 1 个元素；`groupBy[0].code` 从预定义维度中选择（如 `MAAS_TYPE`） |
| `filter.dimensions` | array<object> | 否 | 维度过滤条件，每个元素含 `code`、`values`（string 数组）、`selectType`（`IN`/`NOT`） |
| `topNum` | integer | 否 | 返回分组数量，1–20，默认 20；超出部分在 `GetBillingTrend` 中合并为“其他” |
| `zeroFilter` | boolean | 否 | 是否过滤金额为 0 的分组，默认 `true` |
| `locale` | string | 否 | `zh-CN`（中文）或 `en-US`（英文），影响 `name` 字段返回值 |

## 使用方式

1. **构造请求 URL**：  
   - `GET /modelstudio/billing/overview`（`GetBillingOverview`）  
   - `GET /modelstudio/billing/trend`（`GetBillingTrend`）  

2. **设置 Query 参数**：将上述关键参数作为 URL 查询参数传递（如 `?billMonth=2026-08&groupBy.code=MAAS_TYPE&filter.dimensions[0].code=BASE_MODEL&filter.dimensions[0].values=qwen-plus`）。注意：数组类参数需按标准 URL 编码规则展开（如 `filter.dimensions[0].code`）。

3. **添加认证头**：必须携带阿里云标准 `Authorization` 和 `x-acs-date` 请求头，具体参见平台通用鉴权文档。

4. **解析响应**：检查 `success` 字段为 `true` 且 `code` 为 `200`；金额字段（如 `amount`, `pretaxAmount`）均为字符串，需转换为 decimal 类型计算。

## 限制和注意事项

- **时间范围限制**：`GetBillingTrend` 的 `timePeriod.end` 不能晚于当前日期，且 `start` 与 `end` 间隔不得超过 366 天；`GetBillingOverview` 的 `billMonth` 仅支持过去 12 个月及当月（不支持未来月份）。
- **分组约束**：两个接口均强制要求 `groupBy` 数组长度为 1，不支持多维度嵌套分组。
- **空值处理**：当 `filter.dimensions[].values` 包含 `"DIMENSION_FILTER_NULL_VALUE"` 时，匹配数据库中该字段为 `NULL` 或空字符串的记录；此行为在两篇文档中定义一致，但 [GetBillingTrend](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingtrend.md) 的示例未覆盖该场景，建议优先参考 [GetBillingOverview](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingoverview.md) 的补充说明进行测试。
- **地域与币种**：`regionId` 影响账单数据源地域，但返回的 `currency` 字段由账户默认币种决定，不可通过参数强制指定。

## 来源文档

- [GetBillingOverview](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingoverview.md)
- [GetBillingTrend](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingtrend.md)


