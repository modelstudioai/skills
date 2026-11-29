# agent billing

Agent 相关服务的计费采用多维度、按量付费模式，费用由运行时长、模型调用、工具/MCP 调用、数据存储与安全防护等独立计费项构成。各组件遵循“谁使用、谁付费”原则，免费额度仅限抵扣指定计费项，且存在明确有效期与适用范围。实际费用以控制台账单为准，开发者需结合用量监控与配置优化主动控本。

## 支持的模型/功能

Agent 生态中涉及计费的核心能力覆盖以下几类：

- **Managed Agents**：提供会话运行时、模型调用（如 `qwen-plus`）、内置工具（如 `web_search` 按 0.03 元/次）、沙箱持久化（0.003 元/个/小时）四类独立计费项 [计费说明 (raw/application-user-guide/agent-billing/managed-agents-billing.md)](../../raw/application-user-guide/agent-billing/managed-agents-billing.md)。
- **Flow Agent**：本身不单独收费，费用源自所依赖的模型、知识库、MCP 及解析节点；工作流按执行路径上各计费节点（如大模型 Token、图片解析）累加计费 [计费说明 (raw/application-user-guide/agent-billing/flow-agent-billing.md)](../../raw/application-user-guide/agent-billing/flow-agent-billing.md)。
- **Sandbox**：区分基础/进阶/旗舰款，按实际运行秒级计费（0.156–0.624 元/小时），另对暂停或 Snapshot 数据保留按 GiB·小时计费（0.0021 元/GiB·小时） [计费说明 (raw/application-user-guide/agent-billing/sandbox-billing.md)](../../raw/application-user-guide/agent-billing/sandbox-billing.md)。
- **记忆库（Memory Library）**：按写入（Add）、检索（Search）、存储三类操作计费，Pro/Lite 版本影响 Rerank 是否启用及单价（如 Pro 检索 ¥0.001/次，Lite ¥0.00002/次） [计费说明 (raw/application-user-guide/agent-billing/billing-f23f20af1adb6c6b.md)](../../raw/application-user-guide/agent-billing/billing-f23f20af1adb6c6b.md)。
- **知识库（RAG）**：规格费用（标准版 0.03 元/库/小时，旗舰版 0.2 元/RCU/小时）与模型调用费用（向量、排序、路由、问答模型）分离计费，Token 消耗按实际用量计算 [知识库计费说明 (raw/application-user-guide/agent-billing/billing-for-knowledge-base.md)](../../raw/application-user-guide/agent-billing/billing-for-knowledge-base.md)。
- **ParseX**：图文按页、音视频按秒计量，支持在线/离线双模式定价（如图文解析在线 ¥0.02/页，离线 ¥0.01/页） [计量与计费 (raw/application-user-guide/agent-billing/pricing.md)](../../raw/application-user-guide/agent-billing/pricing.md)。
- **Agent 安全高级防护**：按防御席位（0.42 元/席位·小时）与超额 Credits（0.0015 元/Credit）计费，当前处于限时免费阶段 [计费说明 (raw/application-user-guide/agent-billing/billing-a923eaad372554c6.md)](../../raw/application-user-guide/agent-billing/billing-a923eaad372554c6.md)。

> **注意**：文档 3 中称“工作流应用按执行路径上各计费节点调用量计费”，而文档 1 明确 Managed Agents 的“会话运行时费”与“模型调用费”独立并行；二者逻辑一致，但需注意 Flow Agent 不产生额外的“会话运行时费”，其运行成本已内化于各节点调用中。此外，文档 5 提到知识库“旗舰版”支持 RCU 变配，但文档 3 未提及该能力在 Flow Agent 中是否自动继承——开发者应以知识库自身配置为准，Flow Agent 仅触发调用。

## 关键参数

| 参数 | 所属模块 | 说明 | 示例值 |
|------|----------|------|--------|
| `plan_version` | 记忆库 | 控制 Add/Search 使用 Pro/Lite 策略版本，影响是否启用 Rerank 及单价 | `pro`, `lite` |
| `RCU` | 知识库 | 检索并发能力单位（1 RCU ≈ 50 QPS），决定旗舰版规格费用 | `1`, `2`, `200` |
| `top_k`（向量/关键词） | 知识库检索 | 控制初步召回切片数，直接影响 Rerank 模型 Token 消耗量 | `10–100` |
| `snapshot_persistence_enabled` | Managed Agents | 开启后按快照存在时长计费（0.003 元/个/小时） | `true`/`false` |
| `sandbox_type` | Sandbox | 决定运行时单价（基础/进阶/旗舰款） | `basic`, `advanced`, `premium` |
| `credit_quota_per_seat_per_day` | 安全高级防护 | 每席位每日默认 300 Credits，超支部分按量计费 | `300` |

## 使用方式

- **用量查询**：统一通过控制台 [用量](https://bailian.console.aliyun.com/managed-agent/usage) 页面查看运行时长、Token、工具调用等明细；也可调用 `POST /usage/summary` 和 `POST /usage/trend` API 获取结构化数据 [计费说明 (raw/application-user-guide/agent-billing/managed-agents-billing.md)](../../raw/application-user-guide/agent-billing/managed-agents-billing.md)。
- **免费额度抵扣**：系统按“免费额度 > 资源包 > 按量付费”顺序自动抵扣，无需手动操作；但需注意额度类型隔离（如知识库免费额度仅抵扣标准版规格费，不抵扣模型调用费）。
- **资源包购买**：标准版/旗舰版知识库、ParseX 均支持预付费资源包，购买后自动生效，优先于按量付费 [知识库计费说明 (raw/application-user-guide/agent-billing/billing-for-knowledge-base.md)](../../raw/application-user-guide/agent-billing/billing-for-knowledge-base.md)。
- **节省计划**：向量/排序模型（如 `text-embedding-v4`, `qwen3-rerank`）调用费用可被 AI 通用型节省计划抵扣，但**不可抵扣知识库规格费用** [知识库计费说明 (raw/application-user-guide/agent-billing/billing-for-knowledge-base.md)](../../raw/application-user-guide/agent-billing/billing-for-knowledge-base.md)。
- **配置优化**：关闭知识库 Rerank、降低 `top_k` 值、复用 ParseX 解析结果、选择 Lite 版本记忆策略等，均可显著降低模型/计算类费用。

## 限制和注意事项

- **时间精度**：所有运行时类费用（Managed Agents 会话、Sandbox、知识库规格费、安全席位）均按秒/小时精确计量，不足 1 小时按实际时长折算（如 9 分钟 = 0.15 小时）。
- **额度时效性**：免费额度普遍具有效期（如 Managed Agents 运行时 30 天、记忆库写入 3 个月、知识库新用户 30 天），过期作废，不结转。
- **额度隔离**：各类免费额度、资源包、Credits 均按服务/席位/规格独立计算，不可跨服务或跨 Agent 共享（如 3 个 Agent 各有 300 Credits/日，不可合并为 900）。
- **模型 Token 归属**：知识库检索产生的向量化/Rerank Token、记忆检索注入 Prompt 后引发的模型输入 Token，均计入对应模型调用费用，需在总成本中叠加计算。
- **删除即停费**：知识库、Managed Agents 会话、Sandbox 等服务删除后立即停止计费，但**删除不可逆**，数据永久清除。
- **正式计费起始时间差异**：各服务商业化时间不同（如 Managed Agents 自 2026-08-17、记忆库自 2026-08-20、知识库自 2026-01-04），需确认所用服务是否已进入计费周期。
- **安全防护状态**：默认防护免费且自动生效；高级防护当前限时免费，但正式计费后将严格按席位与 Credits 实时计费，开通前须完成服务角色授权。

## 来源文档

- [计费说明](../../raw/application-user-guide/agent-billing/managed-agents-billing.md)
- [计费说明](../../raw/application-user-guide/agent-billing/sandbox-billing.md)
- [计费说明](../../raw/application-user-guide/agent-billing/flow-agent-billing.md)
- [计费说明](../../raw/application-user-guide/agent-billing/billing-f23f20af1adb6c6b.md)
- [知识库计费说明](../../raw/application-user-guide/agent-billing/billing-for-knowledge-base.md)
- [计量与计费](../../raw/application-user-guide/agent-billing/pricing.md)
- [计费说明](../../raw/application-user-guide/agent-billing/billing-a923eaad372554c6.md)


