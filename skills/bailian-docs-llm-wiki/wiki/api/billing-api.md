# billing api

Billing API 提供账单数据查询能力，支持按月获取费用总览（`GetBillingOverview`）和按时间范围获取费用趋势（`GetBillingTrend`）。所有接口均基于 RESTful 设计，需通过 HTTPS 调用，并依赖平台统一鉴权机制。返回数据为 JSON 格式，含金额、税额、分组明细等结构化字段，适用于财务对账、成本分析与用量监控等场景。

## 支持的模型/功能

Billing API 当前提供两个核心功能接口：

- `GetBillingOverview`：查询**单个月份**的账单总览，返回按指定维度聚合的 TopN 分组金额及占比，适用于月度成本概览与归因分析。详见 [GetBillingOverview](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingoverview.md)。
- `GetBillingTrend`：查询**连续时间范围**（支持 DAY 或 MONTH 粒度）的账单趋势，返回分时段费用序列及多维分组详情，适用于用量波动监测与预算跟踪。详见 [GetBillingTrend](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingtrend.md)。

两接口均支持相同维度体系（如 `MAAS_TYPE`、`BASE_MODEL`、`API_KEY_ID` 等），且共享过滤、分组、语言（`locale`）等通用能力。> **注意**：文档 1 和文档 2 中对 `filter.dimensions[].selectType` 的取值说明完全一致（仅支持 `IN`/`NOT`），但文档 1 的示例未体现 `NOT` 用法；实际调用中 `NOT` 已全量生效，建议以 [GetBillingTrend](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingtrend.md) 中的定义为准。

## 关键参数

| 参数名 | 类型 | 必填 | 说明 | 示例 |
|--------|------|------|------|------|
| `groupBy` | `array<object>` | 是 | 分组条件，**必须且仅允许 1 个元素**；`code` 字段指定维度（如 `MAAS_TYPE`） | `[{"code": "BASE_MODEL"}]` |
| `filter.dimensions` | `array<object>` | 否 | 维度过滤列表；每个元素含 `code`、`values`（支持 `DIMENSION_FILTER_NULL_VALUE`）、`selectType` | `[{"code":"BASE_MODEL","values":["qwen-max"],"selectType":"IN"}]` |
| `topNum` | `integer` | 否 | 返回分组数量，范围 1–20，默认 20；超出部分在 `GetBillingTrend` 中合并为“其他” | `10` |
| `zeroFilter` | `boolean` | 否 | 是否过滤金额为 0 的分组，默认 `true` | `false` |
| `locale` | `string` | 否 | 返回语言，`zh-CN`（中文）或 `en-US`（英文），影响 `name` 字段展示 | `zh-CN` |

> **注意**：`billMonth`（`GetBillingOverview`）与 `timePeriod`（`GetBillingTrend`）互斥且均为必填——前者格式为 `YYYY-MM`，后者需同时传 `start` 和 `end`（格式 `YYYY-MM-DD`）。二者不可混用，否则请求将被拒绝。

## 使用方式

### 请求地址与方法
- `GET /modelstudio/billing/overview` —— 对应 [GetBillingOverview](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingoverview.md)
- `GET /modelstudio/billing/trend` —— 对应 [GetBillingTrend](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingtrend.md)

### 公共请求头
- `Authorization`: Bearer `<access_token>`
- `Content-Type`: `application/json`

### 示例（curl）
```bash
# 查询 2026-08 账单中各基础模型的费用分布（中文）
curl -X GET \
  "https://dashscope.aliyuncs.com/modelstudio/billing/overview?billMonth=2026-08&groupBy=%5B%7B%22code%22%3A%22BASE_MODEL%22%7D%5D&locale=zh-CN" \
  -H "Authorization: Bearer your_token"
```

## 限制和注意事项

- **时间范围限制**：`GetBillingTrend` 的 `timePeriod.end` 不得晚于当前日期，且跨度不得超过 90 天（`granularity=DAY`）或 24 个月（`granularity=MONTH`）。
- **分组约束**：`groupBy` 严格限定为单维度，传入多个元素将导致 `400 Bad Request`；维度 `code` 值须大写（如 `MAAS_TYPE`），小写可能被忽略。
- **空值处理**：`filter.dimensions.values` 中传入 `DIMENSION_FILTER_NULL_VALUE` 可匹配数据库中 NULL 或空字符串字段，该行为在两接口中一致。
- **金额精度**：所有金额字段（如 `amount`、`pretaxAmount`）均为字符串类型，保留小数点后两位，**不进行四舍五入截断**，客户端需按字符串解析避免浮点误差。
- **地域与币种**：`regionId` 影响账单数据源地域，但返回币种（`currency`）由账户结算币种决定，不可通过参数强制指定。

## 来源文档

- [GetBillingOverview](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingoverview.md)
- [GetBillingTrend](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingtrend.md)


