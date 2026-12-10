# billing api

百炼平台账单 API 提供对账户费用的程序化查询能力，支持按月概览和按天/月趋势两种维度。开发者可通过该 API 将费用数据集成到自有监控、成本分析或财务系统中，实现自动化的用量与账单管理。

## 支持的接口

根据 [账单](../../raw/model-api-reference/billing-api.md) 文档，当前提供两个接口：

| 接口 | 路径 | 用途 |
|------|------|------|
| GetBillingOverview | `GET /modelstudio/billing/overview` | 查询指定月份的账单总览，按维度分组聚合 |
| GetBillingTrend | `GET /modelstudio/billing/trend` | 查询指定时间范围内的账单趋势，支持按天或按月聚合 |

两个接口共享相同的分组维度和筛选体系，区别在于时间粒度和返回结构。

## 关键参数

### 公共参数

以下参数在两个接口中通用（详见 [GetBillingOverview](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingoverview.md) 和 [GetBillingTrend](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingtrend.md)）：

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `groupBy` | array\<object\> | 是 | 分组条件，**必须且只能包含一个元素** |
| `groupBy.code` | string | 是 | 维度 Code，见下方维度表 |
| `filter.dimensions` | array\<object\> | 否 | 筛选维度列表 |
| `filter.dimensions.code` | string | 否 | 筛选维度 Code |
| `filter.dimensions.values` | array\<string\> | 否 | 筛选值列表 |
| `filter.dimensions.selectType` | string | 否 | `IN`（包含）或 `NOT`（排除） |
| `topNum` | integer | 否 | 返回分组数量，1～20，默认 20，其余合并为"其他" |
| `zeroFilter` | boolean | 否 | 是否过滤金额为 0 的分组，默认 `true` |
| `regionId` | string | 否 | 地域 ID，如 `cn-beijing` |
| `locale` | string | 否 | 返回语言，`en-US`（默认）或 `zh-CN` |

### 接口特有参数

**GetBillingOverview：**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `billMonth` | string | 是 | 账单月份，格式 `YYYY-MM`，如 `2026-08` |

**GetBillingTrend：**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `granularity` | string | 是 | 查询粒度：`DAY`（按天）或 `MONTH`（按月） |
| `timePeriod.start` | string | 是 | 开始时间，格式 `YYYY-MM-DD` |
| `timePeriod.end` | string | 是 | 结束时间，格式 `YYYY-MM-DD` |

### 支持的分组/筛选维度

`groupBy[].code` 和 `filter.dimensions[].code` 均支持以下值（建议统一大写）：

| 维度 Code | 含义 | values 可传值示例 |
|-----------|------|-------------------|
| `MAAS_TYPE` | MaaS 业务类型 | `inference`、`training`、`model_units`、`capacity_reserved` |
| `BASE_MODEL` | 基础模型 | 模型原始值，如 `qwen-plus`、`qwen-max` |
| `API_KEY_ID` | API Key ID | 账单中的 API Key ID 原始值 |
| `WORKSPACE_ID` | 业务空间 ID | 账单中的 Workspace ID 原始值 |
| `FEE_TYPE` | 费用类型 | `billing`（账单费用）、`subscription`（订阅购买费用） |
| `CHARGE_TYPE` | 付费类型 | `postpaid`（后付费）、`prepaid`（预付费） |
| `BUSINESS_REGION` | 业务地域 | `cn-beijing`、`ap-southeast-1` 等 |
| `SERVICE_SITE` | 服务站点 | `asia-pacific-china`、`global`、`international` 等 |
| `ARTICLE_CODE` | 商品 Code | `sfm_inferenceglobal_public_intl` 等 |

所有维度的 `values` 均可传 `DIMENSION_FILTER_NULL_VALUE`，匹配字段为 NULL 或空字符串的数据。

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
- `data.groups[]` — 按金额降序排列的 TopN 分组，每项含 `key`、`name`、`amount`、`percentage`、`articleCodes`

### 查询账单趋势

```http
GET /modelstudio/billing/trend?granularity=DAY&timePeriod.start=2026-08-01&timePeriod.end=2026-08-31&groupBy[0].code=BASE_MODEL&filter.dimensions[0].code=MAAS_TYPE&filter.dimensions[0].values[0]=inference&filter.dimensions[0].selectType=IN
```

返回结构核心字段：

- `data.costTotals` — 整个时间范围的费用合计（含 TopN 和"其他"）
- `data.groupByTotal[]` — 各分组的周期内费用合计
- `data.resultByTime[]` — 按时间升序的趋势列表，每项含：
  - `period` — 统计周期（DAY 返回 `yyyyMMdd`，MONTH 返回 `yyyyMM`）
  - `total` — 当前周期费用合计
  - `periodDetails[]` — 当前周期的分组明细，含 `percentage`（占比）

> **注意**：GetBillingTrend 中 TopN 以外的分组在 `periodDetails` 中使用特殊 key `DIMENSION_GROUP_OTHERS_VALUE` 标识；而 GetBillingOverview 中空值分组使用 `DIMENSION_FILTER_NULL_VALUE` 标识。两者含义不同，解析时需注意区分。

## 限制和注意事项

1. **分组数量限制**：`groupBy` 数组必须且只能包含一个元素，不支持多维度交叉分组。
2. **TopN 上限**：`topNum` 最大值为 20，超出部分自动合并为"其他"分组。
3. **金额类型**：所有金额字段均为 `string` 类型返回，客户端需自行转换为数值进行计算。
4. **时间格式差异**：Overview 接口使用 `YYYY-MM`，Trend 接口使用 `YYYY-MM-DD`，不可混用。
5. **默认语言**：`locale` 默认为 `en-US`，如需中文展示名称请显式传入 `zh-CN`。
6. **零值过滤**：`zeroFilter` 默认为 `true`，若需查看零费用分组（如免费额度使用情况），需显式设为 `false`。

## 来源文档

- [账单](../../raw/model-api-reference/billing-api.md) · [官网](https://help.aliyun.com/zh/model-studio/billing-api)
- [GetBillingTrend](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingtrend.md) · [官网](https://help.aliyun.com/zh/model-studio/api-modelstudio-2026-02-10-getbillingtrend)
- [GetBillingOverview](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingoverview.md) · [官网](https://help.aliyun.com/zh/model-studio/api-modelstudio-2026-02-10-getbillingoverview)


