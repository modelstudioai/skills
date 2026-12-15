# agent development api quanmiaolightapp 2024 08 01 struct dir

本文档介绍了百炼平台全妙轻应用系列（Quanmiao Light Application）在 Agent 开发 API 中涉及的核心数据结构目录。该目录主要包含用于统计模型调用消耗的结构体定义，帮助开发者准确追踪 Token 使用情况。通过理解这些结构，开发者可以在集成 API 时更好地进行成本监控与性能优化。

### 核心数据结构：ModelUsage

`ModelUsage` 是 [数据结构](../../raw/_short/api-quanmiaolightapp-2024-08-01-struct-dir-8ee73c0003322ff8.md) 目录下目前列出的主要对象，用于描述单次或累计的模型用量信息。根据 [ModelUsage](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-light-application-series/development-documentation/api-reference-1/api-quanmiaolightapp-2024-08-01-struct-modelusage.md) 的定义，该结构包含以下关键字段：

| 字段名 | 类型 | 描述 | 示例值 |
| :--- | :--- | :--- | :--- |
| `inputTokens` | long | 模型输入 token 数 | 951 |
| `outputTokens` | long | 模型输出 token 数 | 13 |
| `totalTokens` | long | 总 token 数据 | 964 |

> **注意**：当前文档仅展示了 `ModelUsage` 这一种数据结构。若后续版本增加了其他结构体（如错误码结构、响应头结构等），请参照最新的 API 参考文档更新本地缓存。

### 使用方式与参数说明

在调用全妙轻应用的 Agent 接口时，返回结果中通常会嵌套一个 `ModelUsage` 对象。开发者应重点关注 `totalTokens` 字段，它等于 `inputTokens` 与 `outputTokens` 之和，是计费的主要依据。

*   **输入监控**：通过 `inputTokens` 可以评估 Prompt 的长度是否超出预期，从而优化上下文窗口管理。
*   **输出分析**：`outputTokens` 反映了模型生成内容的长度，可用于判断回答是否过于冗长或截断。
*   **数据类型**：所有 Token 计数均为 `long` 类型，建议在代码中使用支持大整数的变量类型进行接收，以避免溢出风险。

### 限制与注意事项

1.  **实时性**：Token 统计数据通常在请求完成后立即返回，但在高并发场景下可能存在极短的延迟，建议以最终账单为准。
2.  **版本兼容性**：本结构对应 API 版本 `quanmiaolightapp-2024-08-01`。若使用旧版或新版 API，字段名称或含义可能发生变化，请务必核对 [数据结构](../../raw/_short/api-quanmiaolightapp-2024-08-01-struct-dir-8ee73c0003322ff8.md) 中的链接指向的具体定义。
3.  **空值处理**：在某些非模型调用的辅助接口中，`ModelUsage` 可能为空或不返回，解析 JSON 时需做好空指针检查。

## 来源文档

- [ModelUsage](../../raw/_short/api-quanmiaolightapp-2024-08-01-struct-modelusag-73089b60fee1eef4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-struct-modelusage)
- [数据结构](../../raw/_short/api-quanmiaolightapp-2024-08-01-struct-dir-8ee73c0003322ff8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-struct-dir)


