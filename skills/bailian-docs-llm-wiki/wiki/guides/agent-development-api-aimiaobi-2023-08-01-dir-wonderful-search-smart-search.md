# agent development api aimiaobi 2023 08 01 dir wonderful search smart search

AI妙搜（AiMiaoBi）智能搜索模块提供基于大模型的搜索生成能力，支持通用搜索与媒资搜索两种模式。该模块通过多 Agent 协同处理检索结果，实现总结生成、摘编、时间线梳理及新闻要素抽取等功能，并支持接入互联网开放域数据、企业私域知识库及第三方 API 数据源。

## 核心功能与接口概览

智能搜索主要包含以下五个核心接口，分别用于执行搜索生成、查询历史任务及获取详细数据：

| 接口名称 | 功能描述 | 协议/方式 |
| :--- | :--- | :--- |
| **RunSearchGeneration** | 执行搜索生成任务，支持问答式搜索和纯搜索 | HTTP-SSE (流式) |
| **RunSearchSimilarArticles** | 文搜文，根据文章 URL 或标题查找相似文章 | POST |
| **ListSearchTasks** | 查询搜索生成历史任务列表 | GET/POST |
| **ListSearchTaskDialogues** | 查询特定任务下的对话详情列表 | GET/POST |
| **ListSearchTaskDialogueDatas** | 查询对话详情中的具体检索数据（文章、图片等） | GET/POST |

> **注意**：`RunSearchGeneration` 接口采用 HTTP-SSE 协议进行流式返回。由于 OpenAPI 门户目前对 SSE 推理协议兼容性有限，无法直接在门户调试，建议参考 [妙搜最佳实践](https://help.aliyun.com/zh/model-studio/user-guide/best-practices-for-miaosou-api/) 使用 Java 或 Python SDK 进行调用。

## 关键参数说明

### RunSearchGeneration 请求参数

在调用核心搜索生成接口时，需重点关注 `ChatConfig` 和 `SearchParam` 配置。详见 [RunSearchGeneration](../../raw/_short/api-aimiaobi-2023-08-01-runsearchgeneration-9f952fe3b300d756.md)。

*   **WorkspaceId** (必填): 阿里云百炼业务空间 ID。
*   **Prompt**: 用户输入的搜索词。
*   **GenerateTechnology**: 生成技术类型。
    *   `copilotReference`: 问答式搜索（默认），结合检索结果生成答案。
    *   `copilotPrecise`: 纯搜索，侧重召回更多相关知识。
*   **SearchSources**: 搜索源配置数组。
    *   `Code`: 搜索源类型 (`SystemSearch`, `CustomSemanticSearch`, `ThirdSearch`)。
    *   `DatasetName`: 数据集唯一标识。例如内置互联网搜索对应 `QuarkCommonNews`。
*   **MultimodalSearchTypes**: 搜索范围，支持 `text`, `image`, `video` (音频暂未开放)。
*   **SearchModels**: 后处理 Agent 类型，决定生成结果的形态。
    *   `TextGenerate`: 总结生成答案。
    *   `ExcerptGenerate`: 摘编原文语句。
    *   `TimelineGenerate`: 按时间线总结。
    *   `ClusterGenerate`: 聚类分析。
    *   `ExtractNewsElementGenerate`: 抽取新闻要素。
*   **GenerateLevel**: 回答详细程度 (`concise`, `enhance`, `free`, `deepResearch`)。
*   **ModelCustomPromptTemplate**: 自定义 Prompt 模板，必须包含 `{query}` 和 `{content}` 变量。

### ListSearchTaskDialogueDatas 响应结构

该接口用于获取具体的检索素材，返回结构中包含文章、图片、视频等多模态数据。详见 [ListSearchTaskDialogueDatas - 查询搜索生成任务对话详情中数据列表](../../raw/_short/api-aimiaobi-2023-08-01-listsearchtaskdialogueda-b9ade5026d8c596c.md)。

*   **Articles**: 文本搜索结果列表，包含 `Title`, `Content`, `Url`, `PubTime`, `Source` 等字段。
*   **Images/Videos/Audios**: 对应的多模态媒体文件列表，包含 `FileUrl` 和 `MediaType`。
*   **RealtimeSearch**: 标识是否为实时搜索结果。

## 权限与前置条件

调用 AI 妙搜 API 前，需确保账号具备相应权限。主账号默认拥有所有 API 调用权限，子账号需手动授权。

1.  **RAM 控制台授权**：为子账号授予系统策略 `AliyunAiMiaoBiFullAccess`。
2.  **百炼控制台授权**：在主账号或管理员账号下，进入“权限管理”页面，添加目标子账号。

相关权限操作细节可参考 [妙搜-智能搜索](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-search-sma-1ada26f6eb7124e9.md) 中的权限说明章节。

## 限制与注意事项

*   **多模态支持状态**：目前仅支持文本和图片的完整搜索与生成流程。视频搜索已支持，但音频搜索功能标注为“暂未开放”。
*   **SSE 协议限制**：`RunSearchGeneration` 不支持标准 RESTful 同步调用，客户端必须实现 SSE 事件流解析逻辑以接收 `task-started`, `task-finished` 等状态及增量内容。
*   **会话连续性**：通过传入相同的 `TaskId` 可将多次请求关联为同一组对话；若需基于某轮历史对话重新生成或修改数据源，可使用 `OriginalSessionId` 参数加载原始上下文。
*   **阈值设置**：自建语义索引搜索（`CustomSemanticSearch`）支持设置 `SearchTextMinScore` 等相似度阈值（范围 0-1），默认值通常为 0.66，可根据业务需求调整以平衡召回率与准确率。

## 来源文档

- [妙搜-智能搜索](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-search-sma-1ada26f6eb7124e9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-search-smart-search)
- [RunSearchGeneration](../../raw/_short/api-aimiaobi-2023-08-01-runsearchgeneration-9f952fe3b300d756.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runsearchgeneration)
- [ListSearchTasks - 查询妙搜搜索生成历史任务列表](../../raw/_short/api-aimiaobi-2023-08-01-listsearchtasks-3ff96b450681db57.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listsearchtasks)
- [ListSearchTaskDialogues - 查询妙搜搜索生成任务详情列表](../../raw/_short/api-aimiaobi-2023-08-01-listsearchtaskdialogues-f99b815c8643ed2b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listsearchtaskdialogues)
- [ListSearchTaskDialogueDatas - 查询搜索生成任务对话详情中数据列表](../../raw/_short/api-aimiaobi-2023-08-01-listsearchtaskdialogueda-b9ade5026d8c596c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listsearchtaskdialoguedatas)
- [RunSearchSimilarArticles](../../raw/_short/api-aimiaobi-2023-08-01-runsearchsimilararticles-0ba6542b93a5e56d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runsearchsimilararticles)


