# agent billing

Agent Billing 涵盖 Flow Agent（智能体/工作流应用）、Harness Agent（沙箱）、Managed Agents、知识库、记忆库、ParseX 解析服务及 Agent 安全高级防护等多个组件的计费逻辑。所有费用均按实际用量精确计量，免费额度仅抵扣其指定计费项，且不跨组件通用；最终费用以控制台账单为准。

## 支持的模型/功能

- **Flow Agent**：计费来源于模型调用（含输入/输出 Token）、知识库（规格费 + 模型调用费）、MCP（如文生图按模型计费，第三方 API 调用由第三方收费）、上下文缓存（隐式生效，按所选模型规则计费）[计费说明 (raw/application-user-guide/agent-billing/flow-agent-billing.md)](../../raw/application-user-guide/agent-billing/flow-agent-billing.md)。  
- **Harness Agent**：按沙箱实例计费，分为会话运行费（基础款 0.156 元/小时、进阶款 0.312 元/小时、旗舰款 0.624 元/小时）和数据保留费（0.0021 元/GiB·小时）[计费说明 (raw/application-user-guide/agent-billing/sandbox-billing.md)](../../raw/application-user-guide/agent-billing/sandbox-billing.md)。  
- **Managed Agents**：四部分独立计费：会话运行时费（0.5 元/小时）、模型调用费（按所调模型标准）、工具/MCP 调用费（如 `web_search` 0.03 元/次）、沙箱持久化费（0.003 元/个/小时）[计费说明 (raw/application-user-guide/agent-billing/managed-agents-billing.md)](../../raw/application-user-guide/agent-billing/managed-agents-billing.md)。  
- **知识库**：规格费用（标准版 0.03 元/知识库/小时，旗舰版 0.2 元/RCU/小时） + 模型调用费用（向量、排序、路由、问答模型按 Token 计费）[知识库计费说明 (raw/application-user-guide/agent-billing/billing-for-knowledge-base.md)](../../raw/application-user-guide/agent-billing/billing-for-knowledge-base.md)。  
- **记忆库**：按调用次数计费（写入/检索）与按存储时长计费（0.002 元/万条/小时），分 Pro/Lite 版本（Pro 含 Rerank，Lite 不含）[计费说明 (raw/application-user-guide/agent-billing/billing-f23f20af1adb6c6b.md)](../../raw/application-user-guide/agent-billing/billing-f23f20af1adb6c6b.md)。  
- **ParseX**：图文按页、音视频按秒计量；支持在线/离线两种单价（离线单价为在线的 50%）[计量与计费 (raw/application-user-guide/agent-billing/pricing.md)](../../raw/application-user-guide/agent-billing/pricing.md)。  
- **Agent 安全高级防护**：防御席位费（0.42 元/席位·小时） + 超额 Credits（0.0015 元/Credit），默认每日每席位 300 Credits [计费说明 (raw/application-user-guide/agent-billing/billing-a923eaad372554c6.md)](../../raw/application-user-guide/agent-billing/billing-a923eaad372554c6.md)。

> **注意**：文档 3 中 Managed Agents 的“会话运行时费”定义为“按创建并启用（运行中）的会话运行时长计费”，而文档 2 中 Harness Agent 的“会话运行费”明确包含“暂停或保存 Snapshot”期间的计费。二者语义不同：Harness Agent 的“运行”指沙箱进程存在（含暂停状态），Managed Agents 的“运行中”特指 active 状态（空闲不计费）。开发集成时需严格依据各服务状态机定义判断计费边界。

## 关键参数

- **Token 相关**：模型调用费用统一按 `(Input Token + Output Token) / 1000 × 单价（元/千 Token）` 计算；知识库检索费用中，Rerank 排序费用取决于**初步召回总切片数 × 平均切片 Token 数**，而非最终返回数量。  
- **规格类参数**：知识库旗舰版按 RCU（1 RCU ≈ 50 QPS）计费；记忆库检索策略版本（`plan_version=Pro/Lite`）独立控制是否启用 Rerank；ParseX 图文解析按页计量（文本容器按 `/2000` 折算页数）。  
- **时间类参数**：所有按小时计费项（知识库、Managed Agents 运行时、安全席位）均精确到秒（如 9 分钟 = 0.15 小时）；Credit 额度按自然日重置，不结转。  
- **额度类参数**：免费额度严格按“先抵扣、后付费”顺序使用（免费额度 > 资源包 > 按量付费）；知识库免费额度仅限标准版，记忆库免费额度按规格类型隔离（如事实记忆 Pro 与画像记忆 Lite 不互通）。

## 使用方式

- **查看用量**：  
  - Flow Agent / 工作流：通过 [账单与成本管理](../../model-user-guide/test-1/bill-query-and-cost-management.md) 查看模型/知识库节点级明细；  
  - Managed Agents：控制台 [用量](https://bailian.console.aliyun.com/managed-agent/usage) 页面或调用 `POST /usage/summary` API；  
  - 知识库：知识库卡片右上角“查看账单”；  
  - ParseX：[任务记录](../agent-context/getting-started-overview/settings-configurations/tasks.md) 和 [用量](../agent-context/getting-started-overview/settings-configurations/usage.md) 页面；  
  - 安全高级防护：防护总览页查看 Credit 消耗与席位统计。  
- **配置优化**：  
  - 关闭知识库 Rerank 可消除排序模型费用（新版智能体在“命中测试”中选择“不使用模型”）；  
  - 降低知识库“初步向量检索 TopK”和“初步关键词检索 TopK”可减少送入 Rerank 的 Token；  
  - 记忆库检索调用时显式传入 `plan_version=Lite` 可降本；  
  - ParseX 复用解析结果抽取比新文档抽取便宜 33%（在线场景 ¥0.04/页 vs ¥0.06/页）。

## 限制和注意事项

- **额度不可跨组件抵扣**：模型新人免费额度仅抵扣模型调用费，不抵扣知识库规格费、记忆库存储费或安全席位费；知识库免费额度不适用于旗舰版；记忆库免费额度按规格类型隔离。  
- **计费起点明确**：知识库从成功创建起计费；记忆库从首次 `Add` 或 `Search` 调用起计费；ParseX 从首次解析/抽取任务提交起计费；安全高级防护从开通并启用策略后开始计费。  
- **删除 ≠ 立即停费**：知识库删除后数据永久清除且立即停止计费；但 Managed Agents 的沙箱持久化快照在新快照生成前不会释放旧快照，旧快照保留时长仍计费；Harness Agent 暂停状态的数据保留费持续产生。  
- **模型费用叠加风险**：知识库被多个应用挂载时，同一 Query 的向量化和 Rerank 费用按知识库数量倍增；智能体应用中知识库召回内容会增加模型输入 Token，导致模型调用费上升。  
- **过期与失效**：知识库老用户免费额度统一截至 2026 年 2 月 3 日；记忆库免费额度 3 个月内有效；安全高级防护当前限时免费，正式计费前将提前一个月通知。

## 来源文档

- [计费说明](../../raw/application-user-guide/agent-billing/flow-agent-billing.md)
- [计费说明](../../raw/application-user-guide/agent-billing/sandbox-billing.md)
- [计费说明](../../raw/application-user-guide/agent-billing/managed-agents-billing.md)
- [知识库计费说明](../../raw/application-user-guide/agent-billing/billing-for-knowledge-base.md)
- [计费说明](../../raw/application-user-guide/agent-billing/billing-f23f20af1adb6c6b.md)
- [计量与计费](../../raw/application-user-guide/agent-billing/pricing.md)
- [计费说明](../../raw/application-user-guide/agent-billing/billing-a923eaad372554c6.md)


