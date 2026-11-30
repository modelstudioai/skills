# agent billing

Agent 计费采用多维度、按需付费模式，费用由运行时资源、模型调用、工具/MCP 服务、数据存储及安全防护等独立计费项组成。各组件价格与免费额度相互隔离，不跨项抵扣；实际费用以控制台账单为准，所有计费均按秒/小时/次/Token 等最小计量单位精确结算。开发者需结合业务形态（Managed Agents / Flow Agent / Sandbox）选择对应计费模型，并主动管理会话生命周期、知识库配置与记忆策略以优化成本。

## 支持的模型/功能

Agent 计费覆盖以下核心能力模块，其费用来源与计费逻辑因形态而异：

- **Managed Agents**：计费项明确分为四类——会话运行时费（0.5 元/小时）、模型调用费（按所选模型 Token 实际消耗，如 `qwen-plus` 输入 0.004 元/千 Token）、工具及 MCP 调用费（如 `web_search` 0.03 元/次）、沙箱持久化费（0.003 元/个/小时）[原文标题](../../raw/application-user-guide/agent-billing/managed-agents-billing.md)。  
- **Flow Agent**（含智能体应用与工作流应用）：编排本身不收费，费用完全来自下游组件调用。智能体应用费用源于模型调用、知识库、MCP 及上下文缓存；工作流应用则按执行路径上各**计费节点**（如大模型节点、图片解析节点）的实际用量累加 [原文标题](../../raw/application-user-guide/agent-billing/flow-agent-billing.md)。  
- **Sandbox**：分为会话运行费（基础款 0.156 元/小时，进阶款 0.312 元/小时，旗舰款 0.624 元/小时）和数据保留费（0.0021 元/GiB·小时），暂停或保存 Snapshot 均触发后者 [原文标题](../../raw/application-user-guide/agent-billing/sandbox-billing.md)。  
- **知识库**：费用由**规格费用**（标准版 0.03 元/知识库/小时，旗舰版 0.2 元/RCU/小时）与**模型调用费用**（向量、排序、路由、问答模型独立计费）构成，二者不可互相抵扣 [原文标题](../../raw/application-user-guide/agent-billing/billing-for-knowledge-base.md)。  
- **记忆库**：按写入（Add）、检索（Search）、存储三类计费，Pro/Lite 版本影响是否启用 Rerank，进而决定单价（如 Pro 检索 0.001 元/次，Lite 仅 0.00002 元/次）[原文标题](../../raw/application-user-guide/agent-billing/billing-f23f20af1adb6c6b.md)。  
- **Agent 安全高级防护**：限时免费中，正式计费后含防御席位费（0.42 元/席位·小时）与超额 Credits 用量费（0.0015 元/Credit），默认每日每席位 300 Credits [原文标题](../../raw/application-user-guide/agent-billing/billing-a923eaad372554c6.md)。

> **注意**：文档 2 中称“Flow Agent 的编排能力本身不单独收费”，但文档 1 明确 Managed Agents 的“会话运行时费”为独立计费项；二者定位不同（Managed Agents 是托管会话实例，Flow Agent 是无状态编排框架），该差异非矛盾，而是架构分层导致的计费边界划分。

## 关键参数

- `session_duration`：会话运行时长（小时），用于计算 Managed Agents 运行时费与 Sandbox 运行费，**空闲状态不计费**（Managed Agents）或**暂停状态转为数据保留费**（Sandbox）。  
- `token_input` / `token_output`：模型调用的核心计量单位，影响所有涉及大模型的费用（Managed Agents、Flow Agent、知识库问答、记忆库注入 Prompt 等）。  
- `snapshot_count` / `snapshot_size_gb`：沙箱持久化与 Sandbox 数据保留费的直接输入，前者按快照个数×时长计费，后者按 GiB×时长计费。  
- `rcu`（Retrieval Compute Unit）：知识库旗舰版并发能力单位，1 RCU ≈ 50 QPS；变配按小时分段计费，且同一知识库每日最多变配 1 次。  
- `plan_version`（Pro/Lite）：记忆库写入与检索的策略版本参数，独立控制 Rerank 开关，直接影响单价与质量。  
- `credits_used`：Agent 安全高级防护中内容检测的消耗量，按 Token 换算，每日重置，超额部分单独计费。

## 使用方式

- **查看用量**：统一通过控制台 [用量](https://bailian.console.aliyun.com/managed-agent/usage) 页面查看运行时长、Token、工具调用等明细；也可调用 `POST /usage/summary` 和 `POST /usage/trend` API 获取结构化数据 [原文标题](../../raw/application-user-guide/agent-billing/managed-agents-billing.md)。  
- **开通服务**：知识库、记忆库、安全高级防护等需显式开通；开通即开始计费（知识库自创建起计费，记忆库自商业化起计费），删除可立即停止规格类费用（如知识库运行时、记忆库存储），但已产生的模型调用或 Credits 消耗仍计入当期账单。  
- **配置优化**：  
  - 知识库可通过关闭 Rerank、降低 `TopK` 参数减少排序模型费用；  
  - 记忆库可按场景选用 Lite 版本降低检索成本；  
  - Flow Agent 工作流中未进入执行路径的节点不产生费用，应精简分支逻辑。  
- **额度抵扣**：免费额度按“先到先得”原则自动抵扣，顺序为：**免费额度 > 资源包 > 按量付费**；额度仅限指定计费项（如知识库免费额度仅抵扣标准版规格费，不抵扣模型调用费）。

## 限制和注意事项

- **时间精度**：所有时长类计费（运行时、沙箱持久化、知识库规格、记忆库存储）均按秒计量，不足 1 小时/1 秒按实际时长精确计算；Credits 按自然日重置，不结转。  
- **额度有效期**：  
  - Managed Agents 运行时免费额度（10 小时）有效期为 30 天；  
  - 知识库新用户免费额度（720 小时）有效期为 30 天，老用户截至 2026-02-03；  
  - 记忆库免费额度中，Add/Search 为 3 个月内有效，存储为长期有效。  
- **模型调用叠加风险**：  
  > **注意**：知识库挂载多个实例时，Query 向量化与 Rerank 费用**按知识库数量倍增**（N 个知识库 → N 倍 Token 消耗）；记忆库检索结果注入 Prompt 后，将额外增加大模型输入 Token，此部分费用**不包含在记忆库计费中**，需单独核算。  
- **资源包与节省计划**：知识库资源包按“先到期先抵扣”；向量/排序模型调用费用支持 AI 通用型节省计划，但**不可抵扣知识库规格费用**。  
- **安全防护授权**：开通高级防护需同意服务关联角色授权（如 `AliyunServiceRoleForSFMSecurity`），该操作不可逆，角色权限仅限安全检测调用。  
- **文件与解析**：ParseX 文件上传本身免费，但图文按页、音视频按秒计量；新文档直接抽取已含解析费用，无需重复计费 [原文标题](../../raw/application-user-guide/agent-billing/pricing.md)。

## 来源文档

- [计费说明](../../raw/application-user-guide/agent-billing/managed-agents-billing.md)
- [计费说明](../../raw/application-user-guide/agent-billing/flow-agent-billing.md)
- [计费说明](../../raw/application-user-guide/agent-billing/sandbox-billing.md)
- [知识库计费说明](../../raw/application-user-guide/agent-billing/billing-for-knowledge-base.md)
- [计量与计费](../../raw/application-user-guide/agent-billing/pricing.md)
- [计费说明](../../raw/application-user-guide/agent-billing/billing-f23f20af1adb6c6b.md)
- [计费说明](../../raw/application-user-guide/agent-billing/billing-a923eaad372554c6.md)


