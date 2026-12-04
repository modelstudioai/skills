# billing api

百炼平台提供账单查询 API，支持按月查看费用概览和按天/月查看费用趋势。开发者可通过这两个接口实现费用监控、成本分析和自动化报表等场景。API 版本为 `2026-02-10`，均使用 HTTP GET 方法调用。

## 接口列表

| 接口 | 路径 | 用途 |
|------|------|------|
| [GetBillingOverview](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingoverview.md) | `GET /modelstudio/billing/overview` | 查询指定月份的账单总览，按维度分组聚合 |
| [GetBillingTrend](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingtrend.md) | `GET /modelstudio/billing/trend` | 查询指定时间范围内的账单趋势，支持按天或按月聚合 |

完整接口目录见 [账单](../../raw/model-api-reference/billing-api.md)。

## 支持的分组与筛选维度

两个接口共享相同的维度体系，用于 `groupBy[].code` 和 `filter.dimensions[].code`：

| 维度 Code | 含义 | 可传值示例 |
|-----------|------|-----------|
| `MAAS_TYPE` | MaaS 业务类型 | `inference`、`training`、`model_units`、`capacity_reserved` |
| `BASE_MODEL` | 基础模型 | `qwen-plus`、`qwen-max` 等实际模型名 |
| `API_KEY_ID` | API Key ID | 账单中的原始值 |
| `WORKSPACE_ID` | 业务空间 ID | 账单中的原始值 |
| `FEE_TYPE` | 费用类型 | `billing`（账单费用）、`subscription`（订阅购买费用） |
| `CHARGE_TYPE` | 付费类型 | `postpaid`（后付费）、`prepaid`（预付费） |
| `BUSINESS_REGION` | 业务地域 | `cn-beijing`、`ap-southeast-1` 等 |
| `SERVICE_SITE` | 服务站点 | `asia-pacific-china`、`global`、`international` 等 |
| `ARTICLE_CODE` | 商品 Code | `sfm_inferenceglobal_public_intl` 等 |

所有维度的 `filter.dimensions[].values` 均可传 `DIMENSION_FILTER_NULL_VALUE`，匹配字段为 NULL 或空字符串的数据。

## 关键参数说明

### GetBillingOverview 专有参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `billMonth` | string | 是 | 账单月份，格式 `YYYY-MM` |

### GetBillingTrend 专有参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `granularity` | string | 是 | 查询粒度：`DAY` 或 `MONTH` |
| `timePeriod.start` | string | 是 | 开始日期，格式 `YYYY-MM-DD` |
| `timePeriod.end` | string | 是 | 结束日期，格式 `YYYY-MM-DD` |

### 公共参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `groupBy` | array\<object\> | 是 | 分组条件，**必须且只能包含一个元素** |
| `filter` | object | 否 | 过滤条件，含 `dimensions` 数组 |
| `filter.dimensions[].selectType` | string | 否 | 筛选类型：`IN`（包含）或 `NOT`（排除） |
| `topNum` | integer | 否 | 返回分组数量，范围 1～20，默认 20 |
| `zeroFilter` | boolean | 否 | 是否过滤金额为 0 的分组，默认 `true` |
| `regionId` | string | 否 | 地域 ID |
| `locale` | string | 否 | 返回语言，默认 `en-US`，可选 `zh-CN` |

## 返回结构差异

**GetBillingOverview** 返回单月汇总数据：
- `data.totalAmount` / `pretaxAmount` / `taxAmount`：总金额、不含税金额、税费
- `data.groups[]`：按金额降序排列的 TopN 分组，每组含 `key`、`name`、`amount`、`percentage`、`articleCodes`

**GetBillingTrend** 返回时间序列数据：
- `data.costTotals`：整个时间范围的费用合计
- `data.groupByTotal[]`：周期内各分组的费用合计
- `data.resultByTime[]`：按时间升序的趋势列表，每个周期含 `period`（DAY 返回 `yyyyMMdd`，MONTH 返回 `yyyyMM`）、`total` 和 `periodDetails[]`

> **注意**：GetBillingTrend 中超出 TopN 的分组合并为"其他"，其 key 值为 `DIMENSION_GROUP_OTHERS_VALUE`；而 GetBillingOverview 文档未明确说明超出 TopN 的处理方式，使用时需注意两者行为可能不同。

## 使用示例

### 查询某月按业务类型的费用概览

```http
GET /modelstudio/billing/overview?billMonth=2026-08&groupBy[0].code=MAAS_TYPE&locale=zh-CN
```

### 查询某月按天的模型维度费用趋势

```http
GET /modelstudio/billing/trend?granularity=DAY&timePeriod.start=2026-08-01&timePeriod.end=2026-08-31&groupBy[0].code=BASE_MODEL&filter.dimensions[0].code=MAAS_TYPE&filter.dimensions[0].values[0]=inference&filter.dimensions[0].selectType=IN&topNum=5&locale=zh-CN
```

## 限制和注意事项

1. **分组数量限制**：`groupBy` 数组必须且只能传入一个维度，不支持多维度交叉分组。
2. **TopN 上限**：`topNum` 最大值为 20，无法一次获取全部分组明细。如需完整数据，需结合 `filter` 分批查询。
3. **零值过滤**：`zeroFilter` 默认为 `true`，金额为 0 的分组不会返回。如需查看零消费记录，需显式设为 `false`。
4. **币种差异**：返回的 `currency` 字段取决于账户实际结算币种（如 USD、CNY），不要硬编码币种假设。
5. **维度值大小写**：维度 Code 建议统一使用大写（如 `MAAS_TYPE`），但维度 values 需使用账单数据中的原始值（如 `qwen-plus`）。

## 来源文档

- [账单](../../raw/model-api-reference/billing-api.md) · [官网](https://help.aliyun.com/zh/model-studio/billing-api)
- [GetBillingOverview](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingoverview.md) · [官网](https://help.aliyun.com/zh/model-studio/api-modelstudio-2026-02-10-getbillingoverview)
- [GetBillingTrend](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingtrend.md) · [官网](https://help.aliyun.com/zh/model-studio/api-modelstudio-2026-02-10-getbillingtrend)



