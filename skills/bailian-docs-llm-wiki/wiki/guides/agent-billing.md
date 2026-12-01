# agent billing

Agent 计费采用多维度、按需付费模式，费用由运行时资源、模型调用、工具/MCP 服务、数据存储及安全防护等独立计费项构成。所有计费均按实际用量精确到秒或小时，支持免费额度抵扣、资源包预购与节省计划优化。开发者需关注各组件的计量口径、抵扣范围及生效规则，避免因配置叠加（如多知识库检索、Rerank 开启、沙箱持久化）导致费用倍增。

## 支持的模型/功能

Agent 相关计费覆盖以下核心能力模块：

- **Managed Agents**：含会话运行时费（0.5 元/小时）、模型调用费（按所选 Qwen 系列等 [Token](../concepts/token.md) 实际消耗）、工具/MCP 调用费（如 `web_search` 0.03 元/次）、沙箱持久化费（0.003 元/个/小时）[计费说明 (raw/application-user-guide/agent-billing/managed-agents-billing.md)](../../raw/application-user-guide/agent-billing/managed-agents-billing.md)。
- **Harness Agent**：按沙箱规格分档计费（基础款 0.156 元/小时、进阶款 0.312 元/小时、旗舰款 0.624 元/小时），另收数据保留费（0.0021 元/GiB·小时）[计费说明 (raw/application-user-guide/agent-billing/sandbox-billing.md)](../../raw/application-user-guide/agent-billing/sandbox-billing.md)。
- **Flow Agent**：编排本身不收费，费用来自下游模型、知识库、MCP 及解析组件。智能体应用与工作流应用均按执行路径上实际触发的计费节点汇总计费 [计费说明 (raw/application-user-guide/agent-billing/flow-agent-billing.md)](../../raw/application-user-guide/agent-billing/flow-agent-billing.md)。
- **ParseX**：按输入类型分维度计量（图文按页、音视频按秒），支持在线/离线双价目体系 [计量与计费 (raw/application-user-guide/agent-billing/pricing.md)](../../raw/application-user-guide/agent-billing/pricing.md)。
- **记忆库**：按写入（Add）、检索（Search）、存储（10,000 条长期免费）三类计费，Pro/Lite 版本影响 Rerank 是否启用及单价 [计费说明 (raw/application-user-guide/agent-billing/billing-f23f20af1adb6c6b.md)](../../raw/application-user-guide/agent-billing/billing-f23f20af1adb6c6b.md)。
- **知识库**：规格费（标准版 0.03 元/库/小时，旗舰版 0.2 元/RCU/小时）与模型调用费（向量、排序、路由、问答模型 [Token](../concepts/token.md) 费用）分离计费 [知识库计费说明 (raw/application-user-guide/agent-billing/billing-for-knowledge-base.md)](../../raw/application-user-guide/agent-billing/billing-for-knowledge-base.md)。
- **Agent 安全高级防护**：防御席位费（0.42 元/席位·小时）+ 超额 Credits（0.0015 元/Credit），默认防护免费 [计费说明 (raw/application-user-guide/agent-billing/billing-a923eaad372554c6.md)](../../raw/application-user-guide/agent-billing/billing-a923eaad372554c6.md)。

> **注意**：文档 1 与文档 2 对“沙箱持久化”和“数据保留”的定义与单价存在差异——前者按快照个数×小时计费（0.003 元/个/小时），后者按 GiB×小时计费（0.0021 元/GiB·小时）。二者面向不同产品形态（Managed Agents vs Harness Agent），不可混用；开发者须严格依据所用 Agent 类型查阅对应文档。

## 关键参数

| 参数 | 所属模块 | 说明 | 示例值 |
|------|----------|------|--------|
| `plan_version` | 记忆库 | 控制 Add/Search 的 Pro/Lite 策略版本，决定是否启用 Rerank | `Pro`, `Lite` |
| `RCU` | 知识库 | 检索计算单元，1 RCU ≈ 支撑 50 QPS；旗舰版按 RCU × 小时计费 | `2`, `50` |
| `TopK`（向量/关键词） | 知识库检索 | 控制初步召回切片数量，直接影响 Rerank 模型 [Token](../concepts/token.md) 消耗 | `50`, `100` |
| `session_state` | Managed Agents | 仅“运行中”状态产生运行时费；空闲状态不计费 | `running` |
| `snapshot_retention_hours` | 沙箱持久化 | 快照实际存在时长，用于计算沙箱持久化费用 | `72`（3天） |
| `credits_used` | 安全高级防护 | 每日每个席位默认 300 Credits，超限部分按 0.0015 元/Credit 计费 | `1000` |

## 使用方式

- **查看用量**：统一通过控制台 [用量](https://bailian.console.aliyun.com/managed-agent/usage) 页面查看运行时长、Token、工具调用等明细；也可调用 `POST /usage/summary` 或 `POST /usage/trend` API 获取结构化数据。
- **开通服务**：知识库、记忆库、安全高级防护等需在控制台显式开通；开通即开始计费（知识库自创建起、记忆库自 2026-08-20 起、安全防护待正式计费后生效）。
- **配置优化**：
  - 关闭知识库 Rerank 可消除排序模型费用（但降低相关性）；
  - 调低 `TopK` 值可减少送入 Rerank 的 Token 总量；
  - 及时终止闲置会话、删除无用知识库可停止对应运行时费与规格费；
  - 复用 ParseX 解析结果进行字段抽取，单价低于新文档直接抽取（¥0.04/页 vs ¥0.06/页）。
- **费用抵扣**：遵循固定顺序：**免费额度 > 资源包 > 按量付费**；多个同类型资源（如多个知识库）共享免费额度或资源包余量。

## 限制和注意事项

- **免费额度不可跨项抵扣**：Managed Agents 的 10 小时运行时免费额度仅抵扣运行时费，不抵扣模型、工具或沙箱费用；知识库 720 小时免费额度仅适用于标准版规格费；记忆库写入/检索额度仅限对应操作 [计费说明 (raw/application-user-guide/agent-billing/managed-agents-billing.md)](../../raw/application-user-guide/agent-billing/managed-agents-billing.md)。
- **计费精度与时效**：所有费用按秒或小时精确计量，不足 1 小时按实际时长折算；账单以控制台“费用与成本”为准，API 与用量页面数据为近似值。
- **模型费用叠加风险**：
  - 知识库关联多个实例时，Query 向量化与 Rerank 费用按知识库数量倍增；
  - 记忆检索结果注入 Prompt 后，将额外增加大模型 Token 消耗；
  - 工作流应用中未执行的节点不计费，但已进入执行路径的节点（如图片解析选用 Qwen-VL）将产生对应模型费用。
- **存储类费用持续发生**：沙箱快照、记忆存储、知识库平台存储均按小时出账，即使无活跃调用，只要资源存在即持续计费。
- **服务授权依赖角色**：开通安全高级防护需自动创建多个 AliyunServiceRoleFor* 角色，开通即表示同意《百炼安全服务关联角色授权》，权限不可手动撤销 [计费说明 (raw/application-user-guide/agent-billing/billing-a923eaad372554c6.md)](../../raw/application-user-guide/agent-billing/billing-a923eaad372554c6.md)。
- **过期与清理**：知识库未开通服务的数据将于 2026-06-30 清除；记忆库免费额度逾期作废；删除知识库或 Agent 将永久清除数据且无法恢复，务必谨慎操作。

## 来源文档

- [计费说明](../../raw/application-user-guide/agent-billing/managed-agents-billing.md)
- [计费说明](../../raw/application-user-guide/agent-billing/sandbox-billing.md)
- [计费说明](../../raw/application-user-guide/agent-billing/flow-agent-billing.md)
- [计量与计费](../../raw/application-user-guide/agent-billing/pricing.md)
- [计费说明](../../raw/application-user-guide/agent-billing/billing-f23f20af1adb6c6b.md)
- [知识库计费说明](../../raw/application-user-guide/agent-billing/billing-for-knowledge-base.md)
- [计费说明](../../raw/application-user-guide/agent-billing/billing-a923eaad372554c6.md)


