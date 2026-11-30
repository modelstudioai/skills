# billing api

Billing API 提供账单数据查询能力，支持按月获取费用总览（`GetBillingOverview`）和按日/月获取费用趋势（`GetBillingTrend`）。所有接口均通过 HTTPS GET 请求调用，需携带有效认证凭证（如 AccessKey），返回结构化 JSON 数据。该 API 适用于开发者集成至内部财务系统、成本分析看板或自动化对账流程。

## 支持的模型/功能

Billing API 当前提供两个核心功能接口：

- `GetBillingOverview`：查询**单个月份**的账单总览，返回按指定维度（如 `MAAS_TYPE`、`BASE_MODEL`）聚合的 TopN 分组金额及占比。适用于月度成本复盘与概览分析。详见 [GetBillingOverview](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingoverview.md)。
- `GetBillingTrend`：查询**连续时间范围**（支持日粒度或月粒度）的账单趋势，返回分周期、分组的费用明细及累计汇总。适用于成本波动监控与归因分析。详见 [GetBillingTrend](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingtrend.md)。

两个接口支持的维度 Code 完全一致，包括 `MAAS_TYPE`、`BASE_MODEL`、`API_KEY_ID`、`WORKSPACE_ID`、`FEE_TYPE`、`CHARGE_TYPE`、`BUSINESS_REGION`、`SERVICE_SITE` 和 `ARTICLE_CODE`，且均要求 `groupBy` 数组长度严格为 1。> **注意**：文档中未提及多维分组（如同时按 `MAAS_TYPE` 和 `BASE_MODEL`），当前不支持；若尝试传入多个 `groupBy` 元素，将返回参数校验错误。

## 关键参数

| 参数名 | 类型 | 必填 | 说明 | 示例 |
|--------|------|------|------|------|
| `billMonth`（仅 `GetBillingOverview`） | string | 是 | 账单月份，格式 `YYYY-MM` | `"2026-08"` |
| `granularity`（仅 `GetBillingTrend`） | string | 是 | 时间粒度，取值 `DAY` 或 `MONTH` | `"DAY"` |
| `timePeriod.start` / `.end`（仅 `GetBillingTrend`） | string | 是 | 查询起止日期，格式 `YYYY-MM-DD`；`end` 可等于 `start`（单日） | `"2026-08-01"`, `"2026-08-31"` |
| `groupBy[].code` | string | 是 | 分组维度 Code，**必须且仅能传一个**；大小写敏感，建议统一用大写 | `"BASE_MODEL"` |
| `filter.dimensions[]` | array | 否 | 维度过滤条件，支持多维组合（如同时过滤 `BASE_MODEL` 和 `REGION_ID`） | `[{"code":"BASE_MODEL","values":["qwen-max"],"selectType":"IN"}]` |
| `topNum` | integer | 否 | 返回分组数量，范围 `1–20`，默认 `20`；超出部分在 `GetBillingTrend` 中合并为“其他” | `10` |
| `zeroFilter` | boolean | 否 | 是否过滤金额为 `0` 的分组，默认 `true` | `false` |
| `locale` | string | 否 | 返回语言，`zh-CN`（中文）或 `en-US`（英文），影响 `name` 字段展示 | `"zh-CN"` |

> **注意**：`filter.dimensions[].values` 支持特殊值 `DIMENSION_FILTER_NULL_VALUE` 表示匹配 NULL 或空字符串，但该值**不可与其他具体值混用在同一 `values` 数组中**；否则行为未定义，建议单独使用。此约束在 [GetBillingTrend](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingtrend.md) 和 [GetBillingOverview](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingoverview.md) 中均适用，但原始文档未明确禁止混用，实践中应避免。

## 使用方式

1. **构造请求 URL**  
   - `GetBillingOverview`: `GET https://<endpoint>/modelstudio/billing/overview?billMonth=2026-08&groupBy[0].code=MAAS_TYPE&locale=zh-CN`  
   - `GetBillingTrend`: `GET https://<endpoint>/modelstudio/billing/trend?granularity=DAY&timePeriod.start=2026-08-01&timePeriod.end=2026-08-07&groupBy[0].code=BASE_MODEL`

2. **设置请求头**  
   - `Authorization: Bearer <access_token>` 或 `x-acs-accesskey-id` / `x-acs-accesskey-secret`（依平台认证机制）
   - `Content-Type: application/json`（虽为 GET，部分 SDK 需显式声明）

3. **解析响应**  
   - 共同字段：`requestId`（用于问题排查）、`success`、`code`（`200` 表示成功）、`data`  
   - `GetBillingOverview` 主要关注 `data.groups`（TopN 分组列表）和 `data.totalAmount`  
   - `GetBillingTrend` 主要关注 `data.resultByTime`（时间序列）、`data.groupByTotal`（分组累计）和 `data.costTotals`（全周期汇总）

## 限制和注意事项

- **时间范围限制**：`GetBillingTrend` 的 `timePeriod` 最大跨度为 **90 天**（`DAY` 粒度）或 **12 个月**（`MONTH` 粒度）；超出将返回 `400 Bad Request`。`GetBillingOverview` 仅支持单月，无跨月能力。
- **分组数量硬限制**：`topNum` 最大为 `20`，不可突破；设置 `topNum=0` 或负数将被拒绝。
- **空值处理一致性**：当 `groupBy[].code` 对应维度值为空时，`GetBillingOverview` 返回 `key` 为 `DIMENSION_FILTER_NULL_VALUE`，而 `GetBillingTrend` 在 `periodDetails.key` 中同样使用该值，**行为一致**，可安全做空值归类。
- **币种与精度**：金额字段（如 `amount`）均为 `string` 类型，保留小数点后两位，币种由 `currency` 字段标识（如 `"USD"`、`"CNY"`）；**不支持跨币种自动换算**，需业务侧自行处理。
- **地域参数作用域**：`regionId` 参数仅影响计费数据归属地域筛选，**不影响 API 接入点（endpoint）选择**；实际调用 endpoint 需根据用户所属 region 配置，而非依赖该参数路由。

## 来源文档

- [GetBillingOverview](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingoverview.md)
- [GetBillingTrend](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingtrend.md)


