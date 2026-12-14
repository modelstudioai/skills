# agent billing

百炼平台 Agent 相关服务的费用主要由模型调用、运行时资源及特定组件（如知识库、沙箱、安全等）的使用量构成。各服务独立计费，免费额度仅抵扣其指定的计费项，组合使用时需分别核对实际调用产生的费用。开发者应重点关注会话运行时长、Token 消耗量以及组件规格对成本的影响。

## 核心服务与计费构成

Agent 生态包含多种应用形态和底层组件，其计费逻辑各有侧重：

*   **Managed Agents**：由会话运行时费、模型调用费、工具/MCP 调用费及沙箱持久化费组成。自 2026-08-17 起正式商业化，详见 [Managed Agents 计费说明](../../raw/application-user-guide/agent-billing/managed-agents-billing.md)。
*   **Flow Agent**：编排能力本身不收费，费用来自实际调用的模型、知识库及 MCP。智能体应用按 Token 计费，工作流应用按执行路径上的计费节点累加，详见 [Flow Agent 计费说明](../../raw/application-user-guide/agent-billing/flow-agent-billing.md)。
*   **Harness Sandbox**：分为会话运行费（基础/进阶/旗舰款单价不同）和数据保留费（暂停或 Snapshot 占用空间），按秒计量，详见 [Sandbox 计费说明](../../raw/application-user-guide/agent-billing/sandbox-billing.md)。
*   **RAG (知识库)**：费用由“规格费用”（标准版/旗舰版运行时长）和“模型调用费用”（Embedding、Rerank 等）两部分构成，详见 [知识库计费说明](../../raw/application-user-guide/agent-billing/billing-for-knowledge-base.md)。
*   **Memory (记忆库)**：按写入次数、检索次数及存储时长计费，区分 Pro 和 Lite 策略版本，详见 [Memory 计费说明](../../raw/application-user-guide/agent-billing/billing-f23f20af1adb6c6b.md)。
*   **ParseX**：图文解析按页、音视频解析按秒计费，支持在线与离线业务不同单价，详见 [ParseX 计量与计费](../../raw/application-user-guide/agent-billing/pricing.md)。
*   **Security**：默认防护免费；高级防护目前限时免费，正式计费后采用“席位费 + 超额 Credits”模式，详见 [Security 计费说明](../../raw/application-user-guide/agent-billing/billing-a923eaad372554c6.md)。

## 关键参数与价格参考

### Managed Agents
*   **会话运行时**：0.5 元/小时。空闲状态不计费，建议及时终止不再使用的会话。
*   **沙箱持久化**：0.003 元/个/小时。仅在开启持久化且快照存在时计费。
*   **内置工具**：`web_search` 约 0.03 元/次，`web_fetch` 限时免费。

### Flow Agent
*   **智能模式**：AUTO 路由按统一刊例价计费；直接选择性能/均衡/经济档则按对应档位计费。
*   **上下文缓存**：隐式缓存自动生效，无法关闭；显式缓存在智能体应用中暂不支持配置。
*   **工作流节点**：未进入执行路径的节点不产生费用。图片解析若选择 Qwen VL 会产生模型调用费，选择大模型文档解析暂不计费。

### RAG (知识库)
*   **标准版**：0.03 元/知识库/小时，固定 1 QPS，含 100 GB 存储。
*   **旗舰版**：0.2 元/RCU/小时，支持高并发（50–10,000 QPS），存储上限 9,999 GB。
*   **模型调用**：向量模型（如 text-embedding-v4）、排序模型（qwen3-rerank）及路由模型（qwen-plus）均按 Token 独立计费。注意：挂载多个知识库时，Query 向量化和 Rerank 的 Token 消耗量会随知识库数量倍数增加。

### Memory (记忆库)
*   **写入**：事实记忆 Pro ¥0.03/次，Lite ¥0.018/次；技能记忆 Pro ¥0.3/次。
*   **检索**：Pro ¥0.001/次（含 Rerank），Lite ¥0.00002/次（无 Rerank）。
*   **存储**：¥0.002/万条/小时。

### ParseX
*   **图文解析**：在线 ¥0.02/页，离线 ¥0.01/页。
*   **字段抽取**：新文档直接抽取在线 ¥0.06/页（已含解析费）；复用解析结果抽取在线 ¥0.04/页。

### Security (高级防护)
*   **席位费**：0.42 元/席位·小时（仅运行中且启用高级防护时计费）。
*   **Credits**：每席位每日默认 300 Credits，超出部分 0.0015 元/Credit。

## 免费额度与抵扣规则

各服务的免费额度相互独立，不可跨服务抵扣，且通常有严格的有效期限制：

| 服务 | 免费额度内容 | 有效期/备注 |
| :--- | :--- | :--- |
| **Managed Agents** | 10 小时会话运行时 | 自生效日起 30 天有效，仅抵扣运行时费 |
| **Flow Agent** | 新人模型调用额度 | 遵循通用模型免费额度规则，耗尽后按量付费 |
| **RAG** | 720 小时标准版规格费 | 老用户截至 2026-02-03；新用户自开通起 30 天有效 |
| **Memory** | Add: 1,500 次; Search: 5,000 次; 存储: 10,000 条 | 3 个月内有效，逾期未用作废 |
| **ParseX** | 图文/抽取各 3,000 页; 音视频各 100 小时 | 首次开通赠送一次，不按日/月发放 |
| **Security** | 高级防护限时免费 | 截至 2026 年 9 月仍免费，正式收费前将提前通知 |

> **注意**：
> 1. **知识库数据清理风险**：2026 年 1 月 4 日前创建但未开通服务的知识库数据，若未在 2026 年 6 月 30 日前开通服务，将被永久删除。
> 2. **Metadata 抽取计费变更**：自 2026 年 12 月 12 日起，知识库 Metadata 抽取功能由免费转为计费，按 qwen3.8-flash 的 Token 用量收费。
> 3. **抵扣顺序**：对于支持资源包的服务（如 RAG），扣费顺序为：**免费额度 > 资源包 > 按量付费**。

## 使用方式与成本管理

1.  **查看用量**：
    *   **Managed Agents**：控制台“用量”页面或调用 `POST /usage/summary` API。
    *   **Flow Agent**：控制台账单详情，工作流可按执行路径核对各节点调用量。
    *   **RAG**：知识库页面右上角“查看账单”，可监控剩余免费时长。
    *   **ParseX**：控制台“任务记录”查看单次任务详情，“用量”页面查看一段时间内的处理量。
2.  **停止计费**：
    *   **Managed Agents/Sandbox**：及时终止会话或释放沙箱实例。
    *   **RAG**：删除不再需要的知识库以停止规格费用（注意：删除操作不可恢复）。
    *   **Security**：停用高级防护策略或确保 Agent 处于非运行状态以避免席位费。
3.  **分享链接费用归属**：通过分享链接访问 Flow Agent 产生的费用，由应用创建者的 UID 账号承担。

## 来源文档

- [Agent 计费](../../raw/application-user-guide/agent-billing.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-billing)
- [计费说明](../../raw/application-user-guide/agent-billing/flow-agent-billing.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-billing)
- [计费说明](../../raw/application-user-guide/agent-billing/managed-agents-billing.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-billing)
- [知识库计费说明](../../raw/application-user-guide/agent-billing/billing-for-knowledge-base.md) · [官网](https://help.aliyun.com/zh/model-studio/billing-for-knowledge-base)
- [计费说明](../../raw/application-user-guide/agent-billing/sandbox-billing.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-billing)
- [计费说明](../../raw/application-user-guide/agent-billing/billing-f23f20af1adb6c6b.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/billing)
- [计量与计费](../../raw/application-user-guide/agent-billing/pricing.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/pricing)
- [计费说明](../../raw/application-user-guide/agent-billing/billing-a923eaad372554c6.md) · [官网](https://help.aliyun.com/zh/model-studio/security/billing)


