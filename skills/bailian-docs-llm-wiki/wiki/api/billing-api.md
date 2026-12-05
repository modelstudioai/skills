# billing api

百炼平台提供账单查询 API，支持按月查看费用概览和按天/月查看费用趋势。开发者可通过维度分组与筛选，获取模型调用、训练、容量预留等业务类型的费用明细，用于成本分析和用量监控。当前 API 版本为 `2026-02-10`，包含 [GetBillingOverview](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingoverview.md) 和 [GetBillingTrend](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingtrend.md) 两个接口。

## 接口列表

| 接口 | 路径 | 用途 |
|------|------|------|
| GetBillingOverview | `GET /modelstudio/billing/overview` | 查询指定月份的账单总览，按维度聚合 TopN 分组 |
| GetBillingTrend | `GET /modelstudio/billing/trend` | 查询时间范围内的费用趋势，支持按天或按月粒度 |

完整接口目录见 [账单](../../raw/model-api-reference/billing-api.md)。

## 支持的分组与筛选维度

两个接口共享相同的维度体系，`groupBy[].code` 和 `filter.dimensions[].code` 均支持以下值（建议统一大写）：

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

## 关键参数

### 公共参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `groupBy` | array\<object\> | 是 | 分组条件，**必须且只能传入一个维度** |
| `filter` | object | 否 | 过滤条件，`selectType` 取值 `IN` 或 `NOT` |
| `topNum` | integer | 否 | 返回分组数量，范围 1～20，默认 20 |
| `zeroFilter` | boolean | 否 | 是否过滤金额为 0 的分组，默认 `true` |
| `regionId` | string | 否 | 地域 ID，如 `cn-beijing` |
| `locale` | string | 否 | 返回语言，默认 `en-US`，可选 `zh-CN` |

### GetBillingOverview 特有参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `billMonth` | string | 是 | 账单月份，格式 `YYYY-MM` |

### GetBillingTrend 特有参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `granularity` | string | 是 | 查询粒度：`DAY`（按天）或 `MONTH`（按月） |
| `timePeriod.start` | string | 是 | 开始日期，格式 `YYYY-MM-DD` |
| `timePeriod.end` | string | 是 | 结束日期，格式 `YYYY-MM-DD` |

## 使用方式

### 查询月度账单概览

```http
GET /modelstudio/billing/overview?billMonth=2026-08&groupBy[0].code=MAAS_TYPE&locale=zh-CN
```

返回结构核心字段：

- `data.totalAmount` — 金额合计
- `data.pretaxAmount` — 不含税金额
- `data.taxAmount` — 税费
- `data.currency` — 币种
- `data.groups[]` — 按金额降序的 TopN 分组，每项含 `key`、`name`、`amount`、`percentage`、`articleCodes`

详细返回参数参见 [GetBillingOverview](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingoverview.md)。

### 查询费用趋势

```http
GET /modelstudio/billing/trend?granularity=DAY&timePeriod.start=2026-08-01&timePeriod.end=2026-08-31&groupBy[0].code=BASE_MODEL&topNum=5
```

返回结构核心字段：

- `data.costTotals` — 整个时间范围的费用合计（含 TopN 和"其他"）
- `data.groupByTotal[]` — 各分组的周期总金额
- `data.resultByTime[]` — 按时间升序的趋势列表，每项含 `period`（DAY 返回 `yyyyMMdd`，MONTH 返回 `yyyyMM`）、`total`、`periodDetails[]`

TopN 以外的数据在 `periodDetails` 中使用 `DIMENSION_GROUP_OTHERS_VALUE` 作为 key。详细返回参数参见 [GetBillingTrend](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingtrend.md)。

## 限制和注意事项

- **分组维度限制**：`groupBy` 数组必须且只能包含一个元素，不支持多维度交叉分组。
- **TopN 上限**：`topNum` 最大值为 20；GetBillingTrend 中超出 TopN 的分组合并为"其他"。
- **零值过滤**：`zeroFilter` 默认为 `true`，如需查看零费用分组需显式设为 `false`。
- **金额类型**：所有金额字段均为 `string` 类型，使用时需注意精度处理。
- **币种差异**：GetBillingOverview 示例返回 `USD`，GetBillingTrend 示例返回 `CNY`，实际币种取决于账户和地域配置。

> **注意**：两个接口的示例中币种不一致（Overview 为 USD，Trend 为 CNY），这并非接口行为差异，而是示例数据不同。实际返回币种由账户结算设置决定，开发时应以 `currency` 字段为准。

## 来源文档

- [账单](../../raw/model-api-reference/billing-api.md) · [官网](https://help.aliyun.com/zh/model-studio/billing-api)
- [GetBillingOverview](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingoverview.md) · [官网](https://help.aliyun.com/zh/model-studio/api-modelstudio-2026-02-10-getbillingoverview)
- [GetBillingTrend](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingtrend.md) · [官网](https://help.aliyun.com/zh/model-studio/api-modelstudio-2026-02-10-getbillingtrend)



