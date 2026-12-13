# billing api

账单 API（ModelStudio 2026-02-10 版本）用于以编程方式查询百炼平台的费用数据，包含账单总览与账单趋势两个只读接口。两者共享同一套分组/筛选维度体系（业务类型、基础模型、API Key、业务空间等），可用于自建成本看板、按模型或业务空间分摊费用、周期性对账等场景。接口目录见 [账单](../../raw/model-api-reference/billing-api.md)。

## 接口一览

| 接口 | 请求语法 | 用途 |
| --- | --- | --- |
| GetBillingOverview | `GET /modelstudio/billing/overview` | 查询**单个月份**的账单总览，按维度聚合出 TopN 分组及金额占比 |
| GetBillingTrend | `GET /modelstudio/billing/trend` | 查询**时间范围**内的费用趋势，按天/按月聚合并分组 |

两个接口均为 GET、只读，不产生费用变更。详细字段定义分别见 [GetBillingOverview](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingoverview.md) 与 [GetBillingTrend](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingtrend.md)。

## 支持的分组与筛选维度

`groupBy[].code` 与 `filter.dimensions[].code` 使用同一套维度 Code（建议统一大写）：

| 维度 Code | 含义 | 可传值示例 |
| --- | --- | --- |
| `MAAS_TYPE` | MaaS 业务类型 | `inference`（模型调用）、`training`（模型训练）、`model_units`（模型单元）、`capacity_reserved`（容量预留） |
| `BASE_MODEL` | 基础模型 | 账单中的原始模型名，如 `qwen-plus`、`qwen-max` |
| `API_KEY_ID` | API Key ID | 账单中的原始值 |
| `WORKSPACE_ID` | 业务空间 ID | 账单中的原始值 |
| `FEE_TYPE` | 费用类型 | `billing`（账单费用）、`subscription`（订阅购买费用） |
| `CHARGE_TYPE` | 付费类型 | `postpaid`（后付费）、`prepaid`（预付费） |
| `BUSINESS_REGION` | 业务地域 | `cn-beijing`、`ap-southeast-1`、`cn-hangzhou` 等，以实际值为准 |
| `SERVICE_SITE` | 服务站点 | `asia-pacific-china`、`global`、`international` 等 |
| `ARTICLE_CODE` | 商品 Code | `sfm_inferenceglobal_public_intl` 等 |

所有维度的 `filter.dimensions[].values` 均可传特殊值 `DIMENSION_FILTER_NULL_VALUE`，用于匹配该字段为 NULL 或空字符串的数据。

## 关键参数

### 公共参数

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `groupBy` | array\<object\> | 是 | **必须且只能包含 1 个元素**，元素内 `code` 为维度 Code |
| `filter.dimensions[].code` | string | 否 | 筛选维度 Code |
| `filter.dimensions[].values` | array\<string\> | 否 | 筛选值列表 |
| `filter.dimensions[].selectType` | string | 否 | `IN`（包含）/ `NOT`（排除） |
| `topNum` | integer | 否 | 返回分组数，1～20，默认 20 |
| `zeroFilter` | boolean | 否 | 是否过滤金额为 0 的分组，默认 `true` |
| `regionId` | string | 否 | 地域 ID，如 `cn-beijing` |
| `locale` | string | 否 | 返回语言，`en-US`（默认）/ `zh-CN`，影响分组 `name` 展示 |

### 时间参数差异

- GetBillingOverview：`billMonth`（string，必填），格式 `YYYY-MM`，如 `2026-08`。
- GetBillingTrend：
  - `granularity`（string，必填）：`DAY` / `MONTH`；
  - `timePeriod.start`、`timePeriod.end`（string，必填）：格式 `YYYY-MM-DD`，如 `2026-08-01` ~ `2026-08-31`。

## 使用方式

### 1. 查询某月按业务类型的费用构成

```http
GET /modelstudio/billing/overview
  ?billMonth=2026-08
  &groupBy=[{"code":"MAAS_TYPE"}]
  &topNum=10
  &locale=zh-CN
```

返回中的 `data.groups` 按金额降序排列，每项包含 `key`、`name`、`articleCodes`、`amount`、`percentage`；顶层给出 `totalAmount`、`pretaxAmount`、`taxAmount`、`currency`。

### 2. 查询某月按模型的每日费用趋势（只看指定模型）

```http
GET /modelstudio/billing/trend
  ?granularity=DAY
  &timePeriod={"start":"2026-08-01","end":"2026-08-31"}
  &groupBy=[{"code":"BASE_MODEL"}]
  &filter={"dimensions":[{"code":"BASE_MODEL","values":["qwen-max","qwen-plus"],"selectType":"IN"}]}
  &topNum=20
```

返回结构分三层：

- `data.costTotals`：整个时间范围的费用合计（含 TopN 与"其他"）；
- `data.groupByTotal[]`：周期内各 TopN 分组（及可选"其他"）的合计；
- `data.resultByTime[]`：按时间升序的趋势列表，`period` 在 `DAY` 下为 `yyyyMMdd`、`MONTH` 下为 `yyyyMM`，内含 `total` 与 `periodDetails[]`（分组明细及 `percentage`）。

> **注意**：上述示例中的对象/数组型参数（`groupBy`、`filter`、`timePeriod`）在原始文档中仅以表格形式给出结构，未明确 GET 请求下的序列化方式。实际调用请以 OpenAPI 门户/SDK 的参数序列化规则为准，不要直接照抄示例中的裸 JSON 字符串。

### 3. 典型组合

- 成本分摊：`groupBy=WORKSPACE_ID` 或 `API_KEY_ID`，配合 `filter` 限定 `MAAS_TYPE=inference`。
- 区分订阅与按量：`filter` 使用 `FEE_TYPE`（`billing` / `subscription`）或 `CHARGE_TYPE`（`postpaid` / `prepaid`）。
- 多地域/多站点账单拆分：`BUSINESS_REGION`、`SERVICE_SITE`、`ARTICLE_CODE`。

## 返回字段中的特殊值

| 特殊值 | 出现位置 | 含义 |
| --- | --- | --- |
| `DIMENSION_FILTER_NULL_VALUE` | 入参 `filter.dimensions[].values`；Overview 返回 `data.groups.key` | 匹配/表示字段为 NULL 或空字符串的数据（Overview 中该分组 `name` 展示为 `-`） |
| `DIMENSION_GROUP_OTHERS_VALUE` | Trend 返回 `data.resultByTime[].periodDetails[].key` | TopN 之外的数据合并项（"其他"） |

金额类字段（`amount`、`pretaxAmount`、`taxAmount`、`percentage`）均为 **string** 类型，计算时请自行转为高精度数值（如 decimal），避免浮点误差。

## 限制和注意事项

1. **单维度分组**：两个接口的 `groupBy` 当前都必须且只能传入一个维度，无法做多维交叉分组；需要交叉分析时，请用 `groupBy` + `filter` 组合多次查询。
2. **TopN 上限 20**：`topNum` 取值范围 1～20，默认 20。长尾模型/业务空间较多时，超出部分会被合并，明细粒度受限。
3. **零金额分组默认被过滤**：`zeroFilter` 默认 `true`，若需要展示"零消费"的模型或业务空间，须显式传 `false`。
4. **默认语言为英文**：`locale` 默认 `en-US`，中文看板需显式传 `zh-CN`，否则 `name` 返回英文展示名。
5. **时间粒度**：Overview 只支持整月（`YYYY-MM`），无法查询任意区间；跨月或自定义区间请使用 Trend。
6. **percentage 口径不同**，跨接口对比时不要直接相加或对齐：

> **注意**：`percentage` 的分母在两个接口中不一致。[GetBillingOverview](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingoverview.md) 中 `data.groups.percentage` 是"占 **TopN 金额合计**的比例"；而 [GetBillingTrend](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingtrend.md) 中 `periodDetails.percentage` 是"占**当前周期总金额**的比例"。

> **注意**：关于 TopN 之外的数据，Trend 文档明确说明"其余分组合并为其他"（并在 `costTotals` 中包含"其他"），而 Overview 文档仅描述 `topNum` 默认值，未说明是否合并"其他"分组，且返回字段中没有对应的合计项。因此 Overview 的 `data.groups` 金额之和可能小于 `data.totalAmount`，做对账时应以顶层 `totalAmount` 为准，不要以分组求和替代总额。

> **注意**：Overview 的分组字段仅提供 `amount` 与 `percentage`，不含 `pretaxAmount` / `taxAmount`（这两个字段只在顶层返回）；Trend 则在分组层同时返回不含税与税费金额。需要按维度拆分税额时，只能使用 Trend 接口。

7. **示例值不代表实际币种**：Overview 示例返回 `USD`、Trend 示例返回 `CNY`，实际币种由返回中的 `currency` 决定，请勿硬编码。
8. **维度取值以账单实际数据为准**：`BUSINESS_REGION`、`SERVICE_SITE`、`ARTICLE_CODE` 等文档仅给出示例枚举，可能随商品/地域上线而变化，建议先不带 `filter` 分组查询一次，获取真实 `key` 后再构造筛选条件。

## 来源文档

- [账单](../../raw/model-api-reference/billing-api.md) · [官网](https://help.aliyun.com/zh/model-studio/billing-api)
- [GetBillingTrend](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingtrend.md) · [官网](https://help.aliyun.com/zh/model-studio/api-modelstudio-2026-02-10-getbillingtrend)
- [GetBillingOverview](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingoverview.md) · [官网](https://help.aliyun.com/zh/model-studio/api-modelstudio-2026-02-10-getbillingoverview)


