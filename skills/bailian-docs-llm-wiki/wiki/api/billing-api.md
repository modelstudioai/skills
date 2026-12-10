# billing api

账单 API 用于查询百炼（Model Studio）的费用数据，包含账单概览与账单趋势两个接口，均属于 `modelstudio 2026-02-10` 版本。两者都支持按维度分组聚合（如业务类型、基础模型、API Key、业务空间等）以及维度筛选，适用于成本看板、用量分摊和多维费用分析场景。接口入口见 [账单](../../raw/model-api-reference/billing-api.md)。

## 接口一览

| 接口 | 请求语法 | 用途 |
| --- | --- | --- |
| GetBillingOverview | `GET /modelstudio/billing/overview` | 查询**单个月份**的费用总览与 TopN 分组占比 |
| GetBillingTrend | `GET /modelstudio/billing/trend` | 查询**时间范围**内的费用趋势，按天/按月聚合并分组 |

详细参数与返回结构分别见 [GetBillingOverview](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingoverview.md) 与 [GetBillingTrend](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingtrend.md)。

## 支持的分组与筛选维度

两个接口共用同一套维度 Code（`groupBy[].code` 与 `filter.dimensions[].code`），建议统一使用大写：

| 维度 Code | 含义 | 可传的筛选值 |
| --- | --- | --- |
| `MAAS_TYPE` | MaaS 业务类型 | `inference`（模型调用）、`training`（模型训练）、`model_units`（模型单元）、`capacity_reserved`（容量预留） |
| `BASE_MODEL` | 基础模型 | 账单中的原始值，如 `qwen-plus`、`qwen-max` |
| `API_KEY_ID` | API Key ID | 账单中的原始值 |
| `WORKSPACE_ID` | 业务空间 ID | 账单中的原始值 |
| `FEE_TYPE` | 费用类型 | `billing`（账单费用）、`subscription`（订阅购买费用） |
| `CHARGE_TYPE` | 付费类型 | `postpaid`（后付费）、`prepaid`（预付费） |
| `BUSINESS_REGION` | 业务地域 | `cn-beijing`、`ap-southeast-1`、`cn-hongkong` 等 |
| `SERVICE_SITE` | 服务站点 | `asia-pacific-china`、`global`、`international` 等 |
| `ARTICLE_CODE` | 商品 Code | `sfm_inferenceglobal_public_intl` 等 |

除 `MAAS_TYPE`、`FEE_TYPE`、`CHARGE_TYPE` 为枚举外，其余维度取值以实际账单数据为准。所有维度均可传特殊值 `DIMENSION_FILTER_NULL_VALUE`，用于匹配字段为 NULL 或空字符串的数据。

## 关键参数

### 公共参数

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `groupBy` | array\<object\> | 是 | 分组条件，**必须且只能包含一个元素**，元素含 `code` |
| `filter.dimensions[].code` | string | 否 | 筛选维度 Code |
| `filter.dimensions[].values` | array\<string\> | 否 | 筛选值列表 |
| `filter.dimensions[].selectType` | string | 否 | `IN`（包含）/ `NOT`（排除） |
| `topNum` | integer | 否 | 返回分组数量，1～20，默认 20 |
| `zeroFilter` | boolean | 否 | 是否过滤金额为 0 的分组，默认 `true` |
| `regionId` | string | 否 | 地域 ID，如 `cn-beijing` |
| `locale` | string | 否 | 展示名语言，`en-US`（默认）/ `zh-CN` |

### GetBillingOverview 专有

- `billMonth`（string，必填）：账单月份，格式 `YYYY-MM`，如 `2026-08`。

### GetBillingTrend 专有

- `granularity`（string，必填）：`DAY` 或 `MONTH`。
- `timePeriod.start` / `timePeriod.end`（string，必填）：格式 `YYYY-MM-DD`，如 `2026-08-01` / `2026-08-31`。

## 使用方式

### 查询月度概览

按业务类型统计 2026-08 的费用分布：

```text
GET /modelstudio/billing/overview
  ?billMonth=2026-08
  &groupBy=[{"code":"MAAS_TYPE"}]
  &topNum=20
  &locale=zh-CN
```

返回 `data.totalAmount` / `pretaxAmount` / `taxAmount` / `currency` 为整月合计，`data.groups` 为按金额降序的 TopN 分组，每项含 `key`、`name`、`articleCodes`、`amount`、`percentage`：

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

### 查询费用趋势

按天统计某月内各基础模型的费用，并排除某个模型：

```text
GET /modelstudio/billing/trend
  ?granularity=DAY
  &timePeriod={"start":"2026-08-01","end":"2026-08-31"}
  &groupBy=[{"code":"BASE_MODEL"}]
  &filter={"dimensions":[{"code":"BASE_MODEL","values":["qwen-max"],"selectType":"NOT"}]}
  &topNum=10
```

返回结构分三层：

- `data.costTotals`：整个时间范围的费用合计（含 TopN 与"其他"）。
- `data.groupByTotal`：周期内各 TopN 分组（及可选"其他"分组）的费用合计。
- `data.resultByTime`：按时间升序的趋势列表，`period` 在 `DAY` 下为 `yyyyMMdd`、`MONTH` 下为 `yyyyMM`；每个周期含 `total` 与 `periodDetails`（该周期实际存在的分组明细及 `percentage`）。

完整返回示例见 [GetBillingTrend](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingtrend.md)。

## 限制和注意事项

- **单维度分组**：`groupBy` 虽为数组类型，但当前必须且只能传入一个维度，不支持多维交叉分组。需要交叉分析时，用 `filter` 固定一个维度、`groupBy` 指定另一个维度。
- **TopN 上限 20**：`topNum` 取值 1～20。趋势接口会将 TopN 之外的分组合并为"其他"，其 `key` 为 `DIMENSION_GROUP_OTHERS_VALUE`；解析时需对该特殊 key 做兼容。
- **零金额过滤默认开启**：`zeroFilter` 默认 `true`，若需要展示零费用分组（例如校验某模型是否产生调用），须显式传 `false`。
- **空值语义**：筛选侧用 `DIMENSION_FILTER_NULL_VALUE` 匹配空值；概览接口返回的 `groups.key` 空值同样返回该常量，`name` 展示为 `-`。
- **金额为字符串**：所有 `amount` / `pretaxAmount` / `taxAmount` / `percentage` 均为 string，计算前需转为高精度数值类型，避免浮点误差。
- **展示名依赖 locale**：`name` 字段受 `locale` 影响，默认 `en-US`；做程序化聚合请以 `key` 为准，不要用 `name` 做匹配。

> **注意**：`percentage` 的分母在两个接口中不一致。[GetBillingOverview](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingoverview.md) 中为"分组金额占 **TopN 金额合计**的比例"，而 GetBillingTrend 中为"分组金额占**当前周期总金额**的比例"。跨接口对比占比时不要直接混用。

> **注意**：概览接口文档未说明 TopN 之外的分组是否合并为"其他"，仅趋势接口明确了该行为；同时概览返回的 `groups` 不含 `pretaxAmount` / `taxAmount` 明细，只有分组 `amount`。若需要不含税/税费的分组拆分，请使用趋势接口。

> **注意**：两篇文档的返回示例币种不同（概览为 `USD`，趋势为 `CNY`），币种由账号实际结算币种决定，请以返回的 `currency` 字段为准，不要硬编码。

> **注意**：`regionId`、`BUSINESS_REGION`、`SERVICE_SITE`、`ARTICLE_CODE` 的可选值在原文中均标注"以实际值为准"，属于非穷举列表，接入时应做未知值容错。

## 来源文档

- [账单](../../raw/model-api-reference/billing-api.md) · [官网](https://help.aliyun.com/zh/model-studio/billing-api)
- [GetBillingOverview](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingoverview.md) · [官网](https://help.aliyun.com/zh/model-studio/api-modelstudio-2026-02-10-getbillingoverview)
- [GetBillingTrend](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingtrend.md) · [官网](https://help.aliyun.com/zh/model-studio/api-modelstudio-2026-02-10-getbillingtrend)


