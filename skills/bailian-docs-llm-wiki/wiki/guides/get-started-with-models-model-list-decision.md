# get started with models model list decision

决策模型（decision-model）是面向高频业务判断的结构化 AI 服务，支持对文本、图片或业务状态进行并行分类、是非判断与评分。该模型能够返回概率分布和置信度，适用于工单分流、内容审核、智能体路由及结果校验等场景。开发者可通过百炼平台调用其推理服务，具体能力参数详见 [decision-model](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision/decision-model-stable.md)。

## 核心功能与适用场景

决策模型专为需要快速、确定性输出的业务逻辑设计，主要具备以下能力：
*   **多模态输入**：支持处理文本、图片以及结构化的业务状态数据。
*   **结构化输出**：不仅返回判断结果，还提供概率分布和置信度，便于下游系统进行阈值过滤或二次校验。
*   **典型应用**：
    *   客服工单的自动分类与分流。
    *   UGC 内容的合规性审核。
    *   智能体（Agent）工作流中的路由决策。
    *   复杂任务执行结果的自动化校验。

在百炼平台的模型列表中，`decision-model` 被归类为决策类模型，具体入口可参考 [决策模型](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision.md) 文档索引。

## 关键参数限制

在使用前，需重点关注模型的上下文窗口限制，这直接影响单次请求的数据承载量：

| 参数项 | 数值 | 说明 |
| :--- | :--- | :--- |
| **最大输入长度** | 268,288 tokens | 支持超长文本或大量结构化数据输入 |
| **上下文长度** | 268,288 tokens | 总上下文窗口大小 |
| **最大输出长度** | — | 原文档未明确指定固定上限，通常取决于剩余上下文空间 |

> **注意**：虽然输入容量巨大，但实际计费基于 Token 消耗，建议在工程实践中根据业务需求合理截断非关键信息以优化成本。

## 使用方式与 API 调用

模型的调用协议、请求参数定义及代码示例并未直接包含在概览文档中，而是指向独立的 API 参考文档。开发者应查阅 **[决策模型 API](../../../../model-api-reference/decision-model/decision-model-api.md)** 获取具体的 SDK 集成指南和 HTTP 接口规范。

推理服务供应商统一为阿里云百炼，无需额外配置第三方密钥。

## 价格与限流策略

### 计费标准
模型仅按**输入 Token** 计费，输出部分在当前文档描述中未列出独立单价（可能包含在输入费用或特定套餐中，请以控制台实时报价为准）。各区域原价如下（单位：元/百万 Token）：

*   **华北2（北京）**：0.3
*   **新加坡**：0.306
*   **美国（弗吉尼亚）**：0.3
*   **德国（法兰克福）**：0.3
*   **日本（东京）**：0.3
*   **中国香港**：0.3

> **注意**：以上价格为原价，不包含限时优惠活动。实际结算价格请前往 [百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/market) 查看最新活动信息。

### 流量限制 (Rate Limiting)
所有列出的地域均执行统一的默认限流策略，高并发场景下需注意 QPS 控制：

| 参数 | 值 |
| :--- | :--- |
| **RPM** (每分钟请求数) | 5,000 |
| **TPM** (每分钟 Tokens) | 5,000,000 |

若业务峰值超过上述限制，建议实施客户端重试机制或申请提升配额。

## 来源文档

- [decision-model](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision/decision-model-stable.md) · [官网](https://help.aliyun.com/zh/model-studio/decision-model-stable)
- [决策模型](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-decision)


