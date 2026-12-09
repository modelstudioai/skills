# Token 计量与计费

Token 是百炼平台衡量模型输入与输出文本量的基本单位，也是按量付费场景下的核心计费依据。平台以「输入 Token / 输出 Token」分别定价（通常以元/百万 Token 或元/千 Token 报价），并在订阅制服务中把 Token 消耗折算为 Credits 统一扣减；理解 Token 的统计口径、折扣规则与查询方式，是成本估算和费用核对的前提。

## 一、Token 在不同场景中的角色

| 场景 | Token 的作用 | 计费口径 |
| --- | --- | --- |
| 模型调用（实时推理） | 直接计费对象 | 输入/输出分别计价，部分模型阶梯计价 |
| Batch 批量推理 | 直接计费对象 | 输入与输出单价均为实时推理的 **50%** |
| 上下文缓存 | 仅影响输入侧 | 显式缓存创建按标准输入价 **125%**，命中按 **10%** |
| 模型训练（调优） | 训练数据规模度量 | 按训练 Token × 循环次数 × 训练单价 |
| 模型部署 / 吞吐预留 | 不作为计费单位 | 按算力单元、模型单元或时长计费 |
| Token Plan（个人版/团队版） | 折算为 Credits | 套餐额度 + 用量包抵扣，不按元/Token 结算 |
| Coding Plan | 不直接计量 | 按**请求次数**限额（5 小时 / 周 / 月） |
| Agent 类服务 | 分项之一 | 运行时费 + 模型 Token 费 + 工具调用费独立核算 |
| RAG 知识库 | 模型调用部分 | 向量、Rerank、路由、问答模型各自按 Token 计费 |
| 全妙轻应用 | 多数应用的计费对象 | 输入+输出 Token 总量；部分应用按次或混合计费 |

> Batch 调用与上下文缓存**不能同时生效**。

### 阶梯计费的判定口径

阶梯单价取决于**单次请求的输入 Token 总量**，一旦落入某档，该请求的全部 Token 均按该档单价结算。例如模型分 `0 < Token ≤ 32K` 与 `32K < Token ≤ 128K` 两档，输入 100K Token 时全部按第二档计价——不是分段累加。长上下文场景需据此评估成本拐点。

### 多地域差异

同一模型在华北2（北京）、美国（弗吉尼亚）、新加坡、德国（法兰克福）价格不同；海外地域还区分「全球」与本地部署范围，本地部署通常更贵。新人免费额度**仅华北2（北京）**享有。

## 二、关键参数与字段

### API 响应中的用量字段

全妙轻应用系列 API（`quanmiaolightapp-2024-08-01`）通过 `ModelUsage` 结构返回单次调用用量：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `inputTokens` | long | 输入 Token 数 |
| `outputTokens` | long | 输出 Token 数 |
| `totalTokens` | long | 输入 + 输出之和 |

```json
{ "modelUsage": { "inputTokens": 951, "outputTokens": 13, "totalTokens": 964 } }
```

注意用 64 位整型接收，避免 32 位溢出；异常调用时字段可能为 0 或缺省，需做空值防御。该结构只反映**单次调用**，累计统计需自行聚合。微调任务的实际消耗以任务状态接口返回的 `usage` 字段为准。

### Managed Agents Usage API 的用量对象

`POST /usage/summary` 与 `POST /usage/trend` 返回的 `usage.total` 提供更细的 Token 拆分：

| 字段 | 含义 |
| --- | --- |
| `input_tokens` / `output_tokens` | 输入 / 输出 Token |
| `total_tokens` | 二者之和，任一项未知时为 null |
| `cache_read_tokens` | 命中缓存读取的输入 Token |
| `cache_creation_tokens` | 创建缓存消耗的输入 Token |
| `cache_hit_ratio` | 缓存命中率 |

支持 `workspace` / `agent` / `session` 三个维度（session 仅 summary 支持，且固定统计生命周期累计值）。时间参数须为带时区的 RFC 3339 秒级字符串，服务端按 UTC+8 对齐到完整时间段边界，实际区间见响应的 `query_range`。

### 影响 Token 消耗的思考模式参数

| 参数 | 作用 | 约束 |
| --- | --- | --- |
| `enable_thinking` | 开关思考 | 适用于混合思考模型 |
| `reasoning_effort` | 推理力度档位 | qwen4-max 不可与 `thinking_budget` 同时设置 |
| `thinking_budget` | 限制思维链长度 | 取值 1–262144；`auto` 模型不支持 |

思维链 Token 计入输出侧消耗，长 budget 会显著抬高单次成本，建议按任务复杂度分档设置。

## 三、成本优化手段

- **新人免费额度**：首次开通并实名后自动发放，通常每模型 100 万 Token，有效期 90 天。仅抵扣实时推理，不含 Batch、调优、部署；主账号与 RAM 子账号共享，不同模型（含快照版本）额度独立。可开启「免费额度用完即停」（返回 HTTP 403，错误码 `AllocationQuota.FreeTierOnly`），生产环境不建议开启。
- **AI 通用型节省计划**：月承诺 1,000 元起，购买 3/6/12/24 个月，A 类模型最低 6.8 折、B 类最低 5.3 折；C 类（DeepSeek、Kimi、GLM、MiniMax 等阿里直供版本）可抵扣但无折扣。抵扣模型调用、原生工具调用、上下文缓存、批量推理，**不含**调优/部署与规格费用。额度按动态月清零，不累积。
- **资源包**：一次性购买固定 Token 量，仅适用单个特定模型。
- **Batch + 缓存**：离线任务走 Batch 拿 5 折；高重复前缀的在线任务用上下文缓存降低输入成本。
- **RAG 降本**：Rerank 费用取决于**初步召回总切片数**（向量 TopK + 关键词 TopK，默认各 50），而非最终返回数量；关闭重排或下调 TopK（10–100）可直接减少 Token 消耗。挂载 N 个知识库时，Query 向量化与 Rerank 的 Token 按 ×N 计算。

## 四、用量查询与对账

| 途径 | 用途 | 要点 |
| --- | --- | --- |
| 控制台「模型用量」 | Token/张数/时长与费用核对 | 仅统计按 Token 后付费的调用，不含训练与吞吐单元；调用次数约 1 分钟可见，Token 与费用延迟约 10 分钟 |
| GetBillingOverview | 月度账单总览 | `GET /modelstudio/billing/overview`，`billMonth=YYYY-MM` |
| GetBillingTrend | 费用趋势 | `GET /modelstudio/billing/trend`，`granularity=DAY\|MONTH` |
| Managed Agents Usage API | Agent/Session 级 Token 明细 | 含缓存拆分指标 |
| 模型告警 | 成本突增预警 | 推荐为「模型调用总 Token 消耗」配置突增告警 |

账单 API 的 `groupBy` **必须且只能传一个**维度，常用 `BASE_MODEL`（按模型）、`API_KEY_ID`（按 Key）、`MAAS_TYPE`（`inference` / `training` / `model_units` / `capacity_reserved`）、`WORKSPACE_ID`。配合 `filter.dimensions`（`IN` / `NOT`）、`topNum`（1–20）、`zeroFilter` 可做精细化归因。

```http
GET /modelstudio/billing/trend?granularity=DAY&timePeriod.start=2026-08-01&timePeriod.end=2026-08-31&groupBy[0].code=BASE_MODEL&locale=zh-CN
```

> **监控与日志数据仅供参考，不作为计费依据**，对账请以费用中心账单为准。

## 五、常见陷阱

1. **计费体系隔离**：Token Plan 专属 Key（`sk-sp-`）、Coding Plan Key 与百炼通用 Key（`sk-`）及配套 Base URL 必须成对使用。误用通用地址调用套餐模型会走按量计费，**已产生费用无法事后用 Credits 抵扣或退款**。
2. **免费额度不跨项**：Agent 各服务的免费额度只抵扣指定计费项（如 Managed Agents 赠送 10 小时仅抵运行时费，RAG 720 小时仅抵标准

## 关联主题页

- [test 1](../guides/test-1.md)
- [token plan guide](../guides/token-plan-guide.md)
- [token plan personal](../guides/token-plan-personal.md)
- [coding plan guide](../guides/coding-plan-guide.md)
- [agent billing](../guides/agent-billing.md)
- [billing api](../api/billing-api.md)
- [managed agents api usage api](../api/managed-agents-api-usage-api.md)
- [model monitoring](../guides/model-monitoring.md)
- [agent development light application billing document](../guides/agent-development-light-application-billing-document.md)
- [agent development api quanmiaolightapp 2024 08 01 struct dir](../guides/agent-development-api-quanmiaolightapp-2024-08-01-struct-dir.md)


