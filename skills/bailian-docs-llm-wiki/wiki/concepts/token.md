# Token 计量与计费

Token 计量与计费是百炼平台对大模型调用行为进行精细化成本核算的核心机制：所有模型推理（含输入与输出）均以 Token 为最小计量单位，按实际消耗的 Token 数量、模型类型、调用方式（实时/Batch/缓存命中）、地域及所选付费方案（免费额度、Token Plan、吞吐预留、节省计划等）综合计费。

## 在百炼平台的不同场景中，这个概念如何使用

- **模型推理调用**：每次 `chat/completions` 或 `generation` 请求，系统自动统计 prompt 中所有输入 Token 和模型生成的输出 Token 总数，作为计费基数。例如调用 `qwen-turbo` 输入 320 Token、输出 180 Token，则计费总量为 500 Token（按千 Token 单价折算）。

- **Agent 工作流（Flow Agent / Managed Agents）**：知识库检索、Rerank 排序、上下文缓存等环节均涉及 Token 计量——知识库路由模型、排序模型、问答模型各自独立计费；Rerank 费用取决于召回切片总数 × 平均切片 Token 数，而非最终返回条数。

- **Batch 批量调用**：启用 `X-Bailian-Batch: true` 头后，Token 单价为实时推理的 50%，但计量逻辑不变（仍为输入 + 输出总 Token），适用于离线批量处理任务。

- **上下文缓存（Context Cache）**：缓存命中时，系统按模型专属折算系数（如 `0.125`）计量实际消耗 Token，显著降低长上下文调用成本；显式缓存 API（`/v1/cache/create`）本身不计费，仅后续命中调用计费。

- **Token Plan（个人版/团队版/通用版）**：Token 消耗直接抵扣订阅额度（Credits 或 Token 数），支持自动回退（`auto` 模式）或严格隔离（`strict` 模式）；不同版本额度不可混用（如 `sk-sp-xxx` 密钥仅抵扣个人版 Credits，`x-dashscope-token-plan-id` 仅绑定通用 Token Plan 包）。

- **免费额度与节省计划**：100 万 Token 免费额度统一覆盖输入/输出，不区分模型或地域（但仅华北2生效）；AI 通用型节省计划在免费额度耗尽后自动生效，按实际出账金额抵扣，无需配置变更。

> ⚠️ 注意：流式响应（`stream=True`）按完整响应总 Token 一次性扣费，不支持分段计量；`auto` 模型路由、工具调用（如 `web_search`）产生的 Token 均计入主请求计量，不额外计费。

## 关键参数和配置

| 参数 | 说明 | 开发者须知 |
|------|------|-----------|
| `x-dashscope-token-plan-id` | Token Plan 通用版资源包 ID | 必填于请求 Header；同一 ID 不可跨地域复用（如 `cn-shanghai` 购买不可用于 `cn-beijing`） |
| `x-dashscope-token-plan-mode` | 计费模式：`auto`（默认，余额不足时回退主账户）或 `strict`（超限立即失败） | 生产环境建议设为 `strict` 避免意外扣费 |
| `X-Bailian-Batch: true` | 启用 Batch 调用半价计费 | 必须在请求 Header 中显式声明，否则按实时推理价格计费 |
| `X-Bailian-Cache-Hit: true` | 显式声明本次调用命中缓存（需配合缓存 API 使用） | 触发缓存专属折扣单价，需提前创建有效缓存 |
| `api_key` 格式 | `sk-xxx`（通用密钥）、`sk-sp-xxx`（个人版专属）、`sk-tm-xxx`（团队版坐席密钥） | 密钥类型决定计费归属：混用将导致 401 错误或按公有云目录价计费 |

## 面向开发者，简洁实用

- ✅ **查用量**：控制台 →「费用中心」→「用量明细」，支持按模型、API Key、时间范围筛选；也可调用 `/usage/summary` API 获取程序化数据。
- ✅ **控成本**：  
  - 优先用免费额度（开通即得，90 天有效期）；  
  - 高频调用推荐 Token Plan（按量预购，避免波动）或吞吐预留（稳定流量更省）；  
  - 批量任务必加 `X-Bailian-Batch: true`；  
  - 长上下文场景务必启用 Context Cache。
- ✅ **避坑提示**：  
  - 流式调用不支持分段扣费 → 需预估最大输出长度；  
  - `auto` 模型不支持 `tool_choice`/`thinking_budget` 等参数 → 如需高级控制，请指定具体模型 ID；  
  - 所有 Token 计量精确到个位，但账单展示四舍五入至千 Token；  
  - 异步任务（生图/生视频）费用延迟结算，充值后可能触发历史任务出账。

## 关联主题页

- [token plan guide](../guides/token-plan-guide.md)
- [agent billing](../guides/agent-billing.md)
- [token plan personal](../guides/token-plan-personal.md)
- [token plan team edition](../guides/token-plan-team-edition.md)
- [test 1](../guides/test-1.md)


