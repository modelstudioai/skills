# billing api

百炼（Model Studio）账单 API 提供账单费用的聚合查询能力，包含月度账单总览和时间范围内的费用趋势两个只读接口。两者共享同一套分组维度（MaaS 业务类型、基础模型、API Key、业务空间等）与筛选语法，可用于自建成本看板、按模型/业务空间分摊费用、以及日粒度用量成本监控。本文汇总两个接口的参数、返回结构与调用注意事项。

## 接口一览

| 接口 | 方法与路径 | 用途 |
| --- | --- | --- |
| [GetBillingOverview](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingoverview.md) | `GET /modelstudio/billing/overview` | 查询单个账单月份的费用总览，按一个维度分组返回 TopN |
| [GetBillingTrend](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingtrend.md) | `GET /modelstudio/billing/trend` | 查询时间区间内的费用趋势，按天/月聚合，并按一个维度分组 |

两个接口均为 GET 请求，返回统一的 `requestId` / `code` / `message` / `success` / `data` 外层结构，业务数据在 `data` 中。

## 支持的分组与筛选维度

`groupBy[].code` 与 `filter.dimensions[].code` 使用同一套维度枚举（建议统一大写），两个接口完全一致：

| 维度 Code | 含义 | 可筛选值 |
| --- | --- | --- |
| `MAAS_TYPE` | MaaS 业务类型 | `inference`（模型调用）、`training`（模型训练）、`model_units`（模型单元）、`capacity_reserved`（容量预留） |
| `BASE_MODEL` | 基础模型 | 账单中的原始模型名，如 `qwen-plus`、`qwen-max` |
| `API_KEY_ID` | API Key ID | 账单中的原始 API Key ID |
| `WORKSPACE_ID` | 业务空间 ID | 账单中的原始 Workspace ID |
| `FEE_TYPE` | 费用类型 | `billing`（账单费用）、`subscription`（订阅购买费用） |
| `CHARGE_TYPE` | 付费类型 | `postpaid`（后付费）、`prepaid`（预付费） |
| `BUSINESS_REGION` | 业务地域 | `cn-beijing`、`ap-southeast-1`、`cn-hongkong` 等，以实际值为准 |
| `SERVICE_SITE` | 服务站点 | `asia-pacific-china`、`global`、`international` 等，以实际值为准 |
| `ARTICLE_CODE` | 商品 Code | 如 `sfm_inferenceglobal_public_intl`，以实际值为准 |

所有维度的 `filter.dimensions[].values` 均可传特殊值 `DIMENSION_FILTER_NULL_VALUE`，用于匹配该字段为 NULL 或空字符串的账单数据。

## 关键参数

### 公共参数

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `groupBy` | array&lt;object&gt; | 是 | 分组条件，**必须且只能包含一个元素**，元素内 `code` 为维度 Code |
| `filter.dimensions[].code` | string | 否 | 筛选维度 Code |
| `filter.dimensions[].values` | array&lt;string&gt; | 否 | 筛选值列表 |
| `filter.dimensions[].selectType` | string | 否 | `IN`（包含）或 `NOT`（排除） |
| `topNum` | integer | 否 | 返回分组数量，1～20，默认 20 |
| `zeroFilter` | boolean | 否 | 是否过滤金额为 0 的分组，默认 `true` |
| `regionId` | string | 否 | 地域 ID，如 `cn-beijing` |
| `locale` | string | 否 | 展示名称语言，`en-US`（默认）或 `zh-CN` |

### 接口特有参数

- 总览接口：`billMonth`（string，必填），格式 `YYYY-MM`，如 `2026-08`。详见 [GetBillingOverview](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingoverview.md)。
- 趋势接口：`granularity`（string，必填，`DAY` 或 `MONTH`）与 `timePeriod.start` / `timePeriod.end`（string，必填，格式 `YYYY-MM-DD`）。详见 [GetBillingTrend](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingtrend.md)。

## 使用方式

### 1. 查询某月按业务类型的费用构成

```text
GET /modelstudio/billing/overview
  ?billMonth=2026-08
  &groupBy=[{"code":"MAAS_TYPE"}]
  &topNum=20
  &locale=zh-CN
```

返回 `data.totalAmount` / `pretaxAmount` / `taxAmount` / `currency` 为该月合计，`data.groups` 为按金额降序的 TopN 分组，每项含 `key`（维度原始值）、`name`（受 `locale` 影响的展示名）、`articleCodes`（涉及的商品 Code）、`amount`、`percentage`。

### 2. 查询某月按基础模型的日趋势

```text
GET /modelstudio/billing/trend
  ?granularity=DAY
  &timePeriod={"start":"2026-08-01","end":"2026-08-31"}
  &groupBy=[{"code":"BASE_MODEL"}]
  &filter={"dimensions":[{"code":"MAAS_TYPE","values":["inference"],"selectType":"IN"}]}
  &topNum=10
```

返回三部分数据：

- `data.costTotals`：整个区间的费用合计（含 TopN 与"其他"），字段 `amount` / `pretaxAmount` / `taxAmount` / `currency`。
- `data.groupByTotal`：区间内各 TopN 分组（及可选"其他"）的金额、不含税金额、税费。
- `data.resultByTime`：按时间升序的周期列表，`period` 在 `DAY` 下为 `yyyyMMdd`、`MONTH` 下为 `yyyyMM`；`total` 为该周期合计，`periodDetails` 为该周期实际存在的分组明细（含 `percentage`）。

> 上述示例中的 JSON 结构参数（`groupBy`、`filter`、`timePeriod`）在 GET 请求中需按网关要求进行序列化与 URL 编码，具体序列化形式以实际 SDK/网关约定为准。

### 3. 典型组合

- 成本分摊：`groupBy=WORKSPACE_ID` 或 `API_KEY_ID`，配合 `filter` 限定 `MAAS_TYPE=inference`。
- 订阅与调用分离：`groupBy=FEE_TYPE`，区分 `billing` 与 `subscription`。
- 缺失归因数据排查：`filter.dimensions[].values=["DIMENSION_FILTER_NULL_VALUE"]`。

## 返回结构差异对照

| 能力 | 总览接口 | 趋势接口 |
| --- | --- | --- |
| 时间维度 | 单月，无时间序列 | 按天/月的时间序列 |
| 分组明细字段 | `key`、`name`、`articleCodes`、`amount`、`percentage` | `key`、`name`、`amount`、`pretaxAmount`、`taxAmount`、`percentage` |
| 分组级税费拆分 | 不提供（仅总额级） | 提供 |
| 商品 Code 列表 | 提供 `articleCodes` | 不提供 |
| 超出 TopN 的数据 | 文档未说明合并规则 | 合并为"其他"，`key` 为 `DIMENSION_GROUP_OTHERS_VALUE` |

## 限制和注意事项

- **分组维度只能有一个**：两个接口的 `groupBy` 均要求数组长度为 1，不支持多维交叉分组；需要交叉分析时请用 `filter` 固定其他维度后多次调用。
- **TopN 上限 20**：`topNum` 取值 1～20，无法通过分页获取全量分组；维度基数较大（如 `API_KEY_ID`）时结果会被截断。
- **默认过滤零金额**：`zeroFilter` 默认 `true`，若需展示零费用分组必须显式传 `false`。
- **默认英文展示名**：`locale` 默认 `en-US`，中文看板需显式传 `zh-CN`；`name` 仅用于展示，程序逻辑应始终使用 `key`。
- **金额为字符串**：所有金额与比例字段均为 string 类型，计算前需转为高精度数值类型，避免浮点误差。
- **空值语义**：分组 `key` 为空时返回 `DIMENSION_FILTER_NULL_VALUE`，总览接口的 `name` 空值展示为 `-`。

> **注意**：`percentage` 的分母在两个接口中不一致。总览接口为"分组金额占 **TopN 金额合计** 的比例"，而趋势接口为"分组金额占 **当前周期总金额** 的比例"。因此总览接口的 `percentage` 不能直接与 `data.totalAmount` 相乘反推金额，跨接口对比占比时务必先统一分母。

> **注意**：`topNum` 的溢出处理仅在趋势接口中明确说明（其余分组合并为"其他"，`key` 为 `DIMENSION_GROUP_OTHERS_VALUE`），总览接口文档未描述该行为。不要假设总览接口的 `groups` 金额之和等于 `totalAmount`，需要"其他"口径时优先使用趋势接口。

> **注意**：两篇文档的返回示例币种不同（总览为 `USD`，趋势为 `CNY`），这属于示例差异而非接口约定。实际币种以返回的 `currency` 字段为准，多站点/多地域账号不要硬编码币种。

> **注意**：`BUSINESS_REGION`、`SERVICE_SITE`、`ARTICLE_CODE` 的可选值在文档中标注为"取值以实际值为准"，属于开放枚举。请勿在代码中做白名单校验，建议先不带 `filter` 分组查询一次以获取当前账号的实际取值。

参数与返回字段的完整定义分别见 [GetBillingOverview](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingoverview.md) 与 [GetBillingTrend](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingtrend.md)（API 版本 `2026-02-10`）。

## 来源文档

- [GetBillingOverview](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingoverview.md)
- [GetBillingTrend](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingtrend.md)


