# agent development api aimiaobi 2023 08 01 dir wonderful reading 3c9495394b7a7c3d

本文档汇总了百炼平台“妙读”（AiMiaoBi）解决方案中关于问答类 Agent 的核心 API 接口，主要涵盖文档/多模态文件问答以及智能问题推荐功能。开发者可通过这些接口实现基于指定知识库、互联网搜索或参考内容的精准问答，并获取包含溯源信息、多媒体资源及 Token 用量的结构化响应。

## 核心功能与接口概览

该模块提供两个主要的流式处理接口，分别用于解决内容检索问答和交互式引导需求：

1.  **RunDocQa**：支持文章问答和多模态文件问答。针对自然语言 Query，在指定范围内生成文字答案，自动配图（如有），并返回详细的溯源信息（References）、多模态资源（MediaUrlList）及推荐内容。
2.  **RunGenerateQuestions**：“猜你想问”功能。输入一个初始 Query 或文档 ID，返回几个相关的后续问题建议，用于增强用户交互体验。

详细的功能定义和接口列表可参考 [妙读-问答类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-qu-5a0fe2aea1cf7b7f.md)。

## 关键参数说明

### RunDocQa (文档问答)

*   **WorkspaceId** (必填): 阿里云百炼业务空间 ID。
*   **Query** (必填): 用户提出的自然语言问题。
*   **SessionId** (必填): 对话 ID，用于维持上下文会话状态。
*   **SearchSource** (必填): 搜索源策略，决定回答的数据来源范围。
    *   `fromIndexLib`: 基于整个文档库进行问答。
    *   `fromWeb`: 基于互联网实时搜索进行问答。
    *   `fromRefContent`: 仅基于请求中提供的 `ReferenceContent` 字段进行问答。
    *   `fromDoc`: 基于指定的 `DocIds` 数组进行文档内问答。
*   **DocIds** (可选): 当 `SearchSource` 为 `fromDoc` 时，需传入具体的文档 ID 数组。
*   **CategoryIds** (可选): 仅在 `SearchSource` 为 `fromIndexLib` 时有效，用于过滤特定目录下的文档。
*   **ModelName** (可选): 自定义模型名称，如 `quanmiao-max` 或 `quanmiao-plus`。

### RunGenerateQuestions (猜你想问)

*   **WorkspaceId** (必填): 业务空间 ID。
*   **DocId** / **ReferenceContent**: 二者至少提供一个作为生成问题的依据。若 `ReferenceContent` 非空，则优先以此文本为准；否则以 `DocId` 对应的文档内容为准。
*   **SessionId** (可选): 对话 ID。

> **注意**：在 [RunDocQa - 文档问答（文章问答/多模态文件问答）](../../raw/_short/api-aimiaobi-2023-08-01-rundocqa-45115fa76b5c8329.md) 中，`SessionId` 被标记为**必填**，而在 [RunGenerateQuestions - 猜你想问](../../raw/_short/api-aimiaobi-2023-08-01-rungeneratequestions-7cf400348adb2544.md) 中，`SessionId` 被标记为**可选**。请根据具体接口的最新文档要求传参，建议在需要保持多轮对话上下文时始终传递 `SessionId`。

## 使用方式与响应结构

### 请求语法

所有接口均通过 HTTP POST 方法调用，路径如下：
*   RunDocQa: `POST /miaodu/stream/runDocQA HTTP/1.1`
*   RunGenerateQuestions: `POST /miaodu/stream/runGenerateQuestions HTTP/1.1`

### 响应解析

接口返回 JSON 格式数据，主要包含以下部分：

1.  **Header**: 包含 `ErrorCode`、`Event`（如 `task-started`, `finished`）、`SessionId`、`TaskId` 和 `TraceId`。
2.  **Payload.Output**:
    *   **Content**: 生成的回答文本或推荐的问题列表（换行符分隔）。
    *   **IsReject**: 布尔值，标识是否因安全或合规原因拒识。
    *   **References**: 回答的来源列表，包含标题、URL、发布时间 (`PubTime`) 和来源文档 ID (`SourceDocId`)，用于前端展示溯源链接。
    *   **MediaUrlList**: 多模态资源列表，包含图片 URL (`FileUrl`)、媒体类型 (`MediaType`) 以及视频片段的时间戳 (`ClipInfos`)。
    *   **Recommends**: 额外的推荐内容链接。
3.  **Usage**: 记录本次调用的 Token 消耗情况，包括 `InputTokens`、`OutputTokens` 和 `TotalTokens`。

## 限制与注意事项

*   **权限配置**：调用前需在 RAM 控制台授予相应的 Action 权限（`aimiaobi:RunDocQa` 或 `aimiaobi:RunGenerateQuestions`）。若出现 `403 NoPermission` 错误，请检查 `WorkspaceId` 是否正确以及 RAM 用户是否具备对应权限。
*   **[流式输出](../concepts/streaming-output.md)**：这两个接口均为流式（Stream）接口，客户端需支持 SSE (Server-Sent Events) 或分块传输编码来逐步接收 `Event` 和 `Payload` 数据。
*   **模型选择**：虽然支持 `ModelName` 参数，但默认行为取决于业务空间配置。如需切换至 `quanmiao-max` 等高性能模型，请显式指定该参数。
*   **错误处理**：除了标准的 HTTP 状态码外，需重点关注响应体中 `Header.ErrorCode` 字段。例如 `RateLimit` 表示触发限流，需实施退避重试策略。

## 来源文档

- [妙读-问答类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-qu-5a0fe2aea1cf7b7f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-reading-question-and-answer-class)
- [RunDocQa - 文档问答（文章问答/多模态文件问答）](../../raw/_short/api-aimiaobi-2023-08-01-rundocqa-45115fa76b5c8329.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundocqa)
- [RunGenerateQuestions - 猜你想问](../../raw/_short/api-aimiaobi-2023-08-01-rungeneratequestions-7cf400348adb2544.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rungeneratequestions)


