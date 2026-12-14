# agent development api aimiaobi 2023 08 01 dir wonderful reading generate class

妙读（Wonderful Reading）生成类 API 旨在为开发者提供基于文档、书籍及多源内容的智能处理能力，涵盖摘要生成、导读提取、脑图构建、风格改写及评论预测等功能。该系列接口支持多语言输入输出，并允许通过自定义 Prompt 和模型参数灵活控制生成结果的结构与风格。

## 核心功能概览

根据 [妙读-生成类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ge-0afcf55a498d626e.md) 目录索引，主要包含以下八种生成能力：

| API 名称 | 功能描述 | 适用场景 |
| :--- | :--- | :--- |
| **RunMultiDocIntroduction** | 多文档聚合摘要 | 针对多篇文档/视频/URL 生成总分结构摘要及关键要点。 |
| **RunDocBrainmap** | 文档脑图生成 | 针对文章或书生成三级脑图，支持控制节点数量与字数。 |
| **RunDocIntroduction** | 文档导读 | 生成全文总结、关键要点及章节速览（分段摘要）。 |
| **RunDocSummary** | 文档摘要 | 仅生成文章的全文总结内容。 |
| **RunDocWashing** | 文本改写 | 将文章转换为指定文体风格（如小红书、新闻、公文等）。 |
| **RunBookIntroduction** | 书籍导读 | 抽取书籍内容概要、结构化卖点及热词信息。 |
| **RunBookBrainmap** | 书籍脑图 | 专门针对书籍内容生成结构化脑图。 |
| **RunCommentGeneration** | 客户之声预测 | 基于文章内容预测用户评论，支持情感倾向与长度分布控制。 |

> **注意**：若仅需对单篇文章进行全文总结，建议使用 `RunDocSummary`；若需要包含章节结构的详细导读，请使用 `RunDocIntroduction`。两者在返回结构和处理逻辑上存在差异，详见 [RunDocIntroduction - 文档导读](../../raw/_short/api-aimiaobi-2023-08-01-rundocintroduction-10faef44b834783f.md)。

## 通用请求规范

所有妙读生成类 API 均遵循阿里云百炼的标准调用规范：

*   **请求方法**：通常为 `POST`。
*   **路径前缀**：大部分流式接口以 `/miaodu/stream/` 开头，部分非流式或特定功能接口可能使用 `/quanmiao/aimiaobi/` 前缀（如 `RunDocWashing` 和 `RunCommentGeneration`）。
*   **鉴权方式**：需在 RAM 权限策略中授予对应的 Action 权限（例如 `aimiaobi:RunMultiDocIntroduction`），访问级别多为 `get` 或 `write`，资源类型通常为全部资源 `*`。
*   **调试工具**：建议通过 OpenAPI Explorer 直接运行接口以自动生成 SDK 代码示例，避免手动计算签名。

## 关键参数详解

### 1. 基础必填参数
几乎所有接口都需要以下参数来定位业务空间和会话上下文：
*   `WorkspaceId` (string, 必填): 阿里云百炼业务空间唯一标识。
*   `SessionId` (string, 必填/选填): 对话 ID，用于关联上下文。部分接口如 `RunDocWashing` 将其设为可选。
*   `DocId` / `DocIds` (string/array, 必填): 待处理的文档 ID。对于多文档接口，需传入数组。

### 2. 内容与模型控制
*   `ModelName` / `ModelId` (string, 选填): 指定使用的模型，常见值为 `quanmiao-max` 或 `quanmiao-plus`。不同接口参数名略有差异，需注意区分。
*   `referenceContent` / `SourceMaterial` / `RecommendContent` (string, 选填): 直接传入文本内容。**优先级通常高于 DocId**。若此字段不为空，系统将忽略 DocId 而直接使用传入的文本进行处理。
*   `Prompt` / `SummaryPrompt` / `KeyPointPrompt` (string, 选填): 自定义提示词，用于控制输出的语言、格式或侧重点（例如：“请简明扼要”、“用英文输出”）。

### 3. 特定功能参数
*   **脑图类 (`RunDocBrainmap`, `RunBookBrainmap`)**:
    *   `NodeNumber`: 控制第二级节点的数量。
    *   `WordNumber`: 控制叶子节点的字数限制。
    *   `CleanCache`: 布尔值，是否清理之前的缓存结果。
*   **改写类 (`RunDocWashing`)**:
    *   `WritingTypeName`: 目标文体类型（如“小红书文体”、“专业新闻文体”）。
    *   `WritingTypeRefDoc`: 文体示例文章，若提供则优先按此示例风格改写。
*   **评论预测类 (`RunCommentGeneration`)**:
    *   `NumComments`: 生成的评论条数。
    *   `Type`: JSON 对象，定义评论类型分布（如 emotion, opinion, interaction 等及其权重）。
    *   `Sentiment`: JSON 对象，定义情感倾向分布（positive, neutral, negative）。
    *   `LengthRange`: JSON 对象，定义评论长度分布（short, medium, long）。

## 响应结构与注意事项

### 流式响应特征
多数接口采用 SSE (Server-Sent Events) 流式返回。响应体中包含 `Header` 和 `Payload` 两部分：
*   `Header.Event`: 指示当前事件状态，如 `task-started`, `finished`, `task-failed` 等。
*   `Payload.Output`: 包含实际生成内容。
    *   摘要/导读类：包含 `Summary`, `KeyPoints`, `Introductions` 等字段。
    *   脑图类：`Content` 字段通常为 JSON 字符串格式的树状结构。
    *   改写/评论类：`Text` 字段包含生成的纯文本内容。
*   `Usage`: 记录 Token 消耗情况，包括 `InputTokens`, `OutputTokens`, `TotalTokens`。

### 错误处理
常见错误码为 `403 NoPermission`，通常由 `WorkspaceId` 赋值错误或 RAM 权限不足引起。开发者应检查业务空间 ID 的有效性以及账号是否具备对应 API 的调用权限。

> **注意**：在 [RunDocBrainmap](../../raw/_short/api-aimiaobi-2023-08-01-rundocbrainmap-dc8e5bb64d710c98.md) 和 [RunBookBrainmap](../../raw/_short/api-aimiaobi-2023-08-01-runbookbrainmap-6df4d57ebb0aa70e.md) 中，`ResponseFormat` 参数虽列出但描述为空或示例值为 0，建议在集成时先测试默认行为，确认是否需要显式设置该参数以获取特定格式的输出。

## 来源文档

- [妙读-生成类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ge-0afcf55a498d626e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-reading-generate-class)
- [RunMultiDocIntroduction - 多文档聚合摘要](../../raw/_short/api-aimiaobi-2023-08-01-runmultidocintroduction-1aa5a5e92698ff45.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runmultidocintroduction)
- [RunDocBrainmap](../../raw/_short/api-aimiaobi-2023-08-01-rundocbrainmap-dc8e5bb64d710c98.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundocbrainmap)
- [RunDocIntroduction - 文档导读](../../raw/_short/api-aimiaobi-2023-08-01-rundocintroduction-10faef44b834783f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundocintroduction)
- [RunDocSummary - 文档摘要](../../raw/_short/api-aimiaobi-2023-08-01-rundocsummary-747d3826b5a072aa.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundocsummary)
- [RunBookIntroduction](../../raw/_short/api-aimiaobi-2023-08-01-runbookintroduction-187585ee56810a9d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runbookintroduction)
- [RunDocWashing - 改写](../../raw/_short/api-aimiaobi-2023-08-01-rundocwashing-c04c4d4024297e9e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundocwashing)
- [RunBookBrainmap](../../raw/_short/api-aimiaobi-2023-08-01-runbookbrainmap-6df4d57ebb0aa70e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runbookbrainmap)
- [RunCommentGeneration - 客户之声预测](../../raw/_short/api-aimiaobi-2023-08-01-runcommentgeneration-14291096fd211b29.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runcommentgeneration)


