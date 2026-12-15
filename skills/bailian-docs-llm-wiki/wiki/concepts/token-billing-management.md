# Token 计量与计费管理

Token 计量是百炼平台对模型调用资源消耗的核心度量方式，而计费管理则是基于该度量结果执行的费用结算、额度抵扣及成本控制体系。两者共同构成了开发者在百炼平台上进行 AI 应用开发与运维的经济基础。

## 不同场景下的使用方式

百炼平台的 Token 计量与计费逻辑根据服务类型和接入模式的不同，呈现出显著的差异化特征：

### 1. 通用模型推理（按量付费）
适用于通过标准 API Key (`sk-`) 进行的实时或批量模型调用。
*   **计量维度**：主要依据输入 Token（Input）、输出 Token（Output）以及缓存命中 Token（Cache Read）的数量。
*   **计费策略**：支持阶梯定价（单价随单次请求输入总量变化）、Batch 调用折扣（通常为实时价格的 50%）以及上下文缓存折扣。
*   **额度抵扣顺序**：新人免费额度 > 节省计划/资源包 > 按量付费余额。

### 2. Token Plan 订阅服务
面向编程工具与智能体工具的交互式使用场景，采用统一的 Credits 计量体系。
*   **计量单位**：**Credits**。注意 Credits ≠ Tokens，其消耗由输入、缓存、输出 Token 综合决定，且不同模型单价不同。
*   **特殊规则**：
    *   **思考模式**：开启 `enable_thinking` 或调整 `reasoning_effort` 会显著增加输出 Token 消耗，从而增加 Credits 扣除。
    *   **工具调用**：通过模型接口触发的内置工具或 MCP 调用消耗 Credits；但通过 Harness 权益调用的工具不消耗 Credits。
    *   **阻断机制**：额度用尽后直接阻断调用，**不会**自动转为按量计费。

### 3. Agent 生态组件
Agent 相关服务采用模块化独立计费，Token 仅是其中一部分成本来源。
*   **Managed Agents**：费用 = 会话运行时费 + 模型调用费（Token）+ 工具/MCP 调用费 + 沙箱持久化费。
*   **RAG (知识库)**：费用由“规格运行时长”和“模型调用费”（Embedding/Rerank/QA 模型的 Token）构成。需注意 Rerank 费用取决于初步召回的切片总数，而非最终返回数。
*   **Memory (记忆库)**：按写入次数、检索次数及存储时长计费，部分版本涉及向量计算产生的 Token 消耗。

### 4. 吞吐预留 (TPM)
为高并发场景提供专属容量保障。
*   **计量换算**：1 kTPM = 1,000 Tokens/分钟。长输入和缓存命中部分会按特定系数折算消耗预留额度。
*   **计费特性**：创建即开始计费，无论是否实际调用。预留容量内的调用不额外收费，超出部分按溢出策略处理。

## 关键参数与配置

开发者需关注以下核心参数以优化成本和控制用量：

| 参数/概念 | 说明 | 影响范围 |
| :--- | :--- | :--- |
| **API Key 类型** | `sk-` (通用/按量) vs `sk-sp-` (Token Plan/Credits) | 决定计费模式和抵扣来源。误用 `sk-` 调用 Token Plan 模型将产生独立按量费用。 |
| **Context Length** | 历史消息长度 | 直接影响 Input Token 数量，进而影响阶梯单价档位及 Credits 消耗。 |
| **Thinking Budget** | 思考预算限制 (`thinking_budget`) | 控制 Output Token 上限，防止因过度推理导致 Credits 快速耗尽。 |
| **Cache Hit Ratio** | 缓存命中率 | 命中缓存的 Input Token 享受大幅折扣（如 10% 价格），显著降低推理成本。 |
| **TopK Parameters** | 向量/关键词检索 TopK | 在 RAG 场景中，直接决定 Embedding 和 Rerank 模型的 Token 消耗量。 |
| **Granularity** | 账单查询粒度 (`DAY`/`MONTH`) | 用于 Billing API 分析费用趋势，辅助识别异常消耗时段。 |

## 监控与管理建议

### 1. 用量查询接口
*   **Billing API**：通过 `GetBillingOverview` 和 `GetBillingTrend` 获取宏观财务数据，支持按 `BASE_MODEL`、`API_KEY_ID`、`MAAS_TYPE` 等维度分组聚合。
*   **Usage API (Managed Agents)**：通过 `POST /usage/summary` 和 `POST /usage/trend` 获取微观技术数据，包括 `input_tokens`、`output_tokens`、`cache_hit_ratio`、`tool_call_count` 及 `runtime_ms`。
    *   *注意*：`total_tokens` 若任一项未知则为 null，严禁将 null 当作 0 计算。

### 2. 成本控制策略
*   **设置预算预警**：在控制台设置月度预算阈值（如 80%），触发通知或启用“达预算即停”功能（返回 429 错误）。
*   **优化 Prompt 结构**：精简上下文长度，利用显式缓存（Explicit Cache）提高复用率。
*   **区分业务场景**：非实时任务优先使用 Batch 接口或 ParseX 离线业务接口，通常可享受 50% 的价格优惠。
*   **及时释放资源**：对于 Managed Agents，空闲状态不计费，但调试结束后应主动终止会话以避免潜在的运行时累积费用。

### 3. 常见误区排查
*   **Credits 与 Token 混淆**：Token Plan 用户需理解 Credits 是加权后的综合指标，单纯减少 Token 数不一定线性减少 Credits，需结合模型单价和缓存策略分析。
*   **免费额度独立性**：不同模型快照版本的免费额度相互独立，不可跨模型互通。
*   **异步任务欠费风险**：生图/视频等异步任务在提交时校验账户状态，执行期间即使欠费，成功完成的任务仍会计费，可能导致充值后再次欠费。

## 关联主题页

- [token plan guide](../guides/token-plan-guide.md)
- [agent billing](../guides/agent-billing.md)
- [managed agents api usage api](../api/managed-agents-api-usage-api.md)
- [billing api](../api/billing-api.md)
- [test 1](../guides/test-1.md)


