# agent billing

Agent Billing 涵盖智能体（Flow Agent、Managed Agents）、沙箱（Harness Agent）、知识库、记忆库、ParseX 解析服务及安全高级防护等核心组件的计费逻辑。费用按实际资源消耗或调用量精确计量，各组件独立计费、独立抵扣免费额度，不交叉覆盖。所有计费均以控制台台账单为准，开发者需关注各服务的计量维度、单价策略与额度有效期。

## 支持的模型/功能

- **Flow Agent**：支持智能体应用与工作流应用两种形态，费用来源于模型调用（含输入/输出 Token）、知识库、MCP 调用（如文生图、语音合成）及上下文缓存；编排能力本身不单独收费 [计费说明 (raw/application-user-guide/agent-billing/flow-agent-billing.md)](../../raw/application-user-guide/agent-billing/flow-agent-billing.md)。
- **Managed Agents**：费用由四部分组成：会话运行时费（0.5 元/小时）、模型调用费（按所选模型 Token 标准）、工具/MCP 调用费（如 `web_search` 0.03 元/次）、沙箱持久化费（0.003 元/个/小时）[计费说明 (raw/application-user-guide/agent-billing/managed-agents-billing.md)](../../raw/application-user-guide/agent-billing/managed-agents-billing.md)。
- **Harness Agent（沙箱）**：按秒计量，分为会话运行费（基础款 0.156 元/小时起）和数据保留费（0.0021 元/GiB·小时），系统盘 15 GiB 不额外计费 [计费说明 (raw/application-user-guide/agent-billing/sandbox-billing.md)](../../raw/application-user-guide/agent-billing/sandbox-billing.md)。
- **知识库**：规格费用（标准版 0.03 元/库/小时，旗舰版按 RCU 计费） + 模型调用费用（向量、排序、路由、问答模型均按实际 Token 计费），二者完全独立 [知识库计费说明 (raw/application-user-guide/agent-billing/billing-for-knowledge-base.md)](../../raw/application-user-guide/agent-billing/billing-for-knowledge-base.md)。
- **记忆库**：按调用次数计费（Add/Search）与按存储时长计费（¥0.002/万条/小时），Pro/Lite 版本区分是否启用 Rerank，影响单价与检索质量 [计费说明 (raw/application-user-guide/agent-billing/billing-f23f20af1adb6c6b.md)](../../raw/application-user-guide/agent-billing/billing-f23f20af1adb6c6b.md)。
- **ParseX**：图文按页、音视频按秒计量；字段抽取分“新文档直接抽取”与“复用解析结果抽取”两类计价，单价已包含对应解析成本 [计量与计费 (raw/application-user-guide/agent-billing/pricing.md)](../../raw/application-user-guide/agent-billing/pricing.md)。
- **Agent 安全高级防护**：防御席位费（0.42 元/席位·小时） + 超额 Credits（0.0015 元/Credit），每个席位每日默认 300 Credits，过期不结转 [计费说明 (raw/application-user-guide/agent-billing/billing-a923eaad372554c6.md)](../../raw/application-user-guide/agent-billing/billing-a923eaad372554c6.md)。

## 关键参数

| 组件 | 关键参数 | 说明 |
|--------|-----------|------|
| Flow Agent | `智能模式档位`（AUTO/性能/均衡/经济） | AUTO 按统一刊例价计费，与实际路由模型无关；其他档位按所选档位价格计费 [计费说明 (raw/application-user-guide/agent-billing/flow-agent-billing.md)](../../raw/application-user-guide/agent-billing/flow-agent-billing.md) |
| 知识库 | `初步向量检索 TopK` / `初步关键词检索 TopK` | 直接影响送入 Rerank 模型的切片总数，是排序费用的核心变量；默认均为 50，可调范围 10–100 |
| 记忆库 | `plan_version`（Pro/Lite） | 写入时由 memory rule 的 `plan_version` 决定，检索时由请求参数 `plan_version` 独立控制；Lite 版本关闭 Rerank，单价显著降低 |
| ParseX | `解析类型`（图文/音频/视频）与 `业务类型`（在线/离线） | 单价差异明显（如图文在线 ¥0.02/页 vs 离线 ¥0.01/页），需在调用时明确指定 |
| Managed Agents | `沙箱持久化开关` | 开启后按快照存在时长计费（0.003 元/个/小时），每次成功生成新快照即释放上一快照 |

> **注意**：文档 3 中 Managed Agents 的“会话运行时费”为 0.5 元/小时，而文档 2 中 Harness Agent 的“会话运行费”基础款为 0.156 元/小时——二者属不同产品线（Managed Agents 是托管式会话服务，Harness Agent 是沙箱执行环境），**不存在矛盾，不可混用价格**。

## 使用方式

- **模型调用**：在智能体/工作流配置中选择模型（如 `qwen-plus`）或启用智能模式；Token 消耗自动计入账单，无需额外配置计费开关。
- **知识库**：挂载知识库后，其规格费用从创建时刻起按小时累计；模型调用费用在创建、更新、检索、问答各阶段实时产生。
- **记忆库**：通过 SDK 调用 `add_memory` 或 `search_memory`，传入 `plan_version` 参数控制版本；存储费用按万条/小时自动计算。
- **ParseX**：调用 `parse` 或 `extract` 接口时，通过 `mode`（`online`/`offline`）和 `input_type` 明确计量类型；新文档抽取自动合并解析费用。
- **安全高级防护**：在控制台 **Security > 高级防护 > 安全策略** 页面开通并授权角色，开通后席位费与 Credits 消耗自动生效。
- **查询用量**：统一通过控制台 [用量](https://bailian.console.aliyun.com/managed-agent/usage) 页面查看各组件明细；也可调用 `/usage/summary` 和 `/usage/trend` API 获取结构化数据。

## 限制和注意事项

- **免费额度不通用**：各组件免费额度仅限抵扣其指定计费项。例如知识库 720 小时额度**仅抵扣标准版规格费用**，不抵扣模型调用费；新人模型免费额度**不抵扣知识库或记忆库费用**。
- **模型 Token 计费叠加风险**：知识库召回的文本切片会增加大模型输入 Token 数；记忆内容注入 Prompt 同样增加 Token 消耗——这两类费用**独立于组件自身计费项之外**，需在应用设计时预估。
- **Rerank 费用易被低估**：知识库检索费用中，Rerank 模型费用取决于**初步召回总切片数 × 平均切片 Token 数**，而非最终返回数量；关闭 Rerank 或降低 TopK 可显著降本 [知识库计费说明 (raw/application-user-guide/agent-billing/billing-for-knowledge-base.md)](../../raw/application-user-guide/agent-billing/billing-for-knowledge-base.md)。
- **时间精度要求高**：Managed Agents 运行时费、沙箱运行费、记忆库存储费、安全 Credits 均按**实际秒级/小时级时长**精确计费，不足 1 小时按比例折算（保留 2 位小数），务必及时终止闲置资源。
- **资源包与节省计划适用范围有限**：知识库资源包仅抵扣规格费用；AI 通用型节省计划仅覆盖向量/排序模型调用费，**不覆盖知识库规格费、记忆库调用费、沙箱运行费等**。
- **删除 ≠ 立即停费**：知识库删除后数据永久清除且**立即停止规格费用**；但沙箱暂停后仍产生数据保留费，快照未释放前持续计费。

## 来源文档

- [计费说明](../../raw/application-user-guide/agent-billing/flow-agent-billing.md)
- [计费说明](../../raw/application-user-guide/agent-billing/sandbox-billing.md)
- [计费说明](../../raw/application-user-guide/agent-billing/managed-agents-billing.md)
- [知识库计费说明](../../raw/application-user-guide/agent-billing/billing-for-knowledge-base.md)
- [计费说明](../../raw/application-user-guide/agent-billing/billing-f23f20af1adb6c6b.md)
- [计量与计费](../../raw/application-user-guide/agent-billing/pricing.md)
- [计费说明](../../raw/application-user-guide/agent-billing/billing-a923eaad372554c6.md)


