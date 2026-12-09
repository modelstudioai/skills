# agent development api aimiaobi 2023 08 01 dir wonderful search smart search

妙搜（AI 妙搜）智能搜索是百炼平台 AiMiaoBi `2023-08-01` 版本下的一组 API，提供通用搜索、媒资搜索及文搜文能力，支持多模态知识检索与多 Agent 后处理（总结生成、摘编、时间线、聚类、新闻要素抽取等）。本文汇总该目录下的 5 个接口：搜索生成、文搜文，以及任务/对话/数据的三级历史查询接口，并说明关键参数、调用方式与权限限制。接口清单见 [妙搜-智能搜索](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-search-sma-1ada26f6eb7124e9.md)。

## 接口总览

| 接口 | 用途 | 协议 | RAM Action |
| --- | --- | --- | --- |
| RunSearchGeneration | 搜索 + 多 Agent 生成（对应妙搜首页搜索生成） | HTTP-SSE | `aimiaobi:RunSearchGeneration` |
| RunSearchSimilarArticles | 文搜文（以文章 URL 找相似文章） | SSE | `aimiaobi:RunSearchSimilarArticles` |
| ListSearchTasks | 查询历史任务列表 | RPC | `aimiaobi:ListSearchTasks` |
| ListSearchTaskDialogues | 查询任务下的对话轮次详情 | RPC | `aimiaobi:ListSearchTaskDialogues` |
| ListSearchTaskDialogueDatas | 查询某轮对话引用的素材数据 | RPC | `aimiaobi:ListSearchTaskDialogueDatas` |

三个 List 接口构成 **Task → Session（对话轮次）→ Data（素材）** 的层级关系：先用 TaskId 查对话列表拿到 SessionId，再用 SessionId 查该轮引用的文章/图片/视频/音频。

## 搜索数据来源

`SearchSources` 中每个搜索源由 `Code` + `DatasetName` 唯一标识，支持三类数据集：

| Code | 说明 | 备注 |
| --- | --- | --- |
| `SystemSearch` | 内置互联网检索 | `DatasetName=QuarkCommonNews`；支持开放域文本、图片，视频暂未开放 |
| `CustomSemanticSearch` | 自建语义（RAG）数据集 | 企业私域知识库，支持文本、图片、视频，语音暂未开放 |
| `ThirdSearch` | 三方 API 数据集 | 直接集成企业自有搜索 API |

> **注意**：[RunSearchGeneration](../../raw/_short/api-aimiaobi-2023-08-01-runsearchgeneration-9f952fe3b300d756.md) 中 `MultimodalSearchTypes` 的文字描述包含 `audio`，但枚举值仅列出 `text`/`image`/`video`；同时语音与互联网视频均标注"暂未开放"。实际可用范围以控制台数据集能力为准，不要依赖 audio 取值。

## RunSearchGeneration 关键参数

请求语法：`POST /quanmiao/aimiaosou/runSearchGeneration`

### 会话控制

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| `WorkspaceId` | 是 | 百炼业务空间 ID（形如 `llm-xxx`） |
| `Prompt` | 否 | 搜索词 |
| `TaskId` | 否 | 不填则自动生成；多次调用传相同 TaskId 表示同一组对话 |
| `OriginalSessionId` | 否 | 非空时基于该轮对话重新生成，会加载原轮参数与搜索结果并替换生成结果，适用于重新生成、换数据源、追加 Agent |

### ChatConfig（生成配置）

- `GenerateTechnology`：`copilotReference`（问答式搜索）/ `copilotPrecise`（纯搜索）。
- `SearchModels`：生成 Agent 列表——`TextGenerate`（总结生成，默认）、`ExcerptGenerate`（原文摘编）、`TimelineGenerate`（时间线总结）、`PreciseSearch`（纯搜索/追问）、`ClusterGenerate`（聚类）、`ExtractNewsElementGenerate`（新闻要素抽取）。
- `GenerateLevel`：回答详细程度，`concise`（默认）/ `enhance` / `free` / `deepResearch`。
- `EnableThinking`：是否开启思考。
- `ExcludeGenerateOptions`：跳过的环节，可取 `think`（query 改写）、`multimodalSearchThink`、`queryRecommend`。
- `ModelCustomPromptTemplate` / `ModelCustomVlPromptTemplate`：自定义总结生成 Prompt（纯文本 / 图文），**必须包含 `{query}` 和 `{content}` 两个变量**。

> **注意**：`GenerateLevel` 的描述列出 4 个取值，但枚举值仅有 `concise` 和 `enhance`；`SearchModels` 描述中的 `PreciseSearch` 也未出现在枚举值中。这些取值可能尚未全量开放，建议先验证再上线。

### SearchParam（检索配置）

- `SearchSources`：搜索源列表（见上表）。
- `MultimodalSearchTypes`：检索范围 `text` / `image` / `video`。
- `SearchTextMinScore` / `SearchImageMinScore` / `SearchVideoMinScore` / `SearchAudioMinScore`：相关性阈值，取值 (0, 1)，**仅对自建数据源生效**。
- 过滤条件：`StartTime` / `EndTime`、`CreateTimeStart` / `CreateTimeEnd`（毫秒时间戳）、`CategoryUuids`、`Tags`、`DocIds` / `DocUuids`、`Extend1~3`。

### AgentContext（上下文）

`BizContext.MultimodalMediaSelection` 用于指定生成参照的数据：`SelectionType=all` 取历史会话全量数据（仅聚类场景），`selected` 取选中的搜索结果；配合 `SessionId` 指定参照会话（目前主要用于媒资搜索的聚类）。

## RunSearchSimilarArticles（文搜文）

请求语法：`POST /quanmiao/aimiaosou/runSearchSimilarArticles`。以一篇文章为输入检索相似文章，必填参数为 `WorkspaceId` 和 `Url`（文章地址），可选 `Title`、`DocType` 及与 RunSearchGeneration 结构一致的 `SearchParam.SearchSources` 过滤条件。详见 [RunSearchSimilarArticles](../../raw/_short/api-aimiaobi-2023-08-01-runsearchsimilararticles-0ba6542b93a5e56d.md)。

返回为 SSE 流式结构：

- `Header.Event`：`task-started` / `task-finished` / `task-failed`；`Header.SessionId`、`Header.TaskId` 用于后续历史查询。
- `Payload.Output.Articles`：相似文章列表（`DocUuid`、`Title`、`Url`、`Summary`、`PubTime`、`Source` 等）。
- `Payload.Usage`：`InputTokens` / `OutputTokens` / `TotalTokens`。

> **注意**：该文档中 `Usage` 字段的描述文字为 ECS 镜像状态说明，属于文档错误，实际含义是 Token 用量统计；示例中 `InputTokens=81`、`OutputTokens=9` 但 `TotalTokens=50`，数值不自洽，仅为占位示例，请勿据此做计费校验。

## 历史查询接口

三个查询接口均为标准分页 RPC，公共返回字段：`PageNumber`、`PageSize`（默认 10）、`TotalCount`、`RequestId`、`Success`、`Code`、`Message`、`HttpStatusCode`。

1. **[ListSearchTasks - 查询妙搜搜索生成历史任务列表](../../raw/_short/api-aimiaobi-2023-08-01-listsearchtasks-3ff96b450681db57.md)**：入参 `WorkspaceId`（必填）、`DialogueTypes`（任务类型过滤，示例值 24）、分页参数；返回 `TaskId`、`TaskName`、`CreateTime`、`UpdateTime`、`Username` 等。
2. **ListSearchTaskDialogues**：入参 `WorkspaceId`（必填）、`TaskId`、分页参数；返回每轮的 `SessionId`、`OriginSessionId`、`Prompt`、`ResponseBodyStr`（完整响应字符串）、`ChatConfig`（当轮生成配置回显）、用户反馈（`Rating`、`Tags`、`Text`、`GoodText`）。
3. **ListSearchTaskDialogueDatas**：入参 `WorkspaceId` 和 `SessionId`（均必填），可选 `TaskId`、`OriginalSessionId`（全量原始素材来源）、`MultimodalSearchType`、`SearchModel`（如 `ClusterGenerate`）、`SearchModelDataValue`（Agent 分类下的数据）、`IncludeContent`（是否返回正文）；返回 `Articles`、`Images`、`Videos`、`Audios` 列表及 `RealtimeSearch` / `SearchType` 标记。

典型串联流程：`RunSearchGeneration` 拿到 `TaskId`/`SessionId` → `ListSearchTaskDialogues` 回放对话与配置 → `ListSearchTaskDialogueDatas` 拉取引用素材（含正文与多模态文件 URL）。

## 使用方式与权限

- **协议限制**：RunSearchGeneration 为 HTTP-SSE 协议，OpenAPI 门户不兼容 SSE，无法在线调试；需通过 SDK 调用，官方提供 **Java（异步 SDK）和 Python** 示例，参见妙搜最佳实践文档。三个 List 接口可在 OpenAPI Explorer 直接调试。
- **前置条件**：开通阿里云百炼；主账号默认拥有全部 API 权限。
- **子账号授权**：默认无权限（AccessForbid），需**同时**完成两处授权：
  1. RAM 控制台授予系统策略 `AliyunAiMiaoBiFullAccess`（或按 Action 自定义策略）；
  2. 百炼控制台「权限管理」页面由主账号/管理员添加该子账号。
- 所有接口的资源类型均为"全部资源"，不支持资源级授权。

## 限制与注意事项

- 常见错误：HTTP 403 `NoPermission`（"You are not authorized to perform this action."），优先检查 `WorkspaceId` 是否正确及双端授权是否完成；更多错误码见 AiMiaoBi 2023-08-01 错误中心。
- 相关性阈值参数仅作用于自建语义数据集，对内置互联网搜索和三方 API 搜索无效。
- 自定义 Prompt 模板缺少 `{query}` 或 `{content}` 变量会导致生成异常，务必保留。
- 多模态能力（互联网视频、语音检索）部分未开放，接入前请以控制台实际支持范围为准。

## 来源文档

- [妙搜-智能搜索](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-search-sma-1ada26f6eb7124e9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-search-smart-search)
- [RunSearchGeneration](../../raw/_short/api-aimiaobi-2023-08-01-runsearchgeneration-9f952fe3b300d756.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runsearchgeneration)
- [ListSearchTasks - 查询妙搜搜索生成历史任务列表](../../raw/_short/api-aimiaobi-2023-08-01-listsearchtasks-3ff96b450681db57.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listsearchtasks)
- [ListSearchTaskDialogueDatas - 查询搜索生成任务对话详情中数据列表](../../raw/_short/api-aimiaobi-2023-08-01-listsearchtaskdialogueda-b9ade5026d8c596c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listsearchtaskdialoguedatas)
- [RunSearchSimilarArticles](../../raw/_short/api-aimiaobi-2023-08-01-runsearchsimilararticles-0ba6542b93a5e56d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runsearchsimilararticles)
- [ListSearchTaskDialogues - 查询妙搜搜索生成任务详情列表](../../raw/_short/api-aimiaobi-2023-08-01-listsearchtaskdialogues-f99b815c8643ed2b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listsearchtaskdialogues)


