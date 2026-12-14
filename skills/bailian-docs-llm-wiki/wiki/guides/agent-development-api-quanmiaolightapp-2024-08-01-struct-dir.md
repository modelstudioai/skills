# agent development api quanmiaolightapp 2024 08 01 struct dir

本文档介绍了百炼平台全妙轻应用系列（Quanmiao Light Application）在 Agent 开发 API 中涉及的核心数据结构目录。该目录主要包含用于统计模型调用消耗的结构体，帮助开发者监控 Token 使用情况以优化成本与性能。

### 核心数据结构：ModelUsage

`ModelUsage` 是 [数据结构](../../raw/_short/api-quanmiaolightapp-2024-08-01-struct-dir-8ee73c0003322ff8.md) 目录下目前定义的主要对象，用于记录单次或累计的模型交互用量。根据 [ModelUsage](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-light-application-series/development-documentation/api-reference-1/api-quanmiaolightapp-2024-08-01-struct-modelusage.md) 的定义，其字段结构如下：

| 参数名 | 类型 | 描述 | 示例值 |
| :--- | :--- | :--- | :--- |
| `inputTokens` | long | 模型输入 token 数 | 951 |
| `outputTokens` | long | 模型输出 token 数 | 13 |
| `totalTokens` | long | 总 token 数据 | 964 |

### 使用方式与注意事项

1.  **数据获取**：开发者在调用全妙轻应用相关的 Agent API 时，响应体中通常会包含 `ModelUsage` 对象。建议将此数据持久化存储，以便进行后续的计费核对或资源规划。
2.  **计算逻辑**：通常情况下，`totalTokens` 等于 `inputTokens` 与 `outputTokens` 之和。但在某些特定场景（如缓存命中、特殊计费模式）下，实际计费 Token 可能与原始计数存在差异，请以最终账单为准。
3.  **版本兼容性**：当前文档基于 `quanmiaolightapp-2024-08-01` 版本的 API 规范。若后续 API 版本更新，数据结构可能会新增字段（如 `cachedTokens` 等），请密切关注官方文档变更。

> **注意**：[数据结构](../../raw/_short/api-quanmiaolightapp-2024-08-01-struct-dir-8ee73c0003322ff8.md) 页面仅列出了 `ModelUsage` 一个子项。如果在使用其他 Agent 功能时发现未在此目录中列出的复杂嵌套结构，可能属于更上层的业务对象而非基础用量统计结构，请勿混淆。

## 来源文档

- [ModelUsage](../../raw/_short/api-quanmiaolightapp-2024-08-01-struct-modelusag-73089b60fee1eef4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-struct-modelusage)
- [数据结构](../../raw/_short/api-quanmiaolightapp-2024-08-01-struct-dir-8ee73c0003322ff8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-struct-dir)


