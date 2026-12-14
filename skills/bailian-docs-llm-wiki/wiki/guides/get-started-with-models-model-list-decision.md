# get started with models model list decision

决策模型（decision-model）是百炼平台面向高频业务判断场景提供的结构化推理服务，支持基于文本、图片或业务状态进行并行分类、是非判断及评分。该模型能够返回概率分布和置信度，适用于工单分流、内容审核、智能体路由等需要快速确定性输出的场景。开发者可通过标准 API 调用，并需注意不同地域的计费与限流策略差异。

## 核心功能与应用场景

根据 [决策模型](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision.md) 的定义，`decision-model` 专为结构化决策设计，其核心能力包括：

*   **多模态输入**：支持文本、图片以及业务状态数据作为输入源。
*   **并行处理**：可同时完成分类、二元判断（是/非）和数值评分任务。
*   **量化输出**：不仅返回结果，还提供概率分布和置信度指标，便于下游系统进行阈值过滤或二次校验。

典型应用场景涵盖客服工单的自动分流、UGC 内容的合规性审核、复杂工作流中的智能体路由选择以及模型生成结果的自动化校验。

## 关键参数与技术规格

在接入前，开发者需重点关注模型的上下文限制及供应商信息。依据 [decision-model](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision/decision-model-stable.md) 的技术文档：

| 参数项 | 说明 |
| :--- | :--- |
| **推理服务供应商** | 阿里云百炼 |
| **最大输入长度** | 268,288 tokens |
| **上下文长度** | 268,288 tokens |
| **最大输出长度** | 未明确指定（通常由具体任务类型决定，建议参考 API 文档） |

> **注意**：原始文档中“最大输出长度”字段显示为 `—`，这意味着该模型可能主要侧重于短文本的结构化输出（如 JSON 格式的分类标签或分数），而非长文本生成。在实际开发中，请通过 [决策模型 API](../../../../model-api-reference/decision-model/decision-model-api.md) 确认具体的响应结构限制。

## 使用方式与调用协议

模型的调用遵循标准的 RESTful API 协议。具体的请求参数、响应格式以及代码示例，请严格参照官方 API 参考文档。

*   **API 参考**：[决策模型 API](../../../../model-api-reference/decision-model/decision-model-api.md)
*   **集成建议**：由于该模型强调“结构化决策”，建议在 Prompt 设计中明确定义输出 Schema（例如要求返回 JSON 对象包含 `label`, `confidence`, `score` 等字段），以确保解析稳定性。

## 计费与限流策略

### 模型价格

价格按输入 Token 数量计费，不同地域略有差异。以下价格为原价，不包含限时优惠，最新活动价请以 [百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/market) 为准。

| 地域 | 输入价格 (元/百万Token) |
| :--- | :--- |
| 华北2（北京） | 0.3 |
| 新加坡 | 0.306 |
| 美国（弗吉尼亚） | 0.3 |
| 德国（法兰克福） | 0.3 |
| 日本（东京） | 0.3 |
| 中国香港 | 0.3 |

### 限流配置

所有列出的地域均执行相同的限流策略，旨在保障高并发下的服务稳定性。

| 参数 | 值 |
| :--- | :--- |
| RPM (每分钟请求数) | 5,000 |
| TPM (每分钟 Tokens) | 5,000,000 |

> **注意**：虽然各区域限流数值一致，但网络延迟和数据合规要求可能影响实际体验。对于对延迟敏感的业务（如实时风控），建议优先选择离用户最近的地域节点部署。

## 限制与注意事项

1.  **非通用对话模型**：`decision-model` 并非用于开放式聊天或长篇创作，其优势在于短平快的逻辑判断。若需生成复杂文本，请选用其他通用大语言模型。
2.  **置信度依赖**：模型返回的概率分布和置信度是决策的关键依据。在生产环境中，建议设置合理的置信度阈值（Threshold），低于阈值的样本应转入人工审核队列，以避免误判带来的业务风险。
3.  **文档时效性**：关于模型的具体版本迭代（如 stable 版本的更新日志），目前仅见 [decision-model](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision/decision-model-stable.md) 提及稳定版标识。若遇到行为异常，请检查是否使用了过时的 SDK 或 API 端点。

## 来源文档

- [决策模型](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-decision)
- [decision-model](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision/decision-model-stable.md) · [官网](https://help.aliyun.com/zh/model-studio/decision-model-stable)


