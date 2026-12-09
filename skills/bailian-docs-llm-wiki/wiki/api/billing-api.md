# billing api

百炼平台提供账单查询 API，支持按月查看费用概览和按天/月查看费用趋势。开发者可通过这两个接口实现自动化的成本监控与分析，支持按模型、业务类型、API Key 等多维度分组聚合与筛选。

## 支持的接口

| 接口 | 路径 | 用途 |
|------|------|------|
| [GetBillingOverview](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingoverview.md) | `GET /modelstudio/billing/overview` | 查询指定月份的账单总览，返回 TopN 分组及金额占比 |
| [GetBillingTrend](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingtrend.md) | `GET /modelstudio/billing/trend` | 查询指定时间范围内的费用趋势，按天或按月聚合 |

两个接口的完整目录见 [账单](../../raw/model-api-reference/billing-api.md)。

## 关键参数

### 公共参数

两个接口共享以下参数设计：

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `groupBy` | array\<object\> | 是 | 分组条件，**必须且只能传入一个**分组维度 |
| `filter.dimensions` | array\<object\> | 否 | 筛选维度列表，支持 `IN`（包含）和 `NOT`（排除）两种 selectType |
| `topNum` | integer | 否 | 返回分组数量，范围 1～20，默认 20 |
| `zeroFilter` | boolean | 否 | 是否过滤金额为 0 的分组，默认 true |
| `regionId` | string | 否 | 地域 ID，如 `cn-beijing` |
| `locale` | string | 否 | 返回语言，默认 `en-US`，可选 `zh-CN` |

### GetBillingOverview 专有参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `billMonth` | string | 是 | 账单月份，格式 `YYYY-MM`，如 `2026-08` |

### GetBillingTrend 专有参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `granularity` | string | 是 | 查询粒度：`DAY`（按天）或 `MONTH`（按月） |
| `timePeriod.start` | string | 是 | 开始日期，格式 `YYYY-MM-DD` |
| `timePeriod.end` | string | 是 | 结束日期，格式 `YYYY-MM-DD` |

### 支持的分组/筛选维度

`groupBy[].code` 和 `filter.dimensions[].code` 均支持以下维度（建议统一大写）：

| 维度 Code | 含义 | 可传值示例 |
|-----------|------|-----------|
| `MAAS_TYPE` | MaaS 业务类型 | `inference`、`training`、`model_units`、`capacity_reserved` |
| `BASE_MODEL` | 基础模型 | `qwen-plus`、`qwen-max` 等实际模型名 |
| `API_KEY_ID` | API Key ID | 实际 API Key ID |
| `WORKSPACE_ID` | 业务空间 ID | 实际 Workspace ID |
| `FEE_TYPE` | 费用类型 | `billing`（账单费用）、`subscription`（订阅购买费用） |
| `CHARGE_TYPE` | 付费类型 | `postpaid`（后付费）、`prepaid`（预付费） |
| `BUSINESS_REGION` | 业务地域 | `cn-beijing`、`ap-southeast-1` 等 |
| `SERVICE_SITE` | 服务站点 | `asia-pacific-china`、`global`、`international` 等 |
| `ARTICLE_CODE` | 商品 Code | `sfm_inferenceglobal_public_intl` 等 |

所有维度的 `filter.dimensions[].values` 均可传 `DIMENSION_FILTER_NULL_VALUE`，用于匹配字段为 NULL 或空字符串的数据。

## 使用方式

### 查询月度账单概览

按业务类型分组，查看某月各业务的费用分布：

```http
GET /modelstudio/billing/overview?billMonth=2026-08&groupBy[0].code=MAAS_TYPE&locale=zh-CN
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

按天查看某月内各模型的费用变化：

```http
GET /modelstudio/billing/trend?granularity=DAY&timePeriod.start=2026-08-01&timePeriod.end=2026-08-31&groupBy[0].code=BASE_MODEL&locale=zh-CN
```

返回结构包含三层数据：
- **`costTotals`**：整个时间范围的费用合计（含 TopN 和"其他"）
- **`groupByTotal`**：各分组在整个周期内的费用小计
- **`resultByTime`**：按时间升序排列的逐期明细，每期包含 `periodDetails` 分组详情

> **注意**：GetBillingTrend 中超出 TopN 的分组合并为"其他"，其 key 值为 `DIMENSION_GROUP_OTHERS_VALUE`；而 GetBillingOverview 的空值分组 key 返回 `DIMENSION_FILTER_NULL_VALUE`，两者含义不同，解析时需注意区分。

### 组合筛选示例

查询特定模型在特定业务空间下的费用：

```json
{
  "groupBy": [{"code": "MAAS_TYPE"}],
  "filter": {
    "dimensions": [
      {"code": "BASE_MODEL", "values": ["qwen-max"], "selectType": "IN"},
      {"code": "WORKSPACE_ID", "values": ["ws-xxxxx"], "selectType": "IN"}
    ]
  }
}
```

## 限制和注意事项

1. **分组维度限制**：`groupBy` 必须且只能包含一个元素，不支持多维度交叉分组。如需多维分析，需多次调用并自行聚合。
2. **TopN 上限**：`topNum` 最大值为 20。GetBillingTrend 会将剩余分组合并为"其他"；GetBillingOverview 仅返回 TopN，不包含"其他"汇总。
3. **金额精度**：所有金额字段均为 string 类型，避免浮点精度问题，使用时建议以高精度数值库解析。
4. **币种差异**：返回的 `currency` 取决于账户配置，可能为 `CNY` 或 `USD`，跨账户对比时需先统一币种。
5. **零值过滤**：`zeroFilter` 默认为 true，会隐藏金额为 0 的分组。若需完整视图（如审计场景），应显式设为 false。
6. **时间格式**：GetBillingOverview 使用 `YYYY-MM`，GetBillingTrend 使用 `YYYY-MM-DD`，返回的 period 字段则为紧凑格式（`yyyyMMdd` / `yyyyMM`），注意格式转换。

## 来源文档

- [账单](../../raw/model-api-reference/billing-api.md) · [官网](https://help.aliyun.com/zh/model-studio/billing-api)
- [GetBillingOverview](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingoverview.md) · [官网](https://help.aliyun.com/zh/model-studio/api-modelstudio-2026-02-10-getbillingoverview)
- [GetBillingTrend](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingtrend.md) · [官网](https://help.aliyun.com/zh/model-studio/api-modelstudio-2026-02-10-getbillingtrend)


