# billing api

百炼平台提供账单查询 API，支持获取指定月份的账单总览及时间范围内的费用趋势数据。开发者可通过该接口按业务类型、模型、API Key 等维度进行分组聚合与筛选，实现精细化的成本监控与分析。

## 核心功能

Billing API 主要包含两个核心接口，分别用于宏观概览和微观趋势分析：

1.  **GetBillingOverview**：查询指定月份的账单总览信息。适用于快速了解当月整体消费情况及各维度的占比分布。
2.  **GetBillingTrend**：查询指定时间范围内的账单趋势。支持按天或按月粒度聚合，适用于分析费用随时间的变化规律。

详细接口定义请参考 [账单](../../raw/model-api-reference/billing-api.md)。

## 关键参数说明

两个接口共享大部分请求参数结构，但在时间范围和聚合粒度上有所区别。以下是通用及特有参数的详细说明：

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

`groupBy[].code` 和 `filter.dimensions[].code` 支持以下常用维度（建议统一使用大写）：

*   `MAAS_TYPE`: MaaS 业务类型（inference, training, model_units, capacity_reserved）
*   `BASE_MODEL`: 基础模型名称（如 qwen-plus）
*   `API_KEY_ID`: API Key ID
*   `WORKSPACE_ID`: 业务空间 ID
*   `FEE_TYPE`: 费用类型（billing, subscription）
*   `CHARGE_TYPE`: 付费类型（postpaid, prepaid）
*   `BUSINESS_REGION`: 业务地域
*   `SERVICE_SITE`: 服务站点
*   `ARTICLE_CODE`: 商品 Code

> **注意**：所有维度的 `filter.dimensions[].values` 均可传特殊值 `DIMENSION_FILTER_NULL_VALUE`，表示匹配字段为 NULL 或空字符串的数据。

### 接口特有参数

#### GetBillingOverview
*   **Endpoint**: `GET /modelstudio/billing/overview`
*   **billMonth** (string, 必填): 账单月份，格式 `YYYY-MM`。

参考文档：[GetBillingOverview](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingoverview.md)

#### GetBillingTrend
*   **Endpoint**: `GET /modelstudio/billing/trend`
*   **granularity** (string, 必填): 查询粒度，取值 `MONTH` 或 `DAY`。
*   **timePeriod** (object, 必填): 时间范围对象。
    *   `start` (string): 开始日期，格式 `YYYY-MM-DD`。
    *   `end` (string): 结束日期，格式 `YYYY-MM-DD`。

参考文档：[GetBillingTrend](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingtrend.md)

## 使用方式示例

### 1. 查询某月按业务类型分组的账单概览

```json
// Request
GET /modelstudio/billing/overview?billMonth=2026-08&groupBy=[{"code":"MAAS_TYPE"}]&locale=zh-CN

// Response Snippet
{
  "data": {
    "currency": "USD",
    "totalAmount": "31228.60",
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

### 2. 查询近一个月按天统计的特定模型费用趋势

```json
// Request
GET /modelstudio/billing/trend?granularity=DAY&timePeriod={"start":"2026-08-01","end":"2026-08-31"}&groupBy=[{"code":"BASE_MODEL"}]&filter={"dimensions":[{"code":"BASE_MODEL","values":["qwen-max"],"selectType":"IN"}]}

// Response Snippet
{
  "data": {
    "costTotals": { "amount": "100", "currency": "CNY" },
    "resultByTime": [
      {
        "period": "20260801",
        "total": { "amount": "30" },
        "periodDetails": [
          {
            "key": "qwen-max",
            "amount": "20",
            "percentage": "0.6667"
          }
        ]
      }
    ]
  }
}
```

## 限制与注意事项

1.  **分组限制**：`groupBy` 参数虽然定义为数组，但当前版本**必须且只能传入一个元素**。不支持多维度同时分组。
2.  **TopN 处理**：
    *   在 `GetBillingOverview` 中，仅返回金额最高的前 N 个分组。
    *   在 `GetBillingTrend` 中，若分组数超过 `topNum`，剩余分组合并为“其他”（Key 为 `DIMENSION_GROUP_OTHERS_VALUE`），并在 `groupByTotal` 中体现。
3.  **数据一致性**：
    > **注意**：`GetBillingOverview` 返回的是单月汇总数据，而 `GetBillingTrend` 返回的是时间序列数据。两者在计算“不含税金额”和“税费”时逻辑一致，但趋势接口提供了更细粒度的周期拆分。请根据业务场景选择合适接口，避免重复拉取全量历史数据进行本地聚合。
4.  **币种显示**：返回数据中的 `currency` 字段取决于账户配置及地域，常见值为 `USD` 或 `CNY`，前端展示时需动态适配。

## 来源文档

- [账单](../../raw/model-api-reference/billing-api.md) · [官网](https://help.aliyun.com/zh/model-studio/billing-api)
- [GetBillingOverview](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingoverview.md) · [官网](https://help.aliyun.com/zh/model-studio/api-modelstudio-2026-02-10-getbillingoverview)
- [GetBillingTrend](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingtrend.md) · [官网](https://help.aliyun.com/zh/model-studio/api-modelstudio-2026-02-10-getbillingtrend)


