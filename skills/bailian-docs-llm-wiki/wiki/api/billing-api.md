# billing api

百炼平台 Billing API 提供账单数据的查询能力，支持按月总览和按时间趋势两种维度获取费用信息。开发者可通过分组聚合与筛选条件，灵活分析模型调用、训练、订阅等不同业务类型的费用分布。当前包含 [GetBillingOverview](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingoverview.md) 和 [GetBillingTrend](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingtrend.md) 两个接口。

## 接口概览

| 接口 | 路径 | 用途 |
|------|------|------|
| GetBillingOverview | `GET /modelstudio/billing/overview` | 查询指定月份的账单总览，按维度分组返回 TopN 金额排名 |
| GetBillingTrend | `GET /modelstudio/billing/trend` | 查询指定时间范围的账单趋势，支持按天/月聚合 |

## 支持的分组与筛选维度

两个接口共享相同的维度体系，用于 `groupBy[].code` 和 `filter.dimensions[].code`：

| 维度 Code | 含义 | 可筛选值示例 |
|-----------|------|-------------|
| `MAAS_TYPE` | MaaS 业务类型 | `inference`、`training`、`model_units`、`capacity_reserved` |
| `BASE_MODEL` | 基础模型 | `qwen-plus`、`qwen-max` 等实际模型名 |
| `API_KEY_ID` | API Key ID | 账单中的原始值 |
| `WORKSPACE_ID` | 业务空间 ID | 账单中的原始值 |
| `FEE_TYPE` | 费用类型 | `billing`（账单费用）、`subscription`（订阅购买） |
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
| `filter` | object | 否 | 过滤条件，含 `dimensions` 数组，每项指定 `code`、`values`、`selectType`（`IN` / `NOT`） |
| `topNum` | integer | 否 | 返回分组数量，范围 1～20，默认 20 |
| `zeroFilter` | boolean | 否 | 是否过滤金额为 0 的分组，默认 `true` |
| `regionId` | string | 否 | 地域 ID，如 `cn-beijing` |
| `locale` | string | 否 | 返回语言，`en-US`（默认）或 `zh-CN` |

### GetBillingOverview 特有参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `billMonth` | string | 是 | 账单月份，格式 `YYYY-MM`，如 `2026-08` |

详见 [GetBillingOverview](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingoverview.md)。

### GetBillingTrend 特有参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `granularity` | string | 是 | 查询粒度：`DAY`（按天）或 `MONTH`（按月） |
| `timePeriod.start` | string | 是 | 开始日期，格式 `YYYY-MM-DD` |
| `timePeriod.end` | string | 是 | 结束日期，格式 `YYYY-MM-DD` |

详见 [GetBillingTrend](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingtrend.md)。

## 返回结构

### GetBillingOverview

返回 `data` 对象包含：
- **currency** — 币种（如 `USD`）
- **totalAmount / pretaxAmount / taxAmount** — 总金额、不含税金额、税费
- **groups[]** — 按金额降序排列的 TopN 分组，每项含 `key`、`name`、`articleCodes`、`amount`、`percentage`（占 TopN 合计的比例）

### GetBillingTrend

返回 `data` 对象包含：
- **costTotals** — 整个时间范围的费用合计（含 TopN 和"其他"）
- **groupByTotal[]** — 周期内各分组的费用合计
- **resultByTime[]** — 按时间升序的趋势列表，每项含 `period`（DAY 返回 `yyyyMMdd`，MONTH 返回 `yyyyMM`）、`total`（当期合计）、`periodDetails[]`（当期各分组明细及占比）

> **注意**：GetBillingTrend 中超出 TopN 的分组合并为"其他"，其 key 为 `DIMENSION_GROUP_OTHERS_VALUE`；而 GetBillingOverview 仅返回 TopN 分组，不包含"其他"汇总。两个接口在 `topNum` 溢出处理上行为不同，使用时需注意。

## 使用示例

**查询某月按业务类型的费用总览：**

```
GET /modelstudio/billing/overview?billMonth=2026-08&groupBy[0].code=MAAS_TYPE&locale=zh-CN
```

**查询某月按天的模型维度费用趋势：**

```
GET /modelstudio/billing/trend?granularity=DAY&timePeriod.start=2026-08-01&timePeriod.end=2026-08-31&groupBy[0].code=BASE_MODEL&filter.dimensions[0].code=MAAS_TYPE&filter.dimensions[0].values[0]=inference&filter.dimensions[0].selectType=IN
```

## 限制与注意事项

- `groupBy` 当前只支持传入**一个**分组维度，不支持多维度交叉分组。
- `topNum` 最大值为 20，无法获取更多分组。
- 维度 Code 建议统一使用大写（如 `MAAS_TYPE`），具体取值以实际账单数据为准。
- `locale` 默认为 `en-US`，中文场景需显式传入 `zh-CN`。
- 金额字段均为 string 类型，开发时注意精度处理，避免浮点误差。

## 来源文档

- [GetBillingOverview](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingoverview.md)
- [GetBillingTrend](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingtrend.md)


