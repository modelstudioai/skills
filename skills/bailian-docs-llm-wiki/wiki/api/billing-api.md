# billing api

Billing API 提供账单数据查询能力，支持按月获取费用总览（`GetBillingOverview`）和按时间趋势分析（`GetBillingTrend`），适用于成本监控、分账统计与资源使用审计等场景。所有接口均基于 HTTPS 的 RESTful 设计，需通过阿里云统一认证鉴权。返回数据为 JSON 格式，金额字段均为字符串类型以避免浮点精度问题。

## 支持的模型/功能

Billing API 当前提供两个核心接口：

- `GetBillingOverview`：查询**单个月份**的账单总览，返回按指定维度聚合后的 TopN 分组及金额占比。适用于快速掌握某月费用结构，例如按 `MAAS_TYPE` 查看推理/训练费用分布。详见 [GetBillingOverview](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingoverview.md)。
- `GetBillingTrend`：查询**连续时间段内**（按天或按月粒度）的费用趋势，返回周期性明细（`resultByTime`）与分组汇总（`groupByTotal`）。适用于监控费用波动、识别异常增长。详见 [GetBillingTrend](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingtrend.md)。

两个接口支持的维度 Code 完全一致，包括 `MAAS_TYPE`、`BASE_MODEL`、`API_KEY_ID`、`WORKSPACE_ID` 等共 9 类（见下文“关键参数”说明），且均支持 `DIMENSION_FILTER_NULL_VALUE` 特殊值匹配空字段。

> **注意**：文档 1 和文档 2 中对 `filter.dimensions[].selectType` 的取值描述完全一致（仅支持 `IN`/`NOT`），但文档 2 的示例中 `filter.dimensions.values` 使用了 `["qwen-max"]`，而文档 1 同位置示例为 `["qwen-max"]` —— 实际值应以账单系统中实际记录的模型标识为准；建议通过 `GetBillingOverview` 先查询可用 `BASE_MODEL` 值，再用于 `GetBillingTrend` 过滤，避免因大小写或命名变更导致筛选失效。

## 关键参数

### 公共参数（两接口均支持）
| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| `groupBy` | `array<object>` | 是 | 分组条件数组，**必须且仅允许 1 个元素**。`groupBy[0].code` 指定维度，如 `"MAAS_TYPE"`。详见 [GetBillingOverview](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingoverview.md) 补充说明中的维度 Code 表。 |
| `filter` | `object` | 否 | 维度过滤对象，结构为 `{ "dimensions": [{ "code": "...", "values": [...], "selectType": "IN" }] }`。`selectType` 仅支持 `"IN"`（包含）或 `"NOT"`（排除）。 |
| `topNum` | `integer` | 否 | 返回分组数量，范围 `1–20`，默认 `20`。超出部分在 `GetBillingTrend` 中合并为 `"其他"`，`GetBillingOverview` 中直接截断。 |
| `zeroFilter` | `boolean` | 否 | 是否过滤金额为 `0` 的分组，默认 `true`。设为 `false` 可保留零费用分组（如未调用但已分配的容量预留）。 |
| `regionId` | `string` | 否 | 地域 ID，如 `"cn-beijing"`，用于限定账单归属地域。 |
| `locale` | `string` | 否 | 返回语言，`"zh-CN"`（中文）或 `"en-US"`（英文），影响 `name` 字段展示。 |

### 接口特有参数
| 接口 | 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|------|
| `GetBillingOverview` | `billMonth` | `string` | 是 | 账单月份，格式 `YYYY-MM`（如 `"2026-08"`），**不支持跨月查询**。 |
| `GetBillingTrend` | `granularity` | `string` | 是 | 时间粒度：`"DAY"` 或 `"MONTH"`。 |
| `GetBillingTrend` | `timePeriod` | `object` | 是 | 时间范围对象：`{ "start": "YYYY-MM-DD", "end": "YYYY-MM-DD" }`。`start` 与 `end` 均包含在查询范围内。 |

## 使用方式

1. **构造请求 URL**  
   - `GetBillingOverview`: `GET https://<endpoint>/modelstudio/billing/overview`  
   - `GetBillingTrend`: `GET https://<endpoint>/modelstudio/billing/trend`  

2. **设置请求头**  
   必须包含标准阿里云鉴权头（`x-acs-signature-nonce`, `x-acs-signature-method`, `x-acs-signature-version`, `x-acs-access-key-id`, `x-acs-signature` 等），具体参见阿里云通用签名文档。

3. **传递查询参数**  
   所有参数均作为 query string 传递（非 body）。例如：  
   ```text
   ?billMonth=2026-08&groupBy[0].code=MAAS_TYPE&filter.dimensions[0].code=BASE_MODEL&filter.dimensions[0].values=qwen-plus&filter.dimensions[0].selectType=IN&locale=zh-CN
   ```

4. **解析响应**  
   - 成功时 `success: true`，费用金额字段（如 `amount`, `pretaxAmount`）均为**字符串格式的数字**（含两位小数），需转换为数值后参与计算。  
   - `GetBillingOverview` 的分组结果位于 `data.groups`，按金额降序排列；`GetBillingTrend` 的周期明细位于 `data.resultByTime`（按时间升序），分组汇总位于 `data.groupByTotal`。

## 限制和注意事项

- **时间范围限制**：`GetBillingTrend` 的 `timePeriod.end` 不能晚于当前日期；`timePeriod.start` 到 `end` 的跨度最大为 **366 天**（按年）或 **92 天**（按天粒度），超出将返回 `400` 错误。
- **维度一致性**：`groupBy.code` 与 `filter.dimensions[].code` 必须属于同一维度集合，且 `filter.dimensions[].values` 中的值必须与账单原始数据严格匹配（区分大小写、不可缩写）。例如 `BASE_MODEL` 过滤 `"qwen-plus"` 有效，但 `"qwen"` 无效。
- **空值处理**：当 `filter.dimensions[].values` 包含 `"DIMENSION_FILTER_NULL_VALUE"` 时，匹配该维度值为空或 `NULL` 的账单项；此行为在两接口中一致，详见 [GetBillingTrend](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingtrend.md) 补充说明。
- **货币单位**：返回的 `currency` 字段表示该账单项的计费币种（如 `"CNY"`、`"USD"`），**同一响应中不同分组可能币种不同**（例如国际站混合计费），聚合计算前需统一换算。
- **性能提示**：高频调用建议缓存 `groupBy` 和 `filter.dimensions[].code` 的合法值列表，避免每次请求都依赖 `GetBillingOverview` 探查。

## 来源文档

- [GetBillingOverview](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingoverview.md)
- [GetBillingTrend](../../raw/model-api-reference/billing-api/api-modelstudio-2026-02-10-getbillingtrend.md)


