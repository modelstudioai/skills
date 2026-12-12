# Token 计量与用量统计

Token 是百炼平台度量模型输入与输出规模的基本单位，平台的计费、限流、容量折算、免费额度扣减均以 Token 数为基础；用量统计则是把单次调用返回的 Token 数按模型、API Key、业务空间、Agent、Session 等维度聚合，用于成本核对、容量规划与运维观测。需要注意：**Token 数不等于费用**，也不同于 Token Plan 的 Credits、Agent 运行时的「小时/次/页」等非 Token 计量口径。

## 计量口径

| 口径 | 规则 |
| --- | --- |
| 输入 / 输出分别计价 | 实时推理按输入 Token、输出 Token 各自单价结算 |
| 思维链计入输出 | 思考模式下，输出 Token = 思维链 + 回答，按输出单价计费 |
| 阶梯计费 | 单价由**单次请求的输入 Token 总量**决定，命中区间后该请求**全部 Token**按该档单价结算（K = 1,000，M = 1,000,000） |
| 上下文缓存 | 显式缓存创建按标准输入单价 125%、命中按 10% 计费；缓存折扣仅作用于输入 Token，价格表输入单价不含缓存价 |
| 批量推理（Batch） | 输入、输出单价均为实时推理的 50%；**与缓存折扣互斥** |
| 非文本能力 | 图像按张、视频/语音按秒、文档解析按页，不折算为 Token |
| 地域差异 | 同一模型在不同服务部署范围（全球/国际/美国等）单价不同 |

## 在不同场景中的使用

### 1. 模型调用计费与成本优化
按量后付费以 Token 用量结算，免费额度（通常每模型 100 万 Token、90 天有效）、资源包（单模型固定 Token 量）、AI 通用型节省计划均按 Token 用量自动抵扣。优化 Token 消耗的常见手段：控制上下文长度以避开高阶梯、复用上下文缓存、离线任务改用 Batch。

### 2. 模型训练与部署
训练按**训练 Token** 计费，最小计费单位 1 token：

- 文本模型：`(训练数据 Token + 混合训练数据 Token) × 循环次数 × 单价`
- 万相图像：`训练 Token ≈ max_steps × L_step`，`L_step` 由 `generation_type`、`max_token_length` 查表（12,800 / 23,220 / 32,000）
- 千问图像：`n_epochs × N × (max_pixels / 1024) × GPU系数`，`batch_size` 不参与计费
- 视频模型：`Σ视频计费时长 × (max_pixels / 1024) × n_epochs`

调优后模型需部署才能调用，部署可选按 Token 后付费（不用不计费）、按算力/模型单元、按预置吞吐单元。

### 3. 吞吐预留：Token 速率作为容量单位
吞吐预留（PTU）用 **kTPM** 计量，`1 kTPM = 1,000 Tokens/分钟`，输入起步 200 kTPM（步长 10）、输出起步 20 kTPM（步长 1）。扣减额度时长输入按阶梯系数、缓存命中按折算系数换算，缓存只影响输入 kTPM。例如 qwen3.7-flash 输入 50K 无缓存：`32K×1 + 18K×3 = 86 kTPM`；前 30K 命中缓存（系数 0.2）则为 `6 + 2 + 54 = 62 kTPM`。Prime 模式、独占 DTU/MU 等方案同样以 Token 或 TPM×时长为计费基础。

### 4. Token Plan：以 Credits 计量
Token Plan 是订阅制服务，统一以 **Credits** 抵扣，使用 `sk-sp-` 开头的专属 API Key 与专用 Base URL，与按量计费体系（免费额度、资源包、节省计划、余额）完全独立，额度用尽即阻断调用，不会自动转按量。模型内置工具（联网搜索、代码解释器等）按 Credits 抵扣；Harness 权益独立计量、不占 Credits。个人版与团队版额度不共享，团队版提供成员用量分析。

### 5. Agent 应用：Token 只是其中一项
一次 Agent 调用的总费用 = 运行时 + 模型 Token + 工具/MCP + 知识库 + 记忆 + 解析 + 安全防护等。Managed Agents 的模型调用费按模型公开按量标准计 Token，与 0.5 元/小时的运行时费相互独立；Flow Agent 编排本身不收费，费用来自实际调用的模型 Token 与计费节点（智能模式 AUTO 按统一刊例价计费，与实际路由模型无关）。各服务免费额度只抵扣指定计费项，不跨项通用。

### 6. 从响应中读取单次用量
全妙轻应用系列 `2024-08-01` 版本定义了公共结构 `ModelUsage`：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `inputTokens` | long | 输入 Token 数 |
| `outputTokens` | long | 输出 Token 数 |
| `totalTokens` | long | 总 Token 数（= 输入 + 输出） |

```json
{ "usage": { "inputTokens": 951, "outputTokens": 13, "totalTokens": 964 } }
```

要点：用 64 位整型接收避免溢出；JSON 键名由具体接口决定（常见 `usage` / `modelUsage`）；结构不含单价与缓存命中字段，不能直接换算费用；流式、缓存命中或失败场景下字段可能缺省，且流式返回是增量还是累计文档未定义，接入前需实测验证，避免重复计数。

```python
usage = resp.get("usage") or {}
total = int(usage.get("totalTokens") or 0)
```

### 7. 用量查询 API

**Managed Agents Usage API**（Token 消耗、模型调用、工具调用、运行时长）：

| 接口 | 维度 | 说明 |
| --- | --- | --- |
| `POST /usage/summary` | `workspace` / `agent` / `session` | 汇总 + 模型/工具明细，无分页 |
| `POST /usage/trend` | `workspace` / `agent` | 按时间段分页返回 |

- `session` 维度**仅** summary 支持，返回 Session 生命周期累计用量，不接受 `time_range`、`granularity`；trend 传 `dimension=session` 返回 400 / `invalid_parameter`。
- 时间为带时区的秒级 RFC 3339（如 `2026-11-02T10:15:30+08:00`），`end_time` 必须晚于 `start_time`；`granularity` 取 `hour`/`day`/`month`。
- 基地址按业务空间划分，一次请求只查该空间；请求体中的账号/空间字段不能覆盖网关身份。

**Billing API**（费用而非 Token 数）：`GET /modelstudio/billing/overview`（按月 TopN 分组）与 `GET /modelstudio/billing/trend`（按天/月趋势），共用维度 Code `MAAS_TYPE`、`BASE_MODEL`、`API_KEY_ID`、`WORKSPACE_ID`、`FEE_TYPE` 等；`groupBy` 当前只能含一个元素，`selectType` 取 `IN`/`NOT`，空值用 `DIMENSION_FILTER_NULL_VALUE` 匹配。适合做成本看板与对账。

### 8. 控制台用量监控与告警
用量监控体系分四个模块，数据按**业务空间**隔离：

| 模块 | 关注点 |
| --- | --- |
| 模型用量 | Token/张数/秒数等计费用量、免费额度、费用核对 |
| 模型监控 | 调用次数、失败率、延时等实时指标 |
| 模型告警 | 基于监控指标的规则与通知 |
| 模型日志 | 审计日志、推理日志（Prompt/Response） |

与 Token 直接相关的监控指标：调用量（Token 总量）、模型调用总 Token 消耗、平均单次请求调用量、TPM、缓存命中量/命中率、单次请求输出 TPS。其中「调用量」「总 Token 消耗」可配置告警；自定义模板最多 10 个条件，支持 `&&`/`||`，统计周期 1~10080 分钟。

## 关键参数速查

| 参数 / 字段 | 作用 | 取值要点 |
| --- | --- | --- |
| `usage.inputTokens` / `outputTokens` / `totalTokens` | 单次调用 Token 用量 | long，需空值兜底 |
| `enable_thinking` / `reasoning_effort` / `thinking_budget` | 控制思维链长度，直接影响输出 Token | `thinking_budget` 1–262144；qwen4-max 不可与 `reasoning_effort` 同时设置；`auto` 模型不支持 budget |
| kTPM | 吞吐容量单位 | 1 kTPM = 1,000 Tokens/分钟 |
| `dimension` / `granularity` / `time_range` | Usage API 聚合口径 | 小写枚举，秒级 RFC 3339 带时区 |
| `groupBy[].code` / `topNum` / `zeroFilter` | Billing API 分组 | 单维度分组，TopN 1~20，默认过滤 0 金额 |

## 注意事项

- **能查用量 ≠ 能查监控**：模型用量支持全部模型（含调优模型），但语音/图像/视频/三方直连等部分模型不支持监控与告警；推理日志仅北京、新加坡支持。
- 模型用量支持各地域 **2026 年 9 月及之后**的数据，美国（弗吉尼亚）暂不支持。
- 失败次数、失败率、限流错误次数、内容安全拦截次数已从用量页**迁移至模型监控**页，旧文档说明已过时。
- Token 数、Credits、kTPM、GiB·小时、快照个数·小时是不同口径，不可互相换算；Managed Agents 沙箱持久化按快照个数·小时，Harness Sandbox 数据保留按 GiB·小时。
- 客户端上报的 Token 累计仅用于观测与限流，**实际应付金额以控制台账单为准**；对账建议以 Billing API + 模型用量页双向核对。

## 关联主题页

- [token plan guide](../guides/token-plan-guide.md)
- [agent billing](../guides/agent-billing.md)
- [managed agents api usage api](../api/managed-agents-api-usage-api.md)
- [billing api](../api/billing-api.md)
- [model monitoring](../guides/model-monitoring.md)
- [test 1](../guides/test-1.md)
- [model high speed inference](../guides/model-high-speed-inference.md)
- [agent development api quanmiaolightapp 2024 08 01 struct dir](../guides/agent-development-api-quanmiaolightapp-2024-08-01-struct-dir.md)


