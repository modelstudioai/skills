# agent development api aimiaobi 2023 08 01 dir wonderful search smart search

本页汇总百炼「AI 妙搜 - 智能搜索」（AiMiaoBi 2023-08-01 版本）目录下的 5 个 API，覆盖搜索生成、文搜文以及历史任务/对话/素材的查询能力。核心生成接口 [RunSearchGeneration](../../raw/_short/api-aimiaobi-2023-08-01-runsearchgeneration-9f952fe3b300d756.md) 采用 HTTP-SSE 流式协议，支持通用搜索与媒资搜索、多模态检索与多 agent 后处理；其余 List 类接口为普通同步请求，用于回溯会话与素材。

## 接口清单

| 接口 | 用途 | 协议 | RAM Action / 访问级别 |
| --- | --- | --- | --- |
| RunSearchGeneration | 搜索生成（通用搜索 / 媒资搜索） | POST `/quanmiao/aimiaosou/runSearchGeneration`，HTTP-SSE | `aimiaobi:RunSearchGeneration` / create |
| RunSearchSimilarArticles | 文搜文（按文章 URL 找相似文章） | POST `/quanmiao/aimiaosou/runSearchSimilarArticles`，SSE 响应结构 | `aimiaobi:RunSearchSimilarArticles` / none |
| ListSearchTasks | 查询历史任务列表 | 同步 | `aimiaobi:ListSearchTasks` / list |
| ListSearchTaskDialogues | 查询某任务下的对话轮次列表 | 同步 | `aimiaobi:ListSearchTaskDialogues` / list |
| ListSearchTaskDialogueDatas | 查询某轮对话的素材（文章/图片/视频/语音）列表 | 同步 | `aimiaobi:ListSearchTaskDialogueDatas` / list |

目录索引见 [妙搜-智能搜索](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-search-sma-1ada26f6eb7124e9.md)。所有接口的资源类型均为「全部资源」，不支持资源级授权。

## 支持的能力与数据源

### 搜索模式

- **通用搜索**：对数据集知识做语义检索（RAG），再由多 agent 后处理（总结生成、摘编、时间线总结等）。
- **媒资搜索**：全文检索、应搜尽搜，召回更多相关知识，后处理支持聚类、新闻要素抽取等。

### 搜索源（SearchSources）

`Code` + `DatasetName` 两个字段共同唯一标识一个搜索源，二者需同时传入。

| Code | 含义 | 说明 |
| --- | --- | --- |
| `SystemSearch` | 系统内置互联网检索 | `DatasetName=QuarkCommonNews`；支持开放域文本、图片，视频暂未开放 |
| `CustomSemanticSearch` | 自建语义（RAG）索引 | 企业私域知识库，支持文本、图片、视频，语音暂未开放 |
| `ThirdSearch` | 三方 API 搜索 | 直接集成企业自有搜索 API |

### 生成 agent（SearchModels）

| 取值 | 含义 |
| --- | --- |
| `TextGenerate` | 总结生成答案（默认） |
| `ExcerptGenerate` | 用原文语句回答（摘编） |
| `TimelineGenerate` | 按时间线总结 |
| `PreciseSearch` | 纯搜索（追问） |
| `ClusterGenerate` | 聚类 |
| `ExtractNewsElementGenerate` | 抽取新闻要素 |

> **注意**：`SearchModels` 的文字描述包含 `PreciseSearch`，但同文档的「枚举值」列表中未列出该项；`GenerateLevel` 描述给出 `concise/enhance/free/deepResearch` 四档，枚举值却只有 `concise/enhance`。以枚举值为保守取值范围，`free`、`deepResearch`、`PreciseSearch` 是否可用请以实际服务端返回为准。

## 关键参数

### RunSearchGeneration

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `WorkspaceId` | string | 是 | 百炼业务空间 ID，如 `llm-xxx` |
| `Prompt` | string | 否 | 搜索词 |
| `TaskId` | string | 否 | 会话任务标识，不传由系统生成；**后续请求传相同 TaskId 即视为同一组对话** |
| `OriginalSessionId` | string | 否 | 非空时基于该轮对话重新生成，会加载原轮参数与搜索结果并替换生成结果；适用于重新生成、换数据源、追加 agent |
| `ChatConfig.GenerateTechnology` | string | 否 | `copilotReference`（问答式搜索）/ `copilotPrecise`（纯搜索） |
| `ChatConfig.SearchModels` | array | 否 | 生成 agent 列表，见上表 |
| `ChatConfig.GenerateLevel` | string | 否 | 回答详细程度，默认 `concise` |
| `ChatConfig.EnableThinking` | boolean | 否 | 是否开启思考 |
| `ChatConfig.ExcludeGenerateOptions` | array | 否 | 跳过的环节：`think`（query 改写）、`multimodalSearchThink`、`queryRecommend` |
| `SearchParam.SearchSources` | array\<object\> | 否 | 搜索源列表（`Code` + `DatasetName`） |
| `SearchParam.MultimodalSearchTypes` | array | 否 | 搜索范围：`text` / `image` / `video`（描述中另提及 `audio`） |
| `SearchParam.SearchTextMinScore` 等 | number | 否 | 文本/图片/视频/语音相似度阈值，取值 (0,1)，**仅自建数据源生效** |
| `SearchParam.StartTime` / `EndTime` | integer | 否 | 内容时间范围（毫秒时间戳） |
| `SearchParam.CreateTimeStart` / `CreateTimeEnd` | integer | 否 | 入库创建时间范围（时间戳） |
| `SearchParam.CategoryUuids` / `Tags` / `DocIds` / `DocUuids` / `Extend1~3` | array/string | 否 | 类目、标签、文档 ID、扩展字段过滤 |
| `ModelCustomPromptTemplate` | string | 否 | 纯文本总结生成 prompt 模板，**必须包含 `{query}`、`{content}` 变量** |
| `ModelCustomVlPromptTemplate` | string | 否 | 图文（VL）总结生成 prompt 模板，同样必须包含 `{query}`、`{content}` |
| `AgentContext.BizContext.MultimodalMediaSelection` | object | 否 | 指定生成参照数据：`SelectionType=all`（取历史会话全量，仅聚类场景）/ `selected`（取 `textSearchResult` 中选中数据），配合 `SessionId` 使用 |

> **注意**：`MultimodalSearchTypes` 描述列出 `audio`，但枚举值仅 `image/text/video`；同时接入说明明确「互联网视频、私域语音暂未开放」。传 `audio`/`video` 前请确认对应数据集已开放该模态。

### RunSearchSimilarArticles（文搜文）

- 必填：`WorkspaceId`、`Url`（待检索的文章地址）。
- 可选：`Title`、`DocType`（如 `html`）、`ChatConfig`、`SearchParam`（搜索源、类目、标签、时间范围、`DocIds`/`DocUuids`/`DocTypes` 等，结构与 RunSearchGeneration 一致）。
- 返回为 SSE 结构：`Header.Event` 取值 `task-started` / `task-finished` / `task-failed`，`Header.SessionId`、`Header.TaskId` 用于后续追溯；`Payload.Output.Text` 为生成文本，`Payload.Output.Articles[]` 为相似文章（含 `DocUuid`、`DocId`、`Title`、`Url`、`Summary`、`PubTime`、`Source`、`SearchSourceName` 等）；`Payload.Usage` 给出 Token 用量。

> **注意**：该文档中 `Usage` 字段的描述文案误写为「镜像是否已经运行在 ECS 实例中」，属文档串写，实际含义为 Token 用量统计；示例中 `InputTokens=81`、`OutputTokens=9` 而 `TotalTokens=50` 也不自洽，请勿以示例数值做计费推算。

### List 类接口

- [ListSearchTasks - 查询妙搜搜索生成历史任务列表](../../raw/_short/api-aimiaobi-2023-08-01-listsearchtasks-3ff96b450681db57.md)：入参 `WorkspaceId`（必填）、`DialogueTypes`、`PageNumber`、`PageSize`（默认 10）；返回 `TaskId`、`TaskName`、`CreateTime`、`UpdateTime`、`DialogueType`、`Username`。
- [ListSearchTaskDialogues - 查询妙搜搜索生成任务详情列表](../../raw/_short/api-aimiaobi-2023-08-01-listsearchtaskdialogues-f99b815c8643ed2b.md)：入参 `WorkspaceId`（必填）、`TaskId`、分页；返回每轮的 `SessionId`、`OriginSessionId`、`Prompt`、`ResponseBodyStr`、`Rating`（如 `thumbsUp`）、`Text`（用户反馈）、`GoodText`，以及回填的 `ChatConfig`（`GenerateTechnology`、`SearchParam`、`SearchModels`、`GenerateLevel`、`EndToEnd`）。
- [ListSearchTaskDialogueDatas - 查询搜索生成任务对话详情中数据列表](../../raw/_short/api-aimiaobi-2023-08-01-listsearchtaskdialogueda-b9ade5026d8c596c.md)：入参 `WorkspaceId`、`SessionId`（**必填**，参考素材来源）、`OriginalSessionId`（全量原始素材来源）、`TaskId`、`Query`、`MultimodalSearchType`、`SearchModel`（如 `ClusterGenerate`）、`SearchModelDataValue`（agent 分类下的数据，如某个聚类簇）、`IncludeContent`、分页；返回 `Articles[]`（含 `Content`、`Summary`、`DocUuid`、`DocId`、`MultimodalMedias[]`）、`Images[]`、`Videos[]`、`Audios[]`，以及 `RealtimeSearch`、`SearchType`。

## 使用方式

### 1. 前置开通与授权

1. 登录百炼控制台，确认百炼处于开通可用状态。
2. 主账号默认拥有全部 API 权限。
3. 子账号默认无权限（`AccessForbid`），需**同时**完成两处授权：
   - RAM 控制台授予内置策略 `AliyunAiMiaoBiFullAccess`（或自定义策略中声明对应 `aimiaobi:*` Action）；
   - 由主账号或百炼管理员在百炼控制台「权限管理」页面「添加用户」加入该子账号。

### 2. 调用生成接口（SSE）

- RunSearchGeneration 为 http-sse 协议，需按流式方式消费响应，逐事件读取生成结果。
- 官方提供 **Java / Python SDK** 调用示例，参见文档中链接的「妙搜最佳实践」；Java 异步 SDK 请从 OpenAPI SDK 中心获取最新版本（`AiMiaoBi` / `2023-08-01` / `java-async-tea`）。

> **注意**：文档「调试」章节称可在 OpenAPI Explorer 直接运行接口，但「接入说明」明确指出 OpenAPI 门户当前不兼容 SSE 推理协议、无法直接调试。生成类接口请以 SDK/HTTP 流式调用为准，OpenAPI Explorer 仅适合 List 类同步接口。

### 3. 典型编排流程

```text
RunSearchGeneration(Prompt, SearchSources, SearchModels)
   → 记录返回的 TaskId / SessionId
   → ListSearchTasks            # 找历史任务
   → ListSearchTaskDialogues(TaskId)   # 找具体轮次 SessionId / OriginSessionId
   → ListSearchTaskDialogueDatas(SessionId, SearchModel, SearchModelDataValue)  # 取素材
   → RunSearchGeneration(OriginalSessionId=...)  # 换数据源 / 追加 agent / 重新生成
```

多轮对话通过复用 `TaskId` 串联；重新生成或增量生成通过 `OriginalSessionId` 复用上一轮搜索结果，避免重复检索。聚类场景下若要对历史会话全量素材再生成，使用 `MultimodalMediaSelection.SelectionType=all` 并指定来源 `SessionId`。

## 限制与注意事项

- **阈值仅对自建数据源生效**：`SearchTextMinScore` / `SearchImageMinScore` / `SearchVideoMinScore` / `SearchAudioMinScore` 对 `SystemSearch`、`ThirdSearch` 无效。
- **搜索源标识必须成对**：只传 `Code` 或只传 `DatasetName` 无法唯一定位数据源；内置互联网搜索固定为 `SystemSearch` + `QuarkCommonNews`。
- **自定义 prompt 模板约束**：必须包含 `{query}` 与 `{content}` 占位符，否则模板无法正确渲染；建议在模板中显式写入拒识文案（如「根据已知信息无法回答。」）以降低幻觉。
- **模态开放范围**：互联网视频、私域语音标注为「暂未开放」，但返回结构中已预留 `Videos`、`Audios` 字段，客户端解析需容忍空数组。
- **分页默认值**：List 类接口 `PageSize` 默认 10，需自行翻页读取 `TotalCount`。
- **常见错误码**：`403 NoPermission`（`You are not authorized to perform this action.`）通常由 `WorkspaceId` 赋值错误或子账号未完成双重授权导致；其余错误码见 AiMiaoBi 2023-08-01 错误中心。
- **响应判定**：List 类接口以 `Success` / `Code` / `HttpStatusCode` 判定结果（示例中 `Code=NoData` 与 `Message=success` 并存，属示例取值不严谨），请以 `Success` 与 `HttpStatusCode` 为准；SSE 接口以 `Header.Event=task-failed` 及 `Header.ErrorCode/ErrorMessage` 判定失败。

## 来源文档

- [RunSearchGeneration](../../raw/_short/api-aimiaobi-2023-08-01-runsearchgeneration-9f952fe3b300d756.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runsearchgeneration)
- [ListSearchTaskDialogueDatas - 查询搜索生成任务对话详情中数据列表](../../raw/_short/api-aimiaobi-2023-08-01-listsearchtaskdialogueda-b9ade5026d8c596c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listsearchtaskdialoguedatas)
- [RunSearchSimilarArticles](../../raw/_short/api-aimiaobi-2023-08-01-runsearchsimilararticles-0ba6542b93a5e56d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runsearchsimilararticles)
- [ListSearchTaskDialogues - 查询妙搜搜索生成任务详情列表](../../raw/_short/api-aimiaobi-2023-08-01-listsearchtaskdialogues-f99b815c8643ed2b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listsearchtaskdialogues)
- [ListSearchTasks - 查询妙搜搜索生成历史任务列表](../../raw/_short/api-aimiaobi-2023-08-01-listsearchtasks-3ff96b450681db57.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listsearchtasks)
- [妙搜-智能搜索](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-search-sma-1ada26f6eb7124e9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-search-smart-search)


