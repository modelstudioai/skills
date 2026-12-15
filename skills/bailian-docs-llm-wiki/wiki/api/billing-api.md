# billing api

百炼平台提供账单查询 API，支持获取指定月份的账单总览及时间范围内的费用趋势数据。开发者可通过该接口按业务类型、模型、API Key 等维度进行分组聚合与筛选，实现精细化的成本监控与分析。

## 核心功能

Billing API 主要包含两个核心接口，分别用于宏观概览和微观趋势分析：

1.  **GetBillingOverview**：查询指定月份的账单总览信息。适用于快速了解当月整体消费情况及 TopN 费用分布。
2.  **GetBillingTrend**：查询指定时间范围（按天或按月）的账单趋势。适用于分析费用随时间的变化规律及特定维度的长期走势。

详细接口定义请参考 [账单](../../raw/model-api-reference/billing-api.md)。

## 关键参数说明

两个接口共享大部分请求参数结构，但在时间范围和粒度上有所区别。以下是通用及特有参数的详细说明：

### 通用参数

| 参数名 | 类型 | 必填 | 描述 |
| :--- | :--- | :--- | :--- |
| `groupBy` | array<object> | 是 | 分组条件列表。**当前必须且只能传入一个分组维度**。 |
| `filter` | object | 否 | 过滤条件对象，包含 `dimensions` 数组。 |
| `topNum` | integer | 否 | 返回分组数量，范围 1～20，默认 20。超出部分在趋势接口中合并为“其他”。 |
| `zeroFilter` | boolean | 否 | 是否过滤金额为 0 的分组，默认 true。 |
| `regionId` | string | 否 | 地域 ID，如 `cn-beijing`。 |
| `locale` | string | 否 | 返回语言，默认 `en-US`。可选 `zh-CN`。 |

### 维度 Code (Dimension Codes)

`groupBy[].code` 和 `filter.dimensions[].code` 支持以下值（建议统一使用大写）：

*   `MAAS_TYPE`: MaaS 业务类型（inference, training, model_units, capacity_reserved）
*   `BASE_MODEL`: 基础模型（如 qwen-plus）
*   `API_KEY_ID`: API Key ID
*   `WORKSPACE_ID`: 业务空间 ID
*   `FEE_TYPE`: 费用类型（billing, subscription）
*   `CHARGE_TYPE`: 付费类型（postpaid, prepaid）
*   `BUSINESS_REGION`: 业务地域
*   `SERVICE_SITE`: 服务站点
*   `ARTICLE_CODE`: 商品 Code

> **注意**：所有维度的 `filter.dimensions[].values` 均可传 `DIMENSION_FILTER_NULL_VALUE`，表示匹配字段为 NULL 或空字符串的数据。

### 接口特有参数

#### GetBillingOverview
*   **Endpoint**: `GET /modelstudio/billing/overview`
*   **billMonth** (string, 必填): 账单月份，格式为 `YYYY-MM`。

参考文档：[GetBillingOverview](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingoverview.md)

#### GetBillingTrend
*   **Endpoint**: `GET /modelstudio/billing/trend`
*   **granularity** (string, 必填): 查询粒度，取值 `MONTH` 或 `DAY`。
*   **timePeriod** (object, 必填): 查询时间范围。
    *   `start` (string, 必填): 开始时间，格式 `YYYY-MM-DD`。
    *   `end` (string, 必填): 结束时间，格式 `YYYY-MM-DD`。

参考文档：[GetBillingTrend](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingtrend.md)

## 使用方式示例

### 1. 查询账单概览

假设需要查询 2026 年 8 月按 `MAAS_TYPE` 分组的账单，并筛选出 `inference` 类型的费用：

```json
{
  "billMonth": "2026-08",
  "groupBy": [
    {
      "code": "MAAS_TYPE"
    }
  ],
  "filter": {
    "dimensions": [
      {
        "code": "MAAS_TYPE",
        "values": ["inference"],
        "selectType": "IN"
      }
    ]
  },
  "topNum": 5,
  "locale": "zh-CN"
}
```

响应中将包含 `data.totalAmount`（总金额）、`data.pretaxAmount`（不含税金额）以及 `data.groups`（TopN 分组详情）。

### 2. 查询账单趋势

假设需要查询 2026 年 8 月 1 日至 31 日，按天粒度统计，并按 `BASE_MODEL` 分组的费用趋势：

```json
{
  "granularity": "DAY",
  "timePeriod": {
    "start": "2026-08-01",
    "end": "2026-08-31"
  },
  "groupBy": [
    {
      "code": "BASE_MODEL"
    }
  ],
  "topNum": 10,
  "locale": "zh-CN"
}
```

响应结构较为复杂，包含：
*   `data.costTotals`: 整个时间范围的合计。
*   `data.groupByTotal`: 各分组在整个时间范围的合计。
*   `data.resultByTime`: 按时间升序排列的趋势列表，每个时间点包含 `total` 和 `periodDetails`（具体分组明细）。

## 限制与注意事项

1.  **分组维度限制**：`groupBy` 参数虽然定义为数组，但当前版本**必须且只能传入一个元素**。不支持多维度同时分组。
2.  **TopN 处理**：
    *   在 `GetBillingOverview` 中，仅返回前 N 个分组，其余数据不展示。
    *   在 `GetBillingTrend` 中，若分组数超过 `topNum`，剩余分组合并为“其他”（key 为 `DIMENSION_GROUP_OTHERS_VALUE`），确保总额准确。
3.  **金额精度**：返回的金额均为字符串类型，保留两位小数。币种由 `currency` 字段标识（如 USD, CNY）。
4.  **空值处理**：若某维度值为空，在 `groupBy` 结果中可能显示为 `-` 或特定占位符；在 `filter` 中可使用 `DIMENSION_FILTER_NULL_VALUE` 进行精确匹配。
5.  **数据延迟**：账单数据可能存在一定的生成延迟，建议查询非实时数据时预留缓冲时间。

## 来源文档

- [账单](../../raw/model-api-reference/billing-api.md) · [官网](https://help.aliyun.com/zh/model-studio/billing-api)
- [GetBillingOverview](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingoverview.md) · [官网](https://help.aliyun.com/zh/model-studio/api-modelstudio-2026-02-10-getbillingoverview)
- [GetBillingTrend](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingtrend.md) · [官网](https://help.aliyun.com/zh/model-studio/api-modelstudio-2026-02-10-getbillingtrend)


