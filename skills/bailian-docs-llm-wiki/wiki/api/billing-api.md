# billing api

百炼平台提供账单查询 API，支持按月查询费用概览和按时间范围查询费用趋势。两个接口均支持多维度分组聚合与筛选，适用于费用分析、成本归因等场景。API 版本为 `2026-02-10`。

## 接口列表

| 接口 | 路径 | 用途 |
|------|------|------|
| [GetBillingOverview](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingoverview.md) | `GET /modelstudio/billing/overview` | 查询指定月份的账单总览，按维度分组返回 TopN 费用排名 |
| [GetBillingTrend](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingtrend.md) | `GET /modelstudio/billing/trend` | 查询指定时间范围内的费用趋势，支持按天/按月聚合 |

完整接口目录见 [账单](../../raw/model-api-reference/billing-api.md)。

## 支持的分组与筛选维度

两个接口共享相同的维度体系，用于 `groupBy[].code` 和 `filter.dimensions[].code`：

| 维度 Code | 含义 | 可传值示例 |
|-----------|------|-----------|
| `MAAS_TYPE` | MaaS 业务类型 | `inference`（模型调用）、`training`（模型训练）、`model_units`（模型单元）、`capacity_reserved`（容量预留） |
| `BASE_MODEL` | 基础模型 | `qwen-plus`、`qwen-max` 等账单中的原始值 |
| `API_KEY_ID` | API Key ID | 账单数据中的原始值 |
| `WORKSPACE_ID` | 业务空间 ID | 账单数据中的原始值 |
| `FEE_TYPE` | 费用类型 | `billing`（账单费用）、`subscription`（订阅购买费用） |
| `CHARGE_TYPE` | 付费类型 | `postpaid`（后付费）、`prepaid`（预付费） |
| `BUSINESS_REGION` | 业务地域 | `cn-beijing`、`ap-southeast-1` 等 |
| `SERVICE_SITE` | 服务站点 | `asia-pacific-china`、`global`、`international` 等 |
| `ARTICLE_CODE` | 商品 Code | `sfm_inferenceglobal_public_intl` 等 |

所有维度的 `filter.dimensions[].values` 均可传 `DIMENSION_FILTER_NULL_VALUE`，匹配字段为 NULL 或空字符串的数据。

## 关键参数

### GetBillingOverview 专有参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `billMonth` | string | 是 | 账单月份，格式 `YYYY-MM` |

### GetBillingTrend 专有参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `granularity` | string | 是 | 聚合粒度：`DAY`（按天）或 `MONTH`（按月） |
| `timePeriod.start` | string | 是 | 开始日期，格式 `YYYY-MM-DD` |
| `timePeriod.end` | string | 是 | 结束日期，格式 `YYYY-MM-DD` |

### 公共参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `groupBy` | array\<object\> | 是 | 分组条件，**必须且只能包含一个元素** |
| `filter.dimensions` | array\<object\> | 否 | 筛选条件列表，每项含 `code`、`values`、`selectType`（`IN` 或 `NOT`） |
| `topNum` | integer | 否 | 返回分组数量，范围 1～20，默认 20 |
| `zeroFilter` | boolean | 否 | 是否过滤金额为 0 的分组，默认 `true` |
| `regionId` | string | 否 | 地域 ID，如 `cn-beijing` |
| `locale` | string | 否 | 返回语言，`en-US`（默认）或 `zh-CN` |

## 使用方式

### 查询月度费用概览

按业务类型查看某月费用分布：

```http
GET /modelstudio/billing/overview?billMonth=2026-08&groupBy[0].code=MAAS_TYPE&locale=zh-CN
```

返回结构核心字段：

- `data.totalAmount` — 含税总金额
- `data.pretaxAmount` — 不含税金额
- `data.taxAmount` — 税费
- `data.currency` — 币种
- `data.groups[]` — 按金额降序的 TopN 分组，每组含 `key`、`name`、`amount`、`percentage`

### 查询费用趋势

按天查看某月各模型的费用走势：

```http
GET /modelstudio/billing/trend?granularity=DAY&timePeriod.start=2026-08-01&timePeriod.end=2026-08-31&groupBy[0].code=BASE_MODEL&locale=zh-CN
```

返回结构核心字段：

- `data.costTotals` — 整个时间范围的费用合计（含 TopN 和"其他"）
- `data.groupByTotal[]` — 各分组的周期内费用合计
- `data.resultByTime[]` — 按时间升序的趋势列表，每个周期含 `period`（DAY 返回 `yyyyMMdd`，MONTH 返回 `yyyyMM`）、`total` 和 `periodDetails[]`

### 组合筛选示例

仅查看 `qwen-max` 模型的后付费调用费用：

```json
{
  "groupBy": [{"code": "BASE_MODEL"}],
  "filter": {
    "dimensions": [
      {"code": "MAAS_TYPE", "values": ["inference"], "selectType": "IN"},
      {"code": "CHARGE_TYPE", "values": ["postpaid"], "selectType": "IN"},
      {"code": "BASE_MODEL", "values": ["qwen-max"], "selectType": "IN"}
    ]
  }
}
```

## 限制和注意事项

- **分组数量限制**：`groupBy` 数组必须且只能传入一个维度，不支持多维交叉分组。
- **TopN 上限**：`topNum` 最大值为 20。在 [GetBillingTrend](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingtrend.md) 中，超出 TopN 的分组合并为"其他"（`key` 为 `DIMENSION_GROUP_OTHERS_VALUE`）；而 [GetBillingOverview](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingoverview.md) 的文档未明确说明是否存在"其他"合并逻辑，使用时需注意验证。
- **金额精度**：所有金额字段均为 `string` 类型，避免浮点精度问题，解析时请使用高精度数值库。
- **百分比基数差异**：Overview 的 `percentage` 是分组金额占 **TopN 合计**的比例；Trend 的 `percentage` 是分组金额占**当前周期总金额**的比例，两者计算口径不同。
- **默认语言**：`locale` 默认为 `en-US`，中文环境请显式传入 `zh-CN`。
- **零值过滤**：`zeroFilter` 默认为 `true`，如需查看零费用的分组需显式设为 `false`。

## 来源文档

- [账单](../../raw/model-api-reference/billing-api.md) · [官网](https://help.aliyun.com/zh/model-studio/billing-api)
- [GetBillingOverview](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingoverview.md) · [官网](https://help.aliyun.com/zh/model-studio/api-modelstudio-2026-02-10-getbillingoverview)
- [GetBillingTrend](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingtrend.md) · [官网](https://help.aliyun.com/zh/model-studio/api-modelstudio-2026-02-10-getbillingtrend)


