# agent development api aimiaobi 2023 08 01 dir wonderful reading extraction class

本文档介绍了百炼平台“妙读”解决方案中抽取类 API 的核心功能，重点阐述基于指定文章抽取关键词（Hotword）的接口规范。该功能旨在从文本中提取具有行业代表性的专业术语、核心概念或关键实体，适用于内容标签化、知识图谱构建等场景。开发者可通过调用 `RunHotword` 接口实现自动化关键词提取。

## 功能概述与适用场景

抽取类 API 主要服务于对非结构化文本进行语义分析的需求。以 [RunHotword - 抽取关键词](../../raw/_short/api-aimiaobi-2023-08-01-runhotword-027ef76322241544.md) 为例，其核心能力是从特定领域文章中识别出具有高辨识度的热词。这些热词通常包括：
*   **专业术语**：行业内的标准技术名词。
*   **核心概念**：概括文章主旨的关键短语。
*   **重要实体**：如关键人物、重大事件名称等。

该功能属于 [妙读-抽取类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ex-a9c6ba8e6cf813e4.md) API 集合的一部分，目前主要提供关键词抽取能力。

## 接口详情：RunHotword

### 请求方式
*   **Method**: POST
*   **Path**: `/miaodu/stream/runHotword`
*   **协议**: HTTP/1.1

### 关键参数说明

| 参数名 | 类型 | 必填 | 描述 | 示例值 |
| :--- | :--- | :--- | :--- | :--- |
| `WorkspaceId` | string | 是 | 阿里云百炼业务空间唯一标识。需确保权限正确配置。 | `llm-baw8as25ll3wnzjr` |
| `ReferenceContent` | string | 否 | 待提取热词的原始文档内容。**优先级高于 DocId**。若不为空，则直接对该字段内容进行提取。 | `"全球影响,文化交流..."` |
| `DocId` | string | 否 | 已上传至平台的文档 ID。当 `ReferenceContent` 为空时，系统将根据此 ID 获取文档内容进行提取。 | `84ufBYEeLMZOjRFo84HJ7ySL3Efr55` |
| `Prompt` | string | 否 | 自定义提示词，可用于引导模型关注特定类型的关键词。 | `"提取科技类术语"` |
| `ModelName` | string | 否 | 指定使用的模型版本。支持 `quanmiao-max`、`quanmiao-plus` 等。 | `quanmiao-max` |
| `SessionId` | string | 否 | 会话 ID，用于关联上下文或多轮交互场景。 | `e32a1a3f-...` |

> **注意**：在参数逻辑上，`ReferenceContent` 和 `DocId` 存在互斥关系。根据 [RunHotword - 抽取关键词](../../raw/_short/api-aimiaobi-2023-08-01-runhotword-027ef76322241544.md) 的定义，若 `ReferenceContent` 不为空，系统将忽略 `DocId`，直接处理传入的文本内容；反之则通过 `DocId` 检索文档。开发者应根据实际数据源选择其一，避免混淆。

### 返回结果结构

响应体包含元数据、状态信息及具体的提取结果。关键字段如下：

*   **Header**: 包含 `ErrorCode` (HTTP 状态码对应错误码)、`Event` (如 `finished`)、`TaskId` 和 `TraceId` 用于链路追踪。
*   **Payload.Output.Content**: 字符串格式，包含逗号分隔的热词列表。例如：`"全球影响,文化交流,孙悟空,动画改编"`。
*   **Payload.Usage**: 记录 Token 消耗情况，包括 `InputTokens`、`OutputTokens` 和 `TotalTokens`，便于成本估算。

## 使用限制与注意事项

1.  **权限配置**：调用前需确保 RAM 用户或角色拥有 `aimiaobi:RunHotword` 权限。若出现 `403 NoPermission` 错误，请检查 `WorkspaceId` 是否正确以及授权策略是否生效。
2.  **调试建议**：推荐使用 OpenAPI Explorer 进行在线调试，可自动生成 SDK 代码并验证签名逻辑，降低集成难度。
3.  **模型选择**：不同 `ModelName` 可能在提取精度和速度上有所差异。对于高精度需求，建议测试 `quanmiao-max`；对于成本敏感场景，可评估 `quanmiao-plus` 的效果。
4.  **内容长度**：虽然文档未明确标注最大字符数限制，但过长的 `ReferenceContent` 可能导致 Token 超限或响应延迟。建议对超长文档进行分段处理或先进行摘要提取。

## 来源文档

- [RunHotword - 抽取关键词](../../raw/_short/api-aimiaobi-2023-08-01-runhotword-027ef76322241544.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runhotword)
- [妙读-抽取类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ex-a9c6ba8e6cf813e4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-reading-extraction-class)


