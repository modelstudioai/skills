# agent billing

Agent 相关服务的计费采用多维度、按量付费模式，费用由运行时长、模型调用、工具/MCP 调用、数据存储与安全防护等独立计费项构成。所有计费均以控制台账单为准，支持免费额度抵扣、资源包预购及节省计划优化。开发者需根据实际使用场景（如 Managed Agents、Flow Agent、Sandbox、记忆库、知识库、ParseX、安全防护）分别关注对应计费规则。

## 支持的模型/功能

Agent 生态涉及多种可计费能力，覆盖不同抽象层级：

- **Managed Agents**：提供会话运行时、模型调用（如 `qwen-plus`）、内置工具（如 `web_search`）、沙箱持久化四类计费项 [计费说明 (raw/application-user-guide/agent-billing/managed-agents-billing.md)](../../raw/application-user-guide/agent-billing/managed-agents-billing.md)。
- **Flow Agent**：本身不单独收费，费用源自所调用组件——包括模型（[Token](../concepts/token.md) 计费）、知识库（规格+模型调用）、MCP（部分第三方费用由外部收取）、记忆库（写入/检索/存储）等 [计费说明 (raw/application-user-guide/agent-billing/flow-agent-billing.md)](../../raw/application-user-guide/agent-billing/flow-agent-billing.md)。
- **Sandbox**：按款型（基础/进阶/旗舰）收取会话运行费，并对暂停或 Snapshot 占用的数据按 GiB·小时收取保留费 [计费说明 (raw/application-user-guide/agent-billing/sandbox-billing.md)](../../raw/application-user-guide/agent-billing/sandbox-billing.md)。
- **记忆库**：按策略版本（Pro/Lite）区分写入（Add）与检索（Search）单价，另收存储费（¥0.002/万条/小时）；Pro 版本默认启用 Rerank，Lite 版本跳过 [计费说明 (raw/application-user-guide/agent-billing/billing-f23f20af1adb6c6b.md)](../../raw/application-user-guide/agent-billing/billing-f23f20af1adb6c6b.md)。
- **知识库**：含规格费用（标准版 ¥0.03/库/小时，旗舰版 ¥0.2/RCU/小时）和模型调用费用（向量、排序、路由、问答模型均按 [Token](../concepts/token.md) 计费），二者独立结算 [知识库计费说明 (raw/application-user-guide/agent-billing/billing-for-knowledge-base.md)](../../raw/application-user-guide/agent-billing/billing-for-knowledge-base.md)。
- **ParseX**：按输入类型计量（图文按页、音视频按秒），分在线/离线业务定价，字段抽取复用解析结果可享更低单价 [计量与计费 (raw/application-user-guide/agent-billing/pricing.md)](../../raw/application-user-guide/agent-billing/pricing.md)。
- **Agent 安全高级防护**：按防御席位（¥0.42/席位·小时）和超额 Credits（¥0.0015/Credit）计费，当前处于限时免费阶段 [计费说明 (raw/application-user-guide/agent-billing/billing-a923eaad372554c6.md)](../../raw/application-user-guide/agent-billing/billing-a923eaad372554c6.md)。

> **注意**：文档 4 中记忆库“记忆存储”计费标准为 ¥0.002/万条/小时，而文档 5 中知识库“存储空间费用”已包含在规格费中（标准版 ≤100 GB 不额外收费），二者属不同服务，不可混用。但需注意：若知识库选用自购 ADB-PG，则其费用需另行支付，与百炼平台计费无关。

## 关键参数

| 参数 | 所属服务 | 说明 | 示例值 |
|------|----------|------|--------|
| `plan_version` | 记忆库 | 控制 Add/Search 的 Pro/Lite 策略版本；Search 的版本由请求参数独立指定，与 project 规则无关 | `"Pro"`, `"Lite"` |
| `RCU` | 知识库（旗舰版） | 检索计算单元，1 RCU ≈ 支撑 50 QPS；变配后按小时分段计费 | `2 RCU` → 支撑最高 100 QPS |
| `top_k`（初步召回） | 知识库检索 | 影响 Rerank 模型费用的核心参数：费用 = 初步召回总切片数 × 平均切片 [Token](../concepts/token.md) 数 × 模型单价 | 向量 TopK=50 + 关键词 TopK=50 → 共 100 切片送入 Rerank |
| `sandbox_type` | Sandbox | 决定会话运行费单价（基础款 ¥0.156/小时，进阶款 ¥0.312/小时，旗舰款 ¥0.624/小时） | `"advanced"` |
| `credit_quota_per_seat` | 安全高级防护 | 每席位每日默认 300 Credits，有效期 24 小时，不结转 | `300` |

## 使用方式

- **查看用量**：统一通过控制台 [用量](https://bailian.console.aliyun.com/managed-agent/usage) 页面查看各维度明细（运行时长、Token、工具调用、Credits 等），也可调用 [Usage API](../../application-api-reference/managed-agents-api/usage-api.md) 获取结构化数据（`POST /usage/summary` 或 `/usage/trend`）。
- **开通服务**：知识库、记忆库、安全高级防护等需显式开通；开通即触发计费起点（如知识库从创建成功起计费，记忆库从商业化生效日起计费）。
- **配置优化**：
  - 知识库：关闭 Rerank 或降低 `top_k` 可显著减少排序模型费用；
  - 记忆库：Lite 版本检索无 Rerank，适合高频低成本场景；
  - Sandbox：暂停后及时释放快照可避免冗余数据保留费；
  - Flow Agent：避免挂载过多知识库，因 Query 向量化和 Rerank 费用按知识库数量倍增。
- **费用抵扣**：系统按「免费额度 > 资源包 > 按量付费」顺序自动扣减；知识库资源包、AI 通用型节省计划等仅抵扣对应模型调用费，不抵扣规格费或运行时费。

## 限制和注意事项

- **免费额度时效性**：Managed Agents 运行时免费额度为 10 小时，30 天内有效；知识库新用户免费额度为 720 小时，30 天内有效；记忆库写入/检索额度 3 个月内有效，存储额度长期有效；**所有免费额度逾期未用即作废，不可延期或转移**。
- **计费精度**：运行时长、沙箱持久化、知识库规格费均按小时出账，不足 1 小时按实际时长精确到秒折算（如 9 分钟 = 0.15 小时）；Sandbox 数据保留费按秒计量。
- **模型调用叠加风险**：知识库检索中，若开启路由且关联 N 个知识库，则 Query 向量化与 Rerank 费用 ×N；记忆检索结果注入 Prompt 后，将额外增加大模型输入 Token，引发二次模型调用费。
- **服务依赖关系**：Sandbox 与 Managed Agents 的沙箱持久化是两个独立计费项（前者按 GiB·小时，后者按快照个·小时）；安全高级防护需完成服务角色授权（如 `AliyunServiceRoleForSFMSecurity`）后方可生效。
- **变更与退订**：知识库变配按发生时间分段计费；资源包退订仅支持未使用部分退款；删除知识库将永久清除数据并停止计费，**操作不可逆**。

> **注意**：文档 1 明确“会话处于运行中状态即产生运行时费，空闲状态不收取”，而文档 7 中安全高级防护的“席位费”也要求 Agent “处于运行中且使用高级防护”才计费。二者逻辑一致，但文档 2 的 Sandbox 计费未明确区分“运行中”与“空闲”，仅说明“按 Sandbox 实际运行时长计费”，实践中应以控制台实际运行状态为准。

## 来源文档

- [计费说明](../../raw/application-user-guide/agent-billing/managed-agents-billing.md)
- [计费说明](../../raw/application-user-guide/agent-billing/sandbox-billing.md)
- [计费说明](../../raw/application-user-guide/agent-billing/flow-agent-billing.md)
- [计费说明](../../raw/application-user-guide/agent-billing/billing-f23f20af1adb6c6b.md)
- [知识库计费说明](../../raw/application-user-guide/agent-billing/billing-for-knowledge-base.md)
- [计量与计费](../../raw/application-user-guide/agent-billing/pricing.md)
- [计费说明](../../raw/application-user-guide/agent-billing/billing-a923eaad372554c6.md)


