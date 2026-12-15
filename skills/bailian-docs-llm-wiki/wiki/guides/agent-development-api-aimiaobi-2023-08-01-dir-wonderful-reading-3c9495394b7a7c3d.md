# agent development api aimiaobi 2023 08 01 dir wonderful reading 3c9495394b7a7c3d

本页面汇总了百炼平台“妙读”（Wonderful Reading）解决方案中问答类 API 的核心接口，主要包含基于文档生成推荐问题的 `RunGenerateQuestions` 和针对文章或多模态文件进行深度问答的 `RunDocQa`。这两个接口旨在帮助开发者构建具备智能检索、内容溯源及多模态理解能力的对话式应用，支持从指定文档库、互联网或用户提供的参考内容中提取信息并生成回答。

## 核心功能与接口概览

根据 [妙读-问答类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-qu-5a0fe2aea1cf7b7f.md) 的分类指引，该模块主要提供以下两个关键能力：

1.  **猜你想问 (RunGenerateQuestions)**：输入一个查询词（Query），返回若干相关的推荐问题。适用于引导用户进一步探索内容的场景。
2.  **文档问答 (RunDocQa)**：支持文章问答和多模态文件问答。针对自然语言 Query，在指定范围内给出文字答案，并附带图片、视频片段等多模态资源及详细的溯源信息。

## 关键参数说明

### RunGenerateQuestions - 猜你想问

该接口通过 POST 请求 `/miaodu/stream/runGenerateQuestions` 调用。核心参数如下：

*   **WorkspaceId** (必填): 阿里云百炼业务空间唯一标识。
*   **SessionId** (可选): 对话 ID，用于维持会话上下文。
*   **DocId** (可选): 文档 ID。若未提供 `ReferenceContent`，系统将基于此 ID 提取内容。
*   **ReferenceContent** (可选): 直接传入的文本内容。若不为空，优先级高于 `DocId`。
*   **ModelName** (可选): 自定义模型名称，如 `quanmiao-max`、`quanmiao-plus`。

详细参数定义及返回结构请参考 [RunGenerateQuestions - 猜你想问](../../raw/_short/api-aimiaobi-2023-08-01-rungeneratequestions-7cf400348adb2544.md)。

### RunDocQa - 文档问答

该接口通过 POST 请求 `/miaodu/stream/runDocQA` 调用，支持更复杂的搜索源配置。核心参数包括：

*   **WorkspaceId** (必填): 业务空间 ID。
*   **SearchSource** (必填): 搜索源类型，枚举值包括：
    *   `fromIndexLib`: 基于整个文档库问答。
    *   `fromWeb`: 基于互联网搜索问答。
    *   `fromRefContent`: 基于 `ReferenceContent` 字段问答。
    *   `fromDoc`: 基于指定的 `DocIds` 问答。
*   **Query** (必填): 用户提出的问题。
*   **SessionId** (必填): 对话 ID。
*   **DocIds** (可选): 当 `SearchSource` 为 `fromDoc` 时使用的文档 ID 数组。
*   **CategoryIds** (可选): 过滤目录 ID，仅在 `SearchSource` 为 `fromIndexLib` 时有效。
*   **ConversationContexts** (可选): 历史上下文数组，包含角色（user/assistant）和内容。

更多细节及多模态返回字段解析请参见 [RunDocQa - 文档问答（文章问答/多模态文件问答）](../../raw/_short/api-aimiaobi-2023-08-01-rundocqa-45115fa76b5c8329.md)。

## 使用方式与响应结构

两个接口均采用流式响应机制，返回数据包含 `Header`（状态信息）、`Payload`（业务数据）和 `RequestId`。

*   **RunGenerateQuestions 响应**: `Payload.Output.Content` 字段包含生成的推荐问题列表，通常以换行符分隔。同时返回 `Usage` 对象统计 Token 消耗。
*   **RunDocQa 响应**: `Payload.Output` 结构更为丰富，除了 `Content`（回答文本）外，还包含：
    *   `InterveneContent`: 干预后的回答内容。
    *   `IsReject`: 布尔值，标识是否触发拒识策略。
    *   `MediaUrlList`: 多模态资源列表，包含视频片段时间戳 (`ClipInfos`) 和媒体 URL。
    *   `References`: 溯源信息数组，包含来源标题、URL、发布时间等，确保答案的可验证性。

## 限制与注意事项

> **注意**：关于 `SessionId` 参数的必填性存在差异。在 [RunGenerateQuestions - 猜你想问](../../raw/_short/api-aimiaobi-2023-08-01-rungeneratequestions-7cf400348adb2544.md) 中，`SessionId` 标记为“否”（可选）；而在 [RunDocQa - 文档问答（文章问答/多模态文件问答）](../../raw/_short/api-aimiaobi-2023-08-01-rundocqa-45115fa76b5c8329.md) 中，`SessionId` 标记为“是”（必填）。建议开发者在集成时统一传递 `SessionId` 以确保会话管理的稳定性，并严格遵循各接口最新文档的参数要求。

*   **权限控制**: 调用前需确保 RAM 用户或角色拥有 `aimiaobi:RunGenerateQuestions` 或 `aimiaobi:RunDocQa` 的操作权限。若遇到 HTTP 403 `NoPermission` 错误，请优先检查 `WorkspaceId` 是否正确以及权限策略是否生效。
*   **调试工具**: 推荐使用 OpenAPI Explorer 进行在线调试，可自动生成 SDK 代码示例并处理签名计算。

## 来源文档

- [RunGenerateQuestions - 猜你想问](../../raw/_short/api-aimiaobi-2023-08-01-rungeneratequestions-7cf400348adb2544.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rungeneratequestions)
- [妙读-问答类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-qu-5a0fe2aea1cf7b7f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-reading-question-and-answer-class)
- [RunDocQa - 文档问答（文章问答/多模态文件问答）](../../raw/_short/api-aimiaobi-2023-08-01-rundocqa-45115fa76b5c8329.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundocqa)


