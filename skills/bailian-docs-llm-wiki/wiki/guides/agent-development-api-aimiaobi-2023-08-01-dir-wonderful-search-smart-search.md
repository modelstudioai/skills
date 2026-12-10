# agent development api aimiaobi 2023 08 01 dir wonderful search smart search

本页汇总 AiMiaoBi（AI 妙笔）`2023-08-01` 版本下「妙搜-智能搜索」目录的 5 个 OpenAPI，覆盖搜索生成、文搜文以及历史任务/对话/素材的查询能力。接口面向需要在自有应用中集成"检索 + 多 Agent 后处理"的开发者，生成类接口采用 HTTP-SSE 流式协议，查询类接口为标准分页 RPC 风格。完整的接口清单见 [妙搜-智能搜索](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-search-sma-1ada26f6eb7124e9.md)。

## 接口总览

| 接口 | 作用 | 请求方式 / 协议 | RAM Action（访问级别） |
| --- | --- | --- | --- |
| RunSearchGeneration | 搜索生成（通用搜索 / 媒资搜索） | `POST /quanmiao/aimiaosou/runSearchGeneration`，HTTP-SSE | `aimiaobi:RunSearchGeneration`（create） |
| RunSearchSimilarArticles | 文搜文（以文章 URL 找相似文章） | `POST /quanmiao/aimiaosou/runSearchSimilarArticles`，SSE 事件流 | `aimiaobi:RunSearchSimilarArticles`（none） |
| ListSearchTasks | 查询历史任务列表 | 分页查询 | `aimiaobi:ListSearchTasks`（list） |
| ListSearchTaskDialogues | 查询任务下的对话轮次列表 | 分页查询 | `aimiaobi:ListSearchTaskDialogues`（list） |
| ListSearchTaskDialogueDatas | 查询某轮对话引用的素材数据 | 分页查询 | `aimiaobi:ListSearchTaskDialogueDatas`（list） |

所有接口的资源类型均为「全部资源（`*`）」，不支持资源级授权，也无条件关键字与关联操作。

## 支持的能力与数据来源

根据 [RunSearchGeneration](../../raw/_short/api-aimiaobi-2023-08-01-runsearchgeneration-9f952fe3b300d756.md)，搜索生成分两类场景：

- **通用搜索**：对数据集知识做语义检索（RAG），再由多 Agent 后处理，支持总结生成、原文摘编、时间线总结等。
- **媒资搜索**：全文检索、应搜尽搜，召回更多相关知识，后处理支持聚类、新闻要素抽取等。

支持三类搜索源（`SearchParam.SearchSources[].Code`）：

| Code | 含义 | DatasetName 说明 |
| --- | --- | --- |
| `SystemSearch` | 内置互联网检索 | 固定 `QuarkCommonNews`；支持开放域文本、图片，视频暂未开放 |
| `CustomSemanticSearch` | 自建语义（RAG）数据集 | 页面数据集名称，如 `4cb0eda3fad841758262dbe8d61191`；支持文本、图片、视频，语音暂未开放 |
| `ThirdSearch` | 三方 API 数据集 | 集成企业自有搜索 API |

`Code` 与 `DatasetName` 两个字段共同唯一标识一个搜索源，实际调用时必传。

多模态搜索范围 `MultimodalSearchTypes`：`text`（文档）、`image`（图片）、`video`（视频）、`audio`（音频）。

## 关键参数

### RunSearchGeneration

顶层参数：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `WorkspaceId` | string | 是 | 百炼业务空间 ID，如 `llm-xxx` |
| `Prompt` | string | 否 | 搜索词 |
| `TaskId` | string | 否 | 会话任务标识；不传由系统生成，多次调用传相同值即归为同一组对话 |
| `OriginalSessionId` | string | 否 | 非空时基于该轮对话重新生成，会加载原轮参数与搜索结果并替换生成结果；适用于重新生成、换数据源、追加 Agent |
| `ChatConfig` | object | 否 | 会话/生成配置 |
| `AgentContext` / `BizContext` | object | 否 | Agent 上下文 / 业务上下文 |

`ChatConfig` 常用字段：

- `GenerateTechnology`：`copilotReference`（问答式搜索）、`copilotPrecise`（纯搜索）。
- `SearchModels`：后处理 Agent 列表——`TextGenerate`（总结生成，默认）、`ExcerptGenerate`（原文语句回答）、`TimelineGenerate`（时间线总结）、`PreciseSearch`（纯搜索/追问）、`ClusterGenerate`（聚类）、`ExtractNewsElementGenerate`（新闻要素抽取）。
- `GenerateLevel`：回答详细程度，`concise`（简洁，默认）、`enhance`（增强）、`free`（自由）、`deepResearch`（研究）。
- `EnableThinking`：是否开启思考。
- `ExcludeGenerateOptions`：跳过的环节，`think`（query 改写）、`multimodalSearchThink`（多模态搜索思考）、`queryRecommend`（query 推荐）。
- `ModelCustomPromptTemplate` / `ModelCustomVlPromptTemplate`：纯文本 / 图文总结生成的自定义 [prompt](prompt.md) 模板，**必须包含 `{query}` 与 `{content}` 两个变量**。

`SearchParam` 常用字段：

- `SearchSources`：搜索源列表（见上表）。
- `MultimodalSearchTypes`：搜索范围。
- `SearchTextMinScore` / `SearchImageMinScore` / `SearchVideoMinScore` / `SearchAudioMinScore`：召回阈值，取值区间 (0, 1)，**仅对自建数据源生效**。
- 过滤条件：`StartTime` / `EndTime`（内容时间）、`CreateTimeStart` / `CreateTimeEnd`（入库时间，毫秒时间戳）、`CategoryUuids`、`Tags`、`DocIds`、`DocUuids`、`Extend1~3`。

`BizContext.MultimodalMediaSelection` 用于指定生成参照的数据：`SelectionType=all` 取历史会话全量数据（仅聚类场景），`selected` 取 `textSearchResult` 中选中的数据；配合 `SessionId` 指定参照会话（目前主要用于媒资搜索的聚类）。

> **注意**：文档中部分参数的「描述」与「枚举值」列表不一致——`GenerateLevel` 描述含 `free`、`deepResearch`，但枚举仅列出 `concise`、`enhance`；`SearchModels` 描述含 `PreciseSearch`，枚举中缺失；`MultimodalSearchTypes` 描述含 `audio`，枚举中缺失。以描述为准做联调时建议先小流量验证，或参考妙搜最佳实践文档确认当前实际可用取值。

### RunSearchSimilarArticles

文搜文接口参数更精简（见 [RunSearchSimilarArticles](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products/ai-quan-miao-development-document/amb-api-reference/api-aimiaobi-2023-08-01-runsearchsimilararticles.md)）：

- `WorkspaceId`（必填）、`Url`（必填，作为相似度基准的文章地址）。
- `Title`、`DocType`（如 `html`）可选，用于补充文章元信息。
- `ChatConfig.SearchParam`：与 RunSearchGeneration 结构基本一致，额外支持 `DocTypes`，并可为搜索源填写 `Name`（展示名，非必选）。

返回为 SSE 事件包结构：

- `Header`：`Event`（`task-started` / `task-finished` / `task-failed`）、`ErrorCode`、`ErrorMessage`、`SessionId`、`TaskId`。
- `Payload.Output`：`Text`（生成文本）、`Articles[]`（`DocUuid`、`DocId`、`Title`、`Url`、`Source`、`PubTime`、`Summary`、`SearchSourceName`、`Tags` 等）。
- `Payload.Usage`：`InputTokens`、`OutputTokens`、`TotalTokens`。

> **注意**：该文档中 `Usage` 字段的描述文字为"镜像是否已经运行在 ECS 实例中"，明显是模板串文，与 Token 用量语义无关；示例中 `InputTokens=81`、`OutputTokens=9` 但 `TotalTokens=50` 也不自洽。请以字段名语义（Token 计数）为准。

### 查询类接口

- [ListSearchTasks - 查询妙搜搜索生成历史任务列表](../../raw/_short/api-aimiaobi-2023-08-01-listsearchtasks-3ff96b450681db57.md)：入参 `WorkspaceId`（必填）、`DialogueTypes`（任务类型，示例 `24`）、`PageNumber`、`PageSize`（默认 10）；返回 `TaskId`、`TaskName`、`DialogueType`、`Username`、`CreateTime`、`UpdateTime` 及分页字段。
- [ListSearchTaskDialogues - 查询妙搜搜索生成任务详情列表](../../raw/_short/api-aimiaobi-2023-08-01-listsearchtaskdialogues-f99b815c8643ed2b.md)：按 `TaskId` 拉取轮次，返回 `SessionId`、`OriginSessionId`、`Prompt`、`ResponseBodyStr`、`Rating`/`Tags`/`Text`/`GoodText`（用户反馈）以及该轮完整的 `ChatConfig`，可用于回放或作为 `OriginalSessionId` 重新生成。
- [ListSearchTaskDialogueDatas - 查询搜索生成任务对话详情中数据列表](../../raw/_short/api-aimiaobi-2023-08-01-listsearchtaskdialogueda-b9ade5026d8c596c.md)：`WorkspaceId` 与 `SessionId` 必填；`OriginalSessionId` 指定全量原始素材来源，`SessionId` 指定参考素材来源；可用 `Query`、`MultimodalSearchType`、`SearchModel`（如 `ClusterGenerate`）、`SearchModelDataValue`（Agent 分类下的具体数据，如某个聚类簇）过滤，`IncludeContent=true` 返回正文。返回 `Articles`、`Images`、`Videos`、`Audios` 四类列表及 `RealtimeSearch`、`SearchType`。

> **注意**：ListSearchTaskDialogues 与 ListSearchTaskDialogueDatas 中 `TaskId` 的说明沿用了 RunSearchGeneration 的"默认无需填写，系统将自动生成"，但在这两个查询接口中它实际是过滤条件，不会生成新任务。另外 ListSearchTaskDialogues 的 `ResponseBodyStr` 声明为 string，示例却给出对象 `{}`，解析时需按字符串处理并做兼容。

## 使用方式

### 1. 开通与授权

1. 登录百炼控制台，确认百炼处于开通可用状态。
2. 主账号默认拥有全部 API 调用权限。
3. 子账号默认无权限（`AccessForbid`），需**同时**完成两处授权：
   - RAM 控制台授予内置策略 `AliyunAiMiaoBiFullAccess`（或自定义策略，Action 使用上表中的 `aimiaobi:*`）；
   - 由主账号或百炼管理员在百炼控制台「权限管理」页面「添加用户」加入该子账号。

### 2. 调用生成类接口（SSE）

- RunSearchGeneration 为 http-sse 协议，**OpenAPI 门户/Explorer 无法直接调试 SSE 接口**，需通过 SDK 调用；官方提供 Java、Python SDK 示例，Java 建议使用异步版 SDK（`java-async-tea`）。
- 查询类接口（ListSearchTasks / ListSearchTaskDialogues / ListSearchTaskDialogueDatas）可在 OpenAPI Explorer 中直接调试并生成 SDK 代码。

### 3. 典型集成链路

```text
RunSearchGeneration(Prompt, ChatConfig, SearchParam)
   └─ SSE 流中获取 TaskId / SessionId
        ├─ ListSearchTasks(WorkspaceId)                 # 历史任务列表
        ├─ ListSearchTaskDialogues(TaskId)              # 某任务的各轮对话与 ChatConfig
        └─ ListSearchTaskDialogueDatas(SessionId, ...)  # 该轮引用的文章/图片/视频/语音素材
RunSearchGeneration(OriginalSessionId=上一轮 SessionId)  # 重新生成 / 换数据源 / 追加 Agent
RunSearchSimilarArticles(Url)                            # 以文找文，独立链路
```

多轮对话通过复用 `TaskId` 串联；聚类场景需先用 `SearchModels=["ClusterGenerate"]` 生成，再用 `ListSearchTaskDialogueDatas` 的 `SearchModel=ClusterGenerate` + `SearchModelDataValue` 取指定簇的素材。

## 限制与注意事项

- **多模态开放范围**：互联网数据集的视频、语义数据集的语音标注为"暂未开放"，`audio` 相关阈值与枚举可能尚不可用。
- **阈值仅对自建数据源生效**：`Search*MinScore` 对 `SystemSearch`、`ThirdSearch` 无效。
- **搜索源标识**：`Code` 与 `DatasetName` 必须成对传入；内置互联网搜索固定为 `SystemSearch` + `QuarkCommonNews`。
- **自定义 [prompt](prompt.md) 模板**：缺少 `{query}` 或 `{content}` 变量会导致模板不可用；建议保留拒识文案约定（中文"根据已知信息无法回答。"）。
- **分页**：查询类接口 `PageSize` 默认 10，需结合 `TotalCount` 自行翻页。
- **错误处理**：`403 NoPermission`（You are not authorized to perform this action.）通常先检查 `WorkspaceId` 是否正确，其次检查 RAM + 百炼控制台双重授权；其余错误码见 AiMiaoBi `2023-08-01` 错误中心。
- **文档一致性**：RunSearchSimilarArticles 的 RAM 访问级别标为 `none`（其余生成接口为 `create`），授权时按 Action 名配置即可，不必依赖访问级别字段。

## 来源文档

- [妙搜-智能搜索](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-search-sma-1ada26f6eb7124e9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-search-smart-search)
- [RunSearchGeneration](../../raw/_short/api-aimiaobi-2023-08-01-runsearchgeneration-9f952fe3b300d756.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runsearchgeneration)
- [ListSearchTasks - 查询妙搜搜索生成历史任务列表](../../raw/_short/api-aimiaobi-2023-08-01-listsearchtasks-3ff96b450681db57.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listsearchtasks)
- [ListSearchTaskDialogues - 查询妙搜搜索生成任务详情列表](../../raw/_short/api-aimiaobi-2023-08-01-listsearchtaskdialogues-f99b815c8643ed2b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listsearchtaskdialogues)
- [ListSearchTaskDialogueDatas - 查询搜索生成任务对话详情中数据列表](../../raw/_short/api-aimiaobi-2023-08-01-listsearchtaskdialogueda-b9ade5026d8c596c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listsearchtaskdialoguedatas)
- [RunSearchSimilarArticles](../../raw/_short/api-aimiaobi-2023-08-01-runsearchsimilararticles-0ba6542b93a5e56d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runsearchsimilararticles)


