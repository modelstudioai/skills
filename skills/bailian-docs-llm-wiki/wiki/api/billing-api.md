# billing api

百炼平台 Billing API 提供账单数据的程序化查询能力，支持按月总览和按时间趋势两种维度获取费用信息。开发者可通过分组聚合与筛选条件，灵活分析模型调用、训练、容量预留等不同业务类型的费用分布。当前包含 [GetBillingOverview](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingoverview.md) 和 [GetBillingTrend](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingtrend.md) 两个接口。

## 接口概览

| 接口 | 路径 | 用途 |
|------|------|------|
| GetBillingOverview | `GET /modelstudio/billing/overview` | 查询指定月份的账单总览，返回 TopN 分组及金额占比 |
| GetBillingTrend | `GET /modelstudio/billing/trend` | 查询指定时间范围内的费用趋势，支持按天/按月聚合 |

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
| `BUSINESS_REGION` | 业务地域 | `cn-beijing`、`ap-southeast-1` 等 |
| `SERVICE_SITE` | 服务站点 | `asia-pacific-china`、`global`、`international` 等 |
| `ARTICLE_CODE` | 商品 Code | `sfm_inferenceglobal_public_intl` 等 |

所有维度的 `filter.dimensions[].values` 均可传 `DIMENSION_FILTER_NULL_VALUE`，用于匹配字段为 NULL 或空字符串的数据。

## 关键参数说明

### GetBillingOverview 专有参数

参考 [GetBillingOverview](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingoverview.md) 完整定义：

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `billMonth` | string | 是 | 账单月份，格式 `YYYY-MM` |
| `groupBy` | array\<object\> | 是 | 分组条件，**必须且只能传入一个维度** |
| `topNum` | integer | 否 | 返回分组数量，1～20，默认 20 |
| `zeroFilter` | boolean | 否 | 是否过滤金额为 0 的分组，默认 `true` |

### GetBillingTrend 专有参数

参考 [GetBillingTrend](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingtrend.md) 完整定义：

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `granularity` | string | 是 | 查询粒度：`DAY`（按天）或 `MONTH`（按月） |
| `timePeriod.start` | string | 是 | 开始时间，格式 `YYYY-MM-DD` |
| `timePeriod.end` | string | 是 | 结束时间，格式 `YYYY-MM-DD` |
| `groupBy` | array\<object\> | 是 | 分组条件，**必须且只能包含一个元素** |
| `topNum` | integer | 否 | 返回分组数量，1～20，默认 20；超出部分合并为"其他" |

### 公共可选参数

两个接口均支持：

- **`filter`**：维度过滤条件，支持 `IN`（包含）和 `NOT`（排除）两种 `selectType`。
- **`regionId`**：地域 ID，如 `cn-beijing`。
- **`locale`**：返回语言，`en-US`（默认）或 `zh-CN`。

## 使用方式

### 查询月度账单总览

```http
GET /modelstudio/billing/overview?billMonth=2026-08&groupBy[0].code=MAAS_TYPE&topNum=10&locale=zh-CN
```

返回结构核心字段：

```json
{
  "data": {
    "currency": "USD",
    "totalAmount": "31228.60",
    "pretaxAmount": "28729.32",
    "taxAmount": "2499.28",
    "groups": [
      {
        "key": "inference",
        "name": "模型调用",
        "amount": "3000",
        "percentage": "0.10"
      }
    ]
  }
}
```

`groups` 按金额降序排列，`percentage` 为该分组占 TopN 合计的比例。

### 查询费用趋势

```http
GET /modelstudio/billing/trend?granularity=DAY&timePeriod.start=2026-08-01&timePeriod.end=2026-08-31&groupBy[0].code=BASE_MODEL&filter.dimensions[0].code=MAAS_TYPE&filter.dimensions[0].values[0]=inference&filter.dimensions[0].selectType=IN
```

返回结构包含三层数据：

- **`costTotals`**：整个时间范围的费用合计（含 TopN 和"其他"）。
- **`groupByTotal`**：各分组在整个周期内的费用汇总。
- **`resultByTime`**：按时间升序的趋势列表，每个周期包含 `total` 和 `periodDetails`。

`period` 格式随粒度变化：`DAY` 返回 `yyyyMMdd`，`MONTH` 返回 `yyyyMM`。

## 限制和注意事项

1. **单维度分组限制**：两个接口的 `groupBy` 均只允许传入一个分组维度，不支持多维度交叉分组。如需多维分析，需多次调用并自行聚合。

2. **TopN 上限**：`topNum` 最大值为 20。GetBillingTrend 中超出 TopN 的分组合并为 `DIMENSION_GROUP_OTHERS_VALUE`；GetBillingOverview 仅返回 TopN，不包含"其他"汇总。

3. **金额字段均为字符串类型**：所有金额（`amount`、`pretaxAmount`、`taxAmount`）和比例（`percentage`）均以 string 返回，使用时需自行转换为数值类型进行计算。

4. **币种差异**：GetBillingOverview 示例返回 `USD`，GetBillingTrend 示例返回 `CNY`，实际币种取决于账户和地域配置，请以返回值中的 `currency` 字段为准。

5. **空值处理**：分组维度值为空时，GetBillingOverview 返回 `DIMENSION_FILTER_NULL_VALUE` 作为 key，展示名称为 `-`；筛选时也可用该特殊值匹配空数据。

> **注意**：GetBillingOverview 的 `data.groups` 中包含 `articleCodes` 字段（商品 Code 列表），而 GetBillingTrend 的分组结构中不包含此字段。如需获取商品维度明细，应使用 Overview 接口或直接以 `ARTICLE_CODE` 作为分组维度查询。

## 来源文档

- [GetBillingOverview](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingoverview.md)
- [GetBillingTrend](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingtrend.md)


