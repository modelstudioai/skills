# agent development api aimiaobi 2023 08 01 dir wonderful search smart search

妙搜-智能搜索是百炼平台 AiMiaoBi（API 版本 `2023-08-01`）下的搜索生成能力集合，对应妙搜首页的搜索入口。它支持通用搜索（语义检索 + 多 agent 后处理）与媒资搜索（全文检索 + 聚类/新闻要素抽取），并提供任务、对话、素材数据的查询接口以及文搜文能力。本页汇总该目录下的 5 个 API 及其关键参数、调用方式与限制。

## 接口总览

完整清单见 [妙搜-智能搜索](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-search-sma-1ada26f6eb7124e9.md)。

| API | 用途 | RAM Action / 访问级别 |
| --- | --- | --- |
| RunSearchGeneration | 搜索生成主接口（SSE 流式） | `aimiaobi:RunSearchGeneration` / create |
| RunSearchSimilarArticles | 文搜文，按文章 URL 找相似文章 | `aimiaobi:RunSearchSimilarArticles` / none |
| ListSearchTasks | 查询历史任务列表 | `aimiaobi:ListSearchTasks` / list |
| ListSearchTaskDialogues | 查询某任务下的对话轮次列表 | `aimiaobi:ListSearchTaskDialogues` / list |
| ListSearchTaskDialogueDatas | 查询某轮对话引用的素材数据 | `aimiaobi:ListSearchTaskDialogueDatas` / list |

所有接口的资源类型均为「全部资源」，不支持资源级授权，无条件关键字与关联操作。

## 核心接口：RunSearchGeneration

请求语法：`POST /quanmiao/aimiaosou/runSearchGeneration`。协议为 **http-sse**，返回流式事件而非一次性 JSON。详见 [RunSearchGeneration](../../raw/_short/api-aimiaobi-2023-08-01-runsearchgeneration-9f952fe3b300d756.md)。

### 搜索数据来源

通过 `ChatConfig.SearchParam.SearchSources` 指定，`Code` + `DatasetName` 两个字段共同唯一标识一个搜索源：

| Code | 含义 | 说明 |
| --- | --- | --- |
| `SystemSearch` | 系统内置互联网检索 | `DatasetName=QuarkCommonNews`；支持开放域文本、图片 |
| `CustomSemanticSearch` | 自建语义（RAG）数据集 | 企业私域知识库，支持文本、图片、视频 |
| `ThirdSearch` | 三方 API 数据集 | 直接集成企业自有搜索 API |

> **注意**：文档中「视频」（内置互联网数据集）与「语音」（语义数据集）标注为**暂未开放**，但 `MultimodalSearchTypes` 的描述里又列出了 `audio`，且枚举值仅含 `image`/`text`/`video`。以实际接口返回为准，不要依赖 audio 与内置视频检索。

### 关键参数

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `WorkspaceId` | string | 是 | 百炼业务空间 ID |
| `Prompt` | string | 否 | 搜索词 |
| `TaskId` | string | 否 | 会话任务标识，留空自动生成；复用同一 TaskId 表示同组对话 |
| `OriginalSessionId` | string | 否 | 基于某轮历史对话重新生成（换数据源、加 agent、重跑） |
| `ChatConfig.GenerateTechnology` | string | 否 | `copilotReference` 问答式搜索 / `copilotPrecise` 纯搜索 |
| `SearchParam.MultimodalSearchTypes` | array | 否 | `text` / `image` / `video` |
| `SearchParam.SearchTextMinScore` 等 | number | 否 | 文本/图片/视频/语音召回阈值，取值 (0,1)，**仅自建数据源生效** |
| `SearchParam.StartTime` / `EndTime` | integer | 否 | 内容时间范围（毫秒时间戳） |
| `SearchParam.CreateTimeStart` / `CreateTimeEnd` | integer | 否 | 入库创建时间范围 |
| `SearchParam.CategoryUuids` / `Tags` / `DocIds` / `DocUuids` / `Extend1~3` | array/string | 否 | 类目、标签、文档、扩展字段过滤 |
| `SearchModels` | array | 否 | 后处理 agent 类型，见下表 |
| `GenerateLevel` | string | 否 | 回答详细程度 |
| `EnableThinking` | boolean | 否 | 是否开启思考 |
| `ExcludeGenerateOptions` | array | 否 | 跳过 `think`（query 改写）、`multimodalSearchThink`、`queryRecommend` |
| `ModelCustomPromptTemplate` | string | 否 | 纯文本总结 [prompt](prompt.md) 模板，**必须包含 `{query}` 和 `{content}`** |
| `ModelCustomVlPromptTemplate` | string | 否 | 图文（VL）总结 [prompt](prompt.md) 模板，同样必须含 `{query}`、`{content}` |
| `AgentContext.BizContext.MultimodalMediaSelection` | object | 否 | 参照数据来源：`SelectionType=all`（历史会话全量，仅聚类场景）或 `selected`（取 textSearchResult 中选中数据），配合 `SessionId` |

**SearchModels（后处理 agent）**

- `TextGenerate`：总结生成答案（默认）
- `ExcerptGenerate`：用原文语句回答（摘编）
- `TimelineGenerate`：按时间线总结
- `PreciseSearch`：纯搜索（追问）
- `ClusterGenerate`：聚类（媒资场景）
- `ExtractNewsElementGenerate`：抽取新闻要素

> **注意**：`SearchModels` 描述中列出 `PreciseSearch`，但枚举值列表未包含它；`GenerateLevel` 描述给出 `concise`/`enhance`/`free`/`deepResearch` 四档，枚举值却只有 `concise`/`enhance`。这两处描述与枚举不一致，`free`、`deepResearch`、`PreciseSearch` 可能尚未开放或文档滞后，接入前建议实测确认。

## 文搜文：RunSearchSimilarArticles

请求语法：`POST /quanmiao/aimiaosou/runSearchSimilarArticles`。给定一篇文章地址，召回相似文章。参数结构复用 `ChatConfig.SearchParam.SearchSources` 及各类过滤字段，另有 `Title`、`DocType`（如 `html`）。

- **必填**：`WorkspaceId`、`Url`（文章地址）。
- 返回为 SSE 结构：`Header.Event` 取 `task-started` / `task-finished` / `task-failed`，`Header.SessionId`、`Header.TaskId` 用于后续查询；`Payload.Output.Text` 为生成文本，`Payload.Output.Articles[]` 为召回文章（含 `DocUuid`、`Title`、`Url`、`Summary`、`PubTime`、`Source`、`SearchSourceName` 等）；`Payload.Usage` 给出 `InputTokens`/`OutputTokens`/`TotalTokens`。
- 常见错误：HTTP 403 `NoPermission` —「You are not authorized to perform this action.」，优先检查 `WorkspaceId` 赋值与授权。

完整字段见 [RunSearchSimilarArticles](../../raw/_short/api-aimiaobi-2023-08-01-runsearchsimilararticles-0ba6542b93a5e56d.md)。

> **注意**：该文档 `Usage` 字段的描述文字为「镜像是否已经运行在 ECS 实例中……instance/none」，明显是从其他产品文档误拷贝，与其子字段 Token 统计无关，忽略即可。另外示例中 `InputTokens=81`、`OutputTokens=9` 而 `TotalTokens=50`，数值不自洽，仅为占位示例。

## 查询类接口

三个 List 接口均为普通 HTTP 请求，可在 OpenAPI Explorer 直接调试，分页参数统一为 `PageNumber`（当前页）+ `PageSize`（默认 10），响应统一带 `RequestId`、`Success`、`Code`、`Message`、`HttpStatusCode`、`TotalCount`。

### ListSearchTasks

按 `WorkspaceId`（必填）拉取历史任务，可用 `DialogueTypes` / `DialogueType`（示例值 `24`）过滤任务类型。返回 `TaskId`、`TaskName`、`CreateTime`、`UpdateTime`、`DialogueType`、`Username`。参见 [ListSearchTasks - 查询妙搜搜索生成历史任务列表](../../raw/_short/api-aimiaobi-2023-08-01-listsearchtasks-3ff96b450681db57.md)。

### ListSearchTaskDialogues

按 `TaskId` 拉取该任务下的对话轮次，返回 `SessionId`、`OriginSessionId`、`Prompt`、`ResponseBodyStr`（响应结果字符串）、`CreateTime`、`DialogueType`，以及用户反馈字段 `Rating`（如 `thumbsUp`）、`Tags`、`Text`、`GoodText`。`ChatConfig` 回显本轮的 `GenerateTechnology`、`SearchSources`、`SearchModels`、`GenerateLevel`、`EndToEnd` 等配置，便于复现或重跑。

### ListSearchTaskDialogueDatas

拉取某轮对话引用的原始素材，是构建引用展示、二次聚类的数据来源。

- 必填：`WorkspaceId`、`SessionId`（参考素材来源）。
- 可选：`OriginalSessionId`（全量原始素材来源）、`TaskId`、`Query`、`MultimodalSearchType`（如 `text`）、`SearchModel`（如 `ClusterGenerate`）、`SearchModelDataValue`（agent 分类下的具体数据，如某个聚类簇）、`IncludeContent`（是否返回正文）、分页参数。
- 返回：`RealtimeSearch`、`SearchType`（如 `realtime`）、`Articles[]`（`Title`/`Content`/`Summary`/`Url`/`Source`/`Author`/`PubTime`/`DocId`/`DocUuid`/`DocType`/`CategoryUuid`/`Extend1~3`/`MultimodalMedias[]`），以及独立的 `Images[]`、`Videos[]`、`Audios[]`（均含 `MediaId`、`FileUrl`）。

字段明细见 [ListSearchTaskDialogueDatas - 查询搜索生成任务对话详情中数据列表](../../raw/_short/api-aimiaobi-2023-08-01-listsearchtaskdialogueda-b9ade5026d8c596c.md)。

> **注意**：`ListSearchTaskDialogues` 返回字段名为 `OriginSessionId`，而 `RunSearchGeneration` 与 `ListSearchTaskDialogueDatas` 的入参名为 `OriginalSessionId`。串联调用时需做字段名映射，不要直接透传。

## 使用方式

典型链路：

1. 调用 `RunSearchGeneration` 发起搜索生成，从 SSE 流中拿到 `TaskId` 与 `SessionId`。
2. 需要历史回溯时：`ListSearchTasks` → `ListSearchTaskDialogues`（拿 `SessionId`）→ `ListSearchTaskDialogueDatas`（拿素材）。
3. 需要重跑或换数据源时，把上一步的 `SessionId` 作为 `OriginalSessionId` 传回 `RunSearchGeneration`，会加载原轮参数与搜索结果并替换生成结果。
4. 需要在某轮结果上做聚类时，通过 `AgentContext.BizContext.MultimodalMediaSelection` 指定 `SelectionType` 与 `SessionId`（`all` 仅聚类场景支持）。

**调用与调试限制**

- `RunSearchGeneration` 为 SSE 协议，OpenAPI 门户不兼容 SSE，**无法在 OpenAPI Explorer 直接调试**；请使用 SDK（官方提供 Java、Python 示例，Java 需使用异步 SDK `java-async-tea`），参考「妙搜最佳实践」文档。
- 三个 List 接口可在 OpenAPI Explorer 直接运行并自动生成 SDK 示例。

**权限前置条件**

- 确认阿里云百炼已开通。
- 主账号默认拥有全部 API 权限。
- 子账号默认无权限（`AccessForbid`），必须**同时**完成两处授权：
  1. RAM 控制台授予内置策略 `AliyunAiMiaoBiFullAccess`（或自定义策略中声明对应 `aimiaobi:*` Action）；
  2. 百炼控制台「权限管理」页面由主账号/管理员添加该子账号。

只做其中一处会导致调用失败，排查 403 时请两边都检查。

## 其他注意事项

- 所有接口的 `WorkspaceId` 均为必填，取值来自百炼业务空间，不是 AppId。
- 阈值类参数（`SearchTextMinScore` 等）只对 `CustomSemanticSearch` 自建数据源生效，对内置互联网搜索无效。
- 自定义 [prompt](prompt.md) 模板缺少 `{query}` 或 `{content}` 变量会导致模板不可用，务必保留。
- 错误码统一查阅 AiMiaoBi 2023-08-01 的错误中心；示例响应中的 `Code: "NoData"` 与 `Message: "success"` 为文档占位值，不代表真实成功语义，判断成败请以 `Success` 与 `HttpStatusCode` 为准。

## 来源文档

- [妙搜-智能搜索](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-search-sma-1ada26f6eb7124e9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-search-smart-search)
- [ListSearchTasks - 查询妙搜搜索生成历史任务列表](../../raw/_short/api-aimiaobi-2023-08-01-listsearchtasks-3ff96b450681db57.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listsearchtasks)
- [RunSearchGeneration](../../raw/_short/api-aimiaobi-2023-08-01-runsearchgeneration-9f952fe3b300d756.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runsearchgeneration)
- [ListSearchTaskDialogueDatas - 查询搜索生成任务对话详情中数据列表](../../raw/_short/api-aimiaobi-2023-08-01-listsearchtaskdialogueda-b9ade5026d8c596c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listsearchtaskdialoguedatas)
- [ListSearchTaskDialogues - 查询妙搜搜索生成任务详情列表](../../raw/_short/api-aimiaobi-2023-08-01-listsearchtaskdialogues-f99b815c8643ed2b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listsearchtaskdialogues)
- [RunSearchSimilarArticles](../../raw/_short/api-aimiaobi-2023-08-01-runsearchsimilararticles-0ba6542b93a5e56d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runsearchsimilararticles)


