# agent development api aimiaobi 2023 08 01 dir wonderful reading other

本文档汇总了百炼平台“妙读”解决方案中用于文档处理与智能阅读辅助的三个核心 API：文档翻译、文档智能卡片及书籍智能卡片。这些接口旨在通过 AI 能力提升用户在阅读长文档或书籍时的效率，支持多语言互译以及基于内容的自动打标与摘要生成。开发者可通过统一的流式接口调用这些功能，实现个性化的阅读体验增强。

## 支持的模型与功能

该组 API 主要服务于“妙读”场景下的内容理解与转化需求，具体功能如下：

*   **文档翻译 ([RunDocTranslation - 文档翻译](../../raw/_short/api-aimiaobi-2023-08-01-rundoctranslation-31e4461fd87a5ffb.md))**：提供中英文及其他多种语言的互译能力。支持指定翻译方向（如 `toChinese`, `toEnglish` 等），并可针对特定文档 ID 或推荐内容进行翻译。
*   **文档智能卡片 ([RunDocSmartCard - 文档智能卡片](../../raw/_short/api-aimiaobi-2023-08-01-rundocsmartcard-0237f0e317daae40.md))**：针对用户划选的文字或指定的对话上下文，自动生成包含标题和标签的卡片笔记。该功能有助于快速提取文档关键信息并建立知识关联。
*   **书籍智能卡片 ([RunBookSmartCard - 书籍智能卡片](../../raw/_short/api-aimiaobi-2023-08-01-runbooksmartcard-35cbe00c12792058.md))**：专为书籍阅读场景设计，基于文档 ID 和会话 ID 生成书籍内容的智能摘要卡片，输出结构化的标题与标签数组。

所有接口均支持自定义模型名称，目前可选模型包括 `quanmiao-max` 和 `quanmiao-plus`，开发者可根据性能与成本需求进行选择。

## 关键参数说明

尽管三个接口的业务逻辑不同，但它们共享部分基础请求参数，且均采用 POST 方式调用流式接口。

| 参数名 | 类型 | 必填 | 描述 | 备注 |
| :--- | :--- | :--- | :--- | :--- |
| `WorkspaceId` | string | 是 | 阿里云百炼业务空间唯一标识 | 需确保当前 RAM 用户拥有该空间的权限 |
| `SessionId` | string | 是 | 对话 ID | 用于维持上下文状态 |
| `DocId` | string | 视情况而定 | 文档 ID | `RunDocTranslation` 中为可选；`RunDocSmartCard` 和 `RunBookSmartCard` 中为必填 |
| `TransType` | string | 否 | 翻译方式 | 仅适用于 `RunDocTranslation`，枚举值包括 `toChinese`, `toEnglish` 等 |
| `RecommendContent` | string | 否 | 要翻译的内容 | 仅适用于 `RunDocTranslation`，若未提供则可能依赖 `DocId` |
| `Prompt` | string | 否 | 提示词 | 仅适用于 `RunDocSmartCard`，可用于定制卡片生成的风格或重点 |
| `ModelName` | string | 否 | 模型名称 | 默认使用系统配置，可显式指定 `quanmiao-max` 或 `quanmiao-plus` |

> **注意**：在 [RunDocTranslation - 文档翻译](../../raw/_short/api-aimiaobi-2023-08-01-rundoctranslation-31e4461fd87a5ffb.md) 中，`DocId` 为非必填项，而在其他两个智能卡片接口中为必填项。调用时请根据具体业务场景确认是否已上传或关联了有效的文档 ID。

## 使用方式与响应结构

### 请求语法
所有接口均采用流式 HTTP POST 请求，路径格式统一为 `/miaodu/stream/<action>`。例如：
```text
POST /miaodu/stream/runDocTranslation HTTP/1.1
```

### 响应结构
返回数据通常包含 `Header`（元数据）、`Payload`（业务数据）和 `RequestId`。
*   **Header**: 包含 `ErrorCode`、`Event`（如 `task-started`, `finished`）、`TaskId` 和 `TraceId`。
*   **Payload.Output**: 
    *   对于翻译接口，`Content` 字段返回翻译后的文本。
    *   对于智能卡片接口，`Content` 返回卡片标题，`Tags` 返回标签数组。
*   **Usage**: 记录 Token 消耗情况，包括 `InputTokens`、`OutputTokens` 和 `TotalTokens`。

### 调试建议
建议在 OpenAPI Explorer 中直接运行接口以验证签名计算和参数格式，成功后可自动生成 SDK 代码示例。授权操作对应的 Action 分别为 `aimiaobi:RunDocTranslation`、`aimiaobi:RunDocSmartCard` 和 `aimiaobi:RunBookSmartCard`，访问级别均为 `get`（读取）。

## 限制与注意事项

1.  **权限校验**：若返回 HTTP 403 错误码 `NoPermission`，请优先检查 `WorkspaceId` 是否正确赋值，以及当前调用的 RAM 用户或角色是否被授予了对应的 `aimiaobi:*` 权限。
2.  **缓存控制**：在 [RunDocTranslation - 文档翻译](../../raw/_short/api-aimiaobi-2023-08-01-rundoctranslation-31e4461fd87a5ffb.md) 中提供了 `CleanCache` 参数，设置为 `true` 时可清除当前缓存，适用于需要强制重新翻译的场景。
3.  **流式处理**：由于接口返回类型为流式（Stream），客户端需正确处理 SSE（Server-Sent Events）或分块传输编码，监听 `Event` 字段的变化以判断任务状态（如从 `task-started` 到 `finished`）。
4.  **Token 计费**：每次调用都会产生 Token 消耗，请在应用层做好用量监控，特别是对于高频调用的智能卡片生成场景。

## 来源文档

- [RunDocTranslation - 文档翻译](../../raw/_short/api-aimiaobi-2023-08-01-rundoctranslation-31e4461fd87a5ffb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundoctranslation)
- [RunDocSmartCard - 文档智能卡片](../../raw/_short/api-aimiaobi-2023-08-01-rundocsmartcard-0237f0e317daae40.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundocsmartcard)
- [RunBookSmartCard - 书籍智能卡片](../../raw/_short/api-aimiaobi-2023-08-01-runbooksmartcard-35cbe00c12792058.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runbooksmartcard)
- [妙读-其他](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ot-d7e0b4044ca76ee3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-reading-other)


