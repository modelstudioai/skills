# billing api

账单 API（Billing API）用于以编程方式查询百炼（Model Studio）的费用数据，包含账单概览与账单趋势两个接口。两者均支持按业务类型、基础模型、API Key、业务空间等维度进行分组聚合与筛选，适用于成本看板、用量对账和自动化费用分析场景。接口目录见 [账单](../../raw/model-api-reference/billing-api.md)。

## 接口一览

| 接口 | 方法与路径 | 用途 |
| --- | --- | --- |
| GetBillingOverview | `GET /modelstudio/billing/overview` | 查询**指定月份**的账单总览，按维度聚合 TopN 分组 |
| GetBillingTrend | `GET /modelstudio/billing/trend` | 查询**指定时间范围**的费用趋势，按天/按月聚合并分组 |

API 版本标识为 `modelstudio-2026-02-10`。

## 通用分组与筛选维度

两个接口共用同一套维度 Code（`groupBy[].code` 与 `filter.dimensions[].code`），建议统一使用大写：

| 维度 Code | 含义 | 可传值示例 |
| --- | --- | --- |
| `MAAS_TYPE` | MaaS 业务类型 | `inference`（模型调用）、`training`（模型训练）、`model_units`（模型单元）、`capacity_reserved`（容量预留） |
| `BASE_MODEL` | 基础模型 | 账单中的原始模型名，如 `qwen-plus`、`qwen-max` |
| `API_KEY_ID` | API Key ID | 账单数据中的原始值 |
| `WORKSPACE_ID` | 业务空间 ID | 账单数据中的原始值 |
| `FEE_TYPE` | 费用类型 | `billing`（账单费用）、`subscription`（订阅购买费用） |
| `CHARGE_TYPE` | 付费类型 | `postpaid`（后付费）、`prepaid`（预付费） |
| `BUSINESS_REGION` | 业务地域 | `cn-beijing`、`ap-southeast-1`、`cn-hongkong` 等 |
| `SERVICE_SITE` | 服务站点 | `asia-pacific-china`、`global`、`international` 等 |
| `ARTICLE_CODE` | 商品 Code | `sfm_inferenceglobal_public_intl` 等 |

约定：

- `groupBy` 为数组，但**当前必须且只能包含一个元素**（单维度分组）。
- `filter.dimensions[].selectType` 取 `IN`（包含）或 `NOT`（排除）。
- 任意维度的 `values` 均可传 `DIMENSION_FILTER_NULL_VALUE`，用于匹配该字段为 NULL 或空字符串的数据。
- `BUSINESS_REGION`、`SERVICE_SITE`、`ARTICLE_CODE` 的取值以实际账单数据为准，不要硬编码枚举。

## GetBillingOverview

查询指定月份的账单总览，详见 [GetBillingOverview](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingoverview.md)。

### 请求参数

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `billMonth` | string | 是 | 账单月份，格式 `YYYY-MM`，如 `2026-08` |
| `groupBy` | array\<object\> | 是 | 分组条件，仅一个元素；`groupBy[].code` 为维度 Code |
| `filter.dimensions` | array\<object\> | 否 | 筛选维度列表，含 `code` / `values` / `selectType` |
| `topNum` | integer | 否 | 返回分组数量，1～20，默认 20 |
| `zeroFilter` | boolean | 否 | 是否过滤金额为 0 的分组，默认 `true` |
| `regionId` | string | 否 | 地域 ID，如 `cn-beijing` |
| `locale` | string | 否 | 返回语言，`en-US`（默认）/ `zh-CN` |

### 返回结构

- `data.currency` / `totalAmount` / `pretaxAmount` / `taxAmount`：当月币种与金额合计（含税、不含税、税费）。
- `data.groups[]`：按金额**降序**排列的 TopN 分组，字段包括 `key`（维度值，空值返回 `DIMENSION_FILTER_NULL_VALUE`）、`name`（展示名，受 `locale` 影响，空值展示为 `-`）、`articleCodes`（涉及的商品 Code 列表）、`amount`、`percentage`。

```json
{
  "requestId": "BB521414-5D38-5E66-AA66-963B2B4200E2",
  "code": "200",
  "success": true,
  "data": {
    "currency": "USD",
    "totalAmount": "31228.60",
    "pretaxAmount": "28729.32",
    "taxAmount": "2499.28",
    "groups": [
      {
        "key": "inference",
        "name": "模型调用",
        "articleCodes": ["sfm_inferenceglobal_public_intl"],
        "amount": "3000",
        "percentage": "0.10"
      }
    ]
  }
}
```

## GetBillingTrend

查询时间范围内的费用趋势，详见 [GetBillingTrend](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingtrend.md)。

### 请求参数

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `granularity` | string | 是 | 聚合粒度：`DAY` / `MONTH` |
| `timePeriod.start` | string | 是 | 开始日期，格式 `YYYY-MM-DD` |
| `timePeriod.end` | string | 是 | 结束日期，格式 `YYYY-MM-DD` |
| `groupBy` | array\<object\> | 是 | 分组条件，仅一个元素 |
| `filter.dimensions` | array\<object\> | 否 | 筛选维度列表 |
| `topNum` | integer | 否 | 返回分组数量，1～20，默认 20；其余分组合并为“其他” |
| `zeroFilter` | boolean | 否 | 是否过滤金额为 0 的分组，默认 `true` |
| `regionId` | string | 否 | 地域 ID |
| `locale` | string | 否 | `en-US`（默认）/ `zh-CN` |

### 返回结构

- `data.costTotals`：整个查询区间的费用合计（含 TopN 与“其他”），字段 `amount` / `pretaxAmount` / `taxAmount` / `currency`。
- `data.groupByTotal[]`：区间内各 TopN 分组（及可选“其他”）的合计，字段 `key` / `name` / `amount` / `pretaxAmount` / `taxAmount`。
- `data.resultByTime[]`：按时间**升序**的趋势列表。
  - `period`：`DAY` 返回 `yyyyMMdd`，`MONTH` 返回 `yyyyMM`。
  - `total`：该周期费用合计。
  - `periodDetails[]`：该周期实际存在的分组，含 `key`、`name`、`amount`、`pretaxAmount`、`taxAmount`、`percentage`；TopN 以外的数据统一使用 `DIMENSION_GROUP_OTHERS_VALUE`。

```json
{
  "requestId": "099A671E-FA21-5A36-8A73-918572DDEF53",
  "code": "200",
  "success": true,
  "data": {
    "costTotals": { "amount": "100", "pretaxAmount": "94.34", "taxAmount": "5.66", "currency": "CNY" },
    "groupByTotal": [
      { "key": "qwen-plus", "name": "qwen-plus", "amount": "60", "pretaxAmount": "56.60", "taxAmount": "3.40" }
    ],
    "resultByTime": [
      {
        "period": "20260801",
        "total": { "amount": "30", "pretaxAmount": "28.30", "taxAmount": "1.70", "currency": "CNY" },
        "periodDetails": [
          { "key": "qwen-plus", "name": "qwen-plus", "amount": "20", "pretaxAmount": "18.87", "taxAmount": "1.13", "percentage": "0.6667" }
        ]
      }
    ]
  }
}
```

## 使用方式

两个接口均为 HTTP GET，参数以查询参数形式传递（对象/数组类型需按平台约定序列化）。典型调用流程：

1. **月度成本分摊**：调用 Overview，`billMonth=2026-08`、`groupBy=[{"code":"WORKSPACE_ID"}]`，得到各业务空间的当月费用与占比。
2. **单模型日趋势**：调用 Trend，`granularity=DAY`、`timePeriod={start:"2026-08-01", end:"2026-08-31"}`、`groupBy=[{"code":"BASE_MODEL"}]`、`filter.dimensions=[{"code":"BASE_MODEL","values":["qwen-max"],"selectType":"IN"}]`。
3. **排除订阅费用只看调用消耗**：追加 `filter.dimensions=[{"code":"FEE_TYPE","values":["billing"],"selectType":"IN"}]`。
4. 需要中文展示名时传 `locale=zh-CN`；需要保留零金额分组时显式传 `zeroFilter=false`。

请求示例（示意）：

```text
GET /modelstudio/billing/trend?granularity=DAY
  &timePeriod.start=2026-08-01&timePeriod.end=2026-08-31
  &groupBy[0].code=MAAS_TYPE&topNum=10&locale=zh-CN
```

## 限制与注意事项

- `groupBy` 只支持单维度，多维度交叉分析需自行多次调用后在客户端合并。
- `topNum` 上限 20，超出部分在 Trend 中归入 `DIMENSION_GROUP_OTHERS_VALUE`；如需完整明细，请用 `filter` 缩小范围后分批查询。
- 所有金额字段均为 **string** 类型，计算前需转为高精度数值（如 decimal），避免浮点误差。
- `zeroFilter` 默认 `true`，会隐藏金额为 0 的分组；做“分组是否出现过”的判断时需显式关闭。
- `percentage` 为字符串小数（如 `0.6667` 表示 66.67%），不是百分数。
- `locale` 默认 `en-US`，只影响 `name` 展示，不影响 `key`；程序侧请以 `key` 作为匹配依据。
- 币种由返回的 `currency` 决定（示例中 Overview 为 `USD`、Trend 为 `CNY`），跨接口汇总前必须先统一币种。

> **注意**：`percentage` 的口径在两个接口中不同。[GetBillingOverview](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingoverview.md) 中为“分组金额占 **TopN 金额合计**的比例”，而 [GetBillingTrend](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingtrend.md) 中为“分组金额占 **当前周期总金额**的比例”。直接对比两处的占比会得到不一致结论，建议统一用 `amount` 自行计算占比。

> **注意**：`topNum` 的溢出处理描述不一致：Trend 明确说明“其余分组合并为其他”，Overview 未提及“其他”分组，且其 `percentage` 以 TopN 合计为分母。因此 Overview 的 `groups` 金额之和可能小于 `totalAmount`，不要假设两者相等。

> **注意**：空值/兜底值的哨兵常量不同——Overview 的 `groups.key` 空值返回 `DIMENSION_FILTER_NULL_VALUE`，Trend 的非 TopN 分组返回 `DIMENSION_GROUP_OTHERS_VALUE`，解析时需分别处理。

## 来源文档

- [账单](../../raw/model-api-reference/billing-api.md) · [官网](https://help.aliyun.com/zh/model-studio/billing-api)
- [GetBillingTrend](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingtrend.md) · [官网](https://help.aliyun.com/zh/model-studio/api-modelstudio-2026-02-10-getbillingtrend)
- [GetBillingOverview](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingoverview.md) · [官网](https://help.aliyun.com/zh/model-studio/api-modelstudio-2026-02-10-getbillingoverview)


