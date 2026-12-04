# billing api

百炼平台提供账单查询 API，支持按月获取费用总览和按时间范围获取费用趋势。开发者可通过维度分组与筛选，分析模型调用、训练、订阅等不同业务类型的费用分布。当前包含两个接口：[GetBillingOverview](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingoverview.md) 用于单月账单聚合，[GetBillingTrend](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingtrend.md) 用于跨周期的费用趋势分析。

## 接口列表

| 接口 | 路径 | 用途 |
|------|------|------|
| GetBillingOverview | `GET /modelstudio/billing/overview` | 查询指定月份的账单总览，按维度分组返回 TopN 费用排名 |
| GetBillingTrend | `GET /modelstudio/billing/trend` | 查询指定时间范围内的账单趋势，支持按天/按月聚合 |

## 支持的分组与筛选维度

两个接口共享相同的维度体系，`groupBy[].code` 和 `filter.dimensions[].code` 均支持以下值（建议统一大写）：

| 维度 Code | 含义 | 可传值示例 |
|-----------|------|-----------|
| `MAAS_TYPE` | MaaS 业务类型 | `inference`、`training`、`model_units`、`capacity_reserved` |
| `BASE_MODEL` | 基础模型 | `qwen-plus`、`qwen-max` 等账单中的原始值 |
| `API_KEY_ID` | API Key ID | 账单数据中的原始值 |
| `WORKSPACE_ID` | 业务空间 ID | 账单数据中的原始值 |
| `FEE_TYPE` | 费用类型 | `billing`（账单费用）、`subscription`（订阅购买费用） |
| `CHARGE_TYPE` | 付费类型 | `postpaid`（后付费）、`prepaid`（预付费） |
| `BUSINESS_REGION` | 业务地域 | `cn-beijing`、`ap-southeast-1`、`cn-hongkong` 等 |
| `SERVICE_SITE` | 服务站点 | `asia-pacific-china`、`global`、`international` 等 |
| `ARTICLE_CODE` | 商品 Code | `sfm_inferenceglobal_public_intl` 等 |

所有维度的 `filter.dimensions[].values` 均可传 `DIMENSION_FILTER_NULL_VALUE`，匹配字段为 NULL 或空字符串的数据。

## 关键参数

### 公共参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `groupBy` | array\<object\> | 是 | 分组条件，**必须且只能传入一个维度** |
| `filter.dimensions` | array\<object\> | 否 | 筛选条件，支持 `IN`（包含）和 `NOT`（排除）两种 selectType |
| `topNum` | integer | 否 | 返回分组数量，范围 1～20，默认 20 |
| `zeroFilter` | boolean | 否 | 是否过滤金额为 0 的分组，默认 `true` |
| `regionId` | string | 否 | 地域 ID，如 `cn-beijing` |
| `locale` | string | 否 | 返回语言，`en-US`（默认）或 `zh-CN` |

### GetBillingOverview 专有参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `billMonth` | string | 是 | 账单月份，格式 `YYYY-MM`，如 `2026-08` |

详细参数定义见 [GetBillingOverview](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingoverview.md)。

### GetBillingTrend 专有参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `granularity` | string | 是 | 查询粒度：`DAY`（按天）或 `MONTH`（按月） |
| `timePeriod.start` | string | 是 | 开始日期，格式 `YYYY-MM-DD` |
| `timePeriod.end` | string | 是 | 结束日期，格式 `YYYY-MM-DD` |

详细参数定义见 [GetBillingTrend](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingtrend.md)。

## 返回结构

### GetBillingOverview

返回 `data` 对象包含：
- **currency** — 币种（如 USD）
- **totalAmount / pretaxAmount / taxAmount** — 含税总额、不含税金额、税费
- **groups[]** — 按金额降序排列的 TopN 分组，每项含 `key`、`name`、`articleCodes`、`amount`、`percentage`

### GetBillingTrend

返回 `data` 对象包含三层结构：
- **costTotals** — 整个时间范围的费用合计（含 TopN 和"其他"）
- **groupByTotal[]** — 各分组在整个周期内的费用小计
- **resultByTime[]** — 按时间升序的趋势列表，每个周期含 `period`（DAY 返回 `yyyyMMdd`，MONTH 返回 `yyyyMM`）、`total` 和 `periodDetails[]`

> **注意**：GetBillingTrend 中超出 topNum 的分组合并为 `DIMENSION_GROUP_OTHERS_VALUE`（"其他"），而 GetBillingOverview 仅返回 TopN 分组，不包含"其他"汇总。两个接口的 `percentage` 计算基数也不同：Overview 基于 TopN 合计，Trend 基于当前周期总金额。

## 使用示例

**查询某月按业务类型的费用分布：**

```
GET /modelstudio/billing/overview?billMonth=2026-08&groupBy[0].code=MAAS_TYPE&locale=zh-CN
```

**查询某月按模型的每日费用趋势，仅看 qwen-max：**

```
GET /modelstudio/billing/trend?granularity=DAY&timePeriod.start=2026-08-01&timePeriod.end=2026-08-31&groupBy[0].code=BASE_MODEL&filter.dimensions[0].code=BASE_MODEL&filter.dimensions[0].values[0]=qwen-max&filter.dimensions[0].selectType=IN
```

## 限制与注意事项

- `groupBy` 当前只支持传入**一个**分组维度，不支持多维度交叉分组。
- `topNum` 最大值为 20；如需查看全部分组明细，需结合 filter 缩小范围后多次查询。
- `zeroFilter` 默认为 `true`，金额为 0 的分组不会出现在结果中；如需完整数据请显式设为 `false`。
- `locale` 影响返回的 `name` 字段展示语言，不影响 `key` 值。
- 金额字段均为 string 类型，使用时需注意精度处理。

## 来源文档

- [GetBillingOverview](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingoverview.md) · [官网](https://help.aliyun.com/zh/model-studio/api-modelstudio-2026-02-10-getbillingoverview)
- [GetBillingTrend](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingtrend.md) · [官网](https://help.aliyun.com/zh/model-studio/api-modelstudio-2026-02-10-getbillingtrend)


