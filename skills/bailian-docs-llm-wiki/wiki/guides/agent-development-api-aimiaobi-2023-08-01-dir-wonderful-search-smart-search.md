# agent development api aimiaobi 2023 08 01 dir wonderful search smart search

AI妙搜（AiMiaoBi）智能搜索模块提供基于大模型的搜索生成能力，支持通用搜索、媒资搜索及多模态知识检索。该模块通过 SSE 协议实现[流式输出](../concepts/streaming-output.md)，涵盖从任务发起、历史查询到结果数据获取的全链路 API，适用于构建具备深度理解与生成能力的智能问答或内容聚合应用。

## 核心功能与接口概览

智能搜索模块主要包含以下五个核心接口，分别对应不同的业务场景：

| 接口名称 | 功能描述 | 适用场景 |
| :--- | :--- | :--- |
| **RunSearchGeneration** | 搜索生成主接口 | 执行实时搜索并生成答案，支持总结、摘编、时间线等后处理。 |
| **ListSearchTasks** | 查询历史任务列表 | 获取用户过往的搜索会话记录，用于历史回溯或管理。 |
| **ListSearchTaskDialogues** | 查询任务详情列表 | 获取特定任务下的对话轮次信息，包括输入、配置及反馈。 |
| **ListSearchTaskDialogueDatas** | 查询对话数据列表 | 获取单轮对话中检索到的原始文章、图片、视频等多模态素材。 |
| **RunSearchSimilarArticles** | 文搜文相似推荐 | 基于给定文章 URL 查找相似内容，常用于相关推荐场景。 |

详细的功能定义与接口列表可参考 [妙搜-智能搜索](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-search-sma-1ada26f6eb7124e9.md)。

## 关键参数说明 (RunSearchGeneration)

`RunSearchGeneration` 是核心生成接口，其请求参数决定了搜索范围、生成策略及数据来源。以下是开发者需重点关注的参数：

### 1. 基础必填项
*   **WorkspaceId**: 阿里云百炼业务空间 ID，所有接口调用均需携带。

### 2. 搜索源配置 (`SearchSources`)
支持三种类型的数据集，通过 `Code` 和 `DatasetName` 唯一标识：
*   **SystemSearch**: 内置互联网检索（如 `QuarkCommonNews`），支持开放域文本、图片搜索。
*   **CustomSemanticSearch**: 自建语义索引（RAG），支持企业私域知识库（文本、图片、视频）。
*   **ThirdSearch**: 三方 API 数据集，集成企业自有搜索服务。

> **注意**：部分多模态能力（如音频、视频搜索）在文档中标注为“暂未开放”，实际调用时请以控制台最新状态为准。

### 3. 生成策略 (`GenerateTechnology` & `SearchModels`)
*   **GenerateTechnology**:
    *   `copilotReference`: 问答式搜索（默认），结合搜索结果生成自然语言回答。
    *   `copilotPrecise`: 纯搜索模式，侧重召回结果而非生成长文本。
*   **SearchModels**: 指定后处理 Agent 类型，可选值包括：
    *   `TextGenerate`: 总结生成答案。
    *   `ExcerptGenerate`: 摘编原文语句。
    *   `TimelineGenerate`: 按时间线总结。
    *   `ClusterGenerate`: 聚类分析。
    *   `ExtractNewsElementGenerate`: 抽取新闻要素。

### 4. 高级控制参数
*   **Prompt**: 用户输入的搜索词或问题。
*   **TaskId**: 会话任务唯一标识。若传入相同 TaskId，系统会将多次请求视为同一组连续对话，保持上下文连贯。
*   **MultimodalSearchTypes**: 限定搜索模态，可选 `text`, `image`, `video`。
*   **SearchMinScore**: 针对自建数据源的相似度阈值（0-1），用于过滤低相关性结果。

更多参数细节及枚举值定义，请参阅 [RunSearchGeneration](../../raw/_short/api-aimiaobi-2023-08-01-runsearchgeneration-9f952fe3b300d756.md)。

## 使用方式与协议限制

### 1. 通信协议
*   **SSE (Server-Sent Events)**: `RunSearchGeneration` 和 `RunSearchSimilarArticles` 采用 HTTP-SSE 协议进行流式响应。这意味着客户端需要建立长连接以接收逐步生成的 Token 或事件片段。
*   **RESTful JSON**: `ListSearchTasks` 等查询类接口采用标准的 POST/GET 请求，返回完整 JSON 结构。

### 2. SDK 调用建议
由于 OpenAPI 门户对 SSE 协议的调试支持有限，官方强烈建议使用 Java 或 Python SDK 进行集成。SDK 封装了签名计算、连接管理及流式解析逻辑。
*   **Java SDK**: 推荐使用异步 Tea SDK。
*   **Python SDK**: 支持同步与异步调用。

### 3. 权限配置
子账号调用 API 前必须完成双重授权：
1.  **RAM 控制台**: 授予 `AliyunAiMiaoBiFullAccess` 或自定义策略（Action 如 `aimiaobi:RunSearchGeneration`）。
2.  **百炼控制台**: 在权限管理页面添加子账号至目标 Workspace。

## 数据查询与管理

对于已完成的搜索任务，可通过以下接口获取结构化数据，便于前端展示或二次分析：

*   **获取任务列表**: 调用 `ListSearchTasks`，传入 `WorkspaceId`，可分页获取历史任务 ID、创建时间及任务类型。
*   **获取对话详情**: 调用 `ListSearchTaskDialogues`，传入 `TaskId`，可获取每一轮对话的 Prompt、ResponseBodyStr（原始响应字符串）及用户反馈（点赞/点踩）。
*   **获取检索素材**: 调用 `ListSearchTaskDialogueDatas`，传入 `SessionId`，可获取该轮对话中实际召回的文章列表（含标题、URL、摘要、发布时间）及多模态媒体资源（图片/视频 URL）。此接口是还原“引用来源”的关键，详见 [ListSearchTaskDialogueDatas - 查询搜索生成任务对话详情中数据列表](../../raw/_short/api-aimiaobi-2023-08-01-listsearchtaskdialogueda-b9ade5026d8c596c.md)。

## 注意事项与最佳实践

1.  **超时处理**: SSE 流式响应可能持续较长时间，客户端需设置合理的读取超时时间，并处理网络中断后的重连逻辑。
2.  **Token 消耗监控**: `RunSearchSimilarArticles` 等接口的返回中包含 `Usage` 字段（InputTokens, OutputTokens），建议在业务层记录以便成本核算。
3.  **错误码排查**: 常见错误 `403 NoPermission` 通常由 WorkspaceId 错误或 RAM 权限未生效导致；`AccessForbid` 则明确指向子账号未授权。
4.  **版本兼容性**: 当前 API 版本为 `2023-08-01`。随着模型迭代，部分枚举值（如新的 SearchModel 类型）可能会动态增加，建议定期查阅官方变更历史。

## 来源文档

- [妙搜-智能搜索](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-search-sma-1ada26f6eb7124e9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-search-smart-search)
- [RunSearchGeneration](../../raw/_short/api-aimiaobi-2023-08-01-runsearchgeneration-9f952fe3b300d756.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runsearchgeneration)
- [ListSearchTasks - 查询妙搜搜索生成历史任务列表](../../raw/_short/api-aimiaobi-2023-08-01-listsearchtasks-3ff96b450681db57.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listsearchtasks)
- [ListSearchTaskDialogues - 查询妙搜搜索生成任务详情列表](../../raw/_short/api-aimiaobi-2023-08-01-listsearchtaskdialogues-f99b815c8643ed2b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listsearchtaskdialogues)
- [ListSearchTaskDialogueDatas - 查询搜索生成任务对话详情中数据列表](../../raw/_short/api-aimiaobi-2023-08-01-listsearchtaskdialogueda-b9ade5026d8c596c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listsearchtaskdialoguedatas)
- [RunSearchSimilarArticles](../../raw/_short/api-aimiaobi-2023-08-01-runsearchsimilararticles-0ba6542b93a5e56d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runsearchsimilararticles)


