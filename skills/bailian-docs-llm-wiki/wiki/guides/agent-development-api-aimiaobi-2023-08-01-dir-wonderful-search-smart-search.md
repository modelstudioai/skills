# agent development api aimiaobi 2023 08 01 dir wonderful search smart search

妙搜-智能搜索是 AiMiaoBi（API 版本 `2023-08-01`）下的搜索生成能力集合，对应百炼控制台妙搜首页的搜索入口，支持通用语义搜索与媒资全文检索，并可对召回结果做多 Agent 后处理（总结、摘编、时间线、聚类、新闻要素抽取）。本目录共 5 个接口：2 个执行类（SSE 流式）+ 3 个历史查询类（普通 JSON），详见 [妙搜-智能搜索](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-search-sma-1ada26f6eb7124e9.md)。

## 接口一览

| 接口 | 用途 | 协议 / 访问级别 |
| --- | --- | --- |
| `RunSearchGeneration` | 搜索 + 多 Agent 生成（通用搜索 / 媒资搜索） | HTTP-SSE，`create` |
| `RunSearchSimilarArticles` | 文搜文（按文章 URL 找相似文章） | SSE，`none`（未标注） |
| `ListSearchTasks` | 分页查询历史任务列表 | JSON，`list` |
| `ListSearchTaskDialogues` | 分页查询某任务下的对话轮次详情 | JSON，`list` |
| `ListSearchTaskDialogueDatas` | 查询某轮对话引用的素材数据（文章/图片/视频/语音） | JSON，`list` |

请求路径示例：

```text
POST /quanmiao/aimiaosou/runSearchGeneration      HTTP/1.1
POST /quanmiao/aimiaosou/runSearchSimilarArticles HTTP/1.1
```

三个 List 接口未在文档中给出 REST 路径，可直接用 OpenAPI Explorer 调试并生成 SDK 代码。

## 搜索数据来源

`SearchSources` 中每个元素由 `Code` + `DatasetName` 唯一标识一个搜索源：

| Code | 含义 | DatasetName |
| --- | --- | --- |
| `SystemSearch` | 内置互联网检索数据集 | 固定 `QuarkCommonNews` |
| `CustomSemanticSearch` | 自建语义（RAG）数据集，企业私域知识库 | 页面数据集名称，如 `4cb0eda3fad841758262dbe8d61191` |
| `ThirdSearch` | 三方 API 数据集，集成企业自有搜索接口 | 自定义数据集标识 |

> **注意**：[RunSearchGeneration](../../raw/_short/api-aimiaobi-2023-08-01-runsearchgeneration-9f952fe3b300d756.md) 明确说明互联网数据集的视频、语义数据集的语音「暂未开放」，但参数枚举与返回结构中已存在 `video` / `audio` / `Audios` 字段。以接入说明为准，不要依赖尚未开放的模态。

## RunSearchGeneration 关键参数

### 顶层

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `WorkspaceId` | string | 是 | 百炼业务空间 ID，形如 `llm-xxx` |
| `Prompt` | string | 否 | 搜索词 |
| `TaskId` | string | 否 | 会话任务标识；不传自动生成，多次调用传同一值即归为同一组对话 |
| `OriginalSessionId` | string | 否 | 基于某轮历史对话重新生成（加载原参数与搜索结果并替换生成结果），适用于重生成、换数据源、追加 Agent |
| `ChatConfig` | object | 否 | 会话配置，见下 |
| `AgentContext.BizContext.MultimodalMediaSelection` | object | 否 | 用户选中的多模态素材；`SelectionType=all`（取历史全量，仅聚类场景）/ `selected`（取 `textSearchResult` 中的数据） |

### ChatConfig

- `GenerateTechnology`：`copilotReference`（问答式搜索）/ `copilotPrecise`（纯搜索）。
- `SearchModels`：后处理 Agent 列表 —— `TextGenerate`（总结生成，默认）、`ExcerptGenerate`（原文语句回答）、`TimelineGenerate`（时间线总结）、`PreciseSearch`（纯搜索/追问）、`ClusterGenerate`（聚类）、`ExtractNewsElementGenerate`（新闻要素抽取）。
- `GenerateLevel`：回答详细程度，描述列出 `concise`（默认）/ `enhance` / `free` / `deepResearch`。
- `EnableThinking`：是否开启思考。
- `ExcludeGenerateOptions`：跳过的环节，`think`（query 改写）、`multimodalSearchThink`、`queryRecommend`。
- `ModelCustomPromptTemplate` / `ModelCustomVlPromptTemplate`：自定义总结生成 prompt（纯文本 / 图文），**必须包含 `{query}` 和 `{content}` 两个变量**。

> **注意**：`GenerateLevel` 的文字描述含 `free`、`deepResearch`，但同页「枚举值」只列了 `concise`、`enhance`；`SearchModels` 描述含 `PreciseSearch`，枚举值中同样缺失。SDK 强类型枚举可能不接受这些值，接入前请以实际 SDK/服务端校验为准。

### SearchParam

- 时间过滤：`StartTime` / `EndTime`（内容时间）、`CreateTimeStart` / `CreateTimeEnd`（入库时间），均为毫秒时间戳。
- 模态范围：`MultimodalSearchTypes` = `text` / `image` / `video`（`audio` 仅在描述中出现）。
- 相关性阈值：`SearchTextMinScore`、`SearchImageMinScore`、`SearchVideoMinScore`、`SearchAudioMinScore`，取值 (0,1)，**仅对自建数据源生效**。
- 精确筛选：`CategoryUuids`、`Tags`、`DocIds`、`DocUuids`、`Extend1~3`。

## RunSearchSimilarArticles

用于「文搜文」：给定一篇文章地址，召回相似文章。

- 必填：`WorkspaceId`、`Url`（文章地址）；可选 `Title`、`DocType`（如 `html`）。
- `ChatConfig.SearchParam` 结构与 `RunSearchGeneration` 基本一致，额外支持 `DocTypes`，搜索源对象可带非必填的 `Name`。
- 返回为 SSE 结构：`Header.Event` 取 `task-started` / `task-finished` / `task-failed`，`Header.SessionId`、`Header.TaskId` 用于后续查询；`Payload.Output.Text` 为生成文本，`Payload.Output.Articles[]` 为召回文章（`DocUuid`、`Title`、`Url`、`Summary`、`PubTime`、`Source` 等）；`Payload.Usage` 给出 Token 统计。

> **注意**：该接口文档中 `Usage` 字段的描述文案误写为「镜像是否已经运行在 ECS 实例中」，属模板串档，实际含义为 Token 用量。另外示例里 `InputTokens=81`、`OutputTokens=9` 而 `TotalTokens=50`，示例数值不自洽，勿据此推算计费。

## 历史数据查询链路

三个 List 接口构成「任务 → 对话轮次 → 素材」的下钻链路，均以 `WorkspaceId` 必填、`PageNumber` / `PageSize`（默认 10）分页：

1. [ListSearchTasks - 查询妙搜搜索生成历史任务列表](../../raw/_short/api-aimiaobi-2023-08-01-listsearchtasks-3ff96b450681db57.md)：可按 `DialogueTypes` / `DialogueType`（示例值 `24`）过滤，返回 `TaskId`、`TaskName`、`CreateTime`、`UpdateTime`、`Username`。
2. `ListSearchTaskDialogues`：传 `TaskId` 拿到每轮的 `SessionId`、`OriginSessionId`、`Prompt`、`ResponseBodyStr`、`Rating`（点赞点踩）、`Tags` / `Text` / `GoodText`（用户反馈），以及回显的 `ChatConfig`（含 `GenerateTechnology`、`SearchModels`、`GenerateLevel`、`EndToEnd`）。
3. [ListSearchTaskDialogueDatas - 查询搜索生成任务对话详情中数据列表](../../raw/_short/api-aimiaobi-2023-08-01-listsearchtaskdialogueda-b9ade5026d8c596c.md)：**`SessionId` 必填**（参考素材来源），`OriginalSessionId` 表示全量原始素材来源；可用 `Query`、`MultimodalSearchType`、`SearchModel`（如 `ClusterGenerate`）、`SearchModelDataValue`（聚类分组）过滤，`IncludeContent=true` 才返回正文。返回 `Articles[]`（含 `Content`、`MultimodalMedias`）以及独立的 `Images` / `Videos` / `Audios` 列表，并有 `RealtimeSearch`、`SearchType`（如 `realtime`）标识。

典型用法：把步骤 2 拿到的 `SessionId` 回填到 `RunSearchGeneration.OriginalSessionId`，即可在同一批搜索结果上换 Agent 或改数据源重新生成。

## 使用方式与权限

- **协议**：`RunSearchGeneration` 为 HTTP-SSE，OpenAPI 门户无法直接调试该推理协议；请使用 Java / Python SDK，参考官方「妙搜最佳实践」文档，Java 异步 SDK 需取最新版本。三个 List 接口可在 OpenAPI Explorer 直接调试。
- **前置条件**：阿里云百炼已开通且可用。
- **主账号**：默认拥有全部 API 权限。
- **子账号**：默认 `AccessForbid`，必须**同时**完成两处授权：
  1. RAM 控制台授予系统策略 `AliyunAiMiaoBiFullAccess`（或自定义策略，Action 如 `aimiaobi:RunSearchGeneration`）；
  2. 百炼控制台「权限管理」页面由主账号/管理员**添加用户**加入该子账号。
- 所有接口的资源类型均为「全部资源」，不支持资源级授权，无关联操作与条件关键字。

## 限制与注意事项

- 阈值参数只对自建语义数据源生效，内置互联网搜索不受 `Search*MinScore` 影响。
- `SelectionType=all` 仅支持聚类场景，其他 Agent 需用 `selected`。
- 自定义 prompt 模板缺少 `{query}` 或 `{content}` 会导致生成异常，务必保留占位符。
- 常见错误：HTTP 403 `NoPermission`（`You are not authorized to perform this action.`）——优先检查 `WorkspaceId` 是否正确以及上述双重授权是否完成；其余错误码见 AiMiaoBi 错误中心。
- List 接口返回体统一带 `Success` / `Code` / `Message` / `HttpStatusCode` / `RequestId`，注意成功响应中 `Code` 示例值为 `NoData`，判断成败应以 `Success` 为准而非 `Code` 字面量。

## 来源文档

- [妙搜-智能搜索](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-search-sma-1ada26f6eb7124e9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-search-smart-search)
- [RunSearchGeneration](../../raw/_short/api-aimiaobi-2023-08-01-runsearchgeneration-9f952fe3b300d756.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runsearchgeneration)
- [ListSearchTasks - 查询妙搜搜索生成历史任务列表](../../raw/_short/api-aimiaobi-2023-08-01-listsearchtasks-3ff96b450681db57.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listsearchtasks)
- [ListSearchTaskDialogues - 查询妙搜搜索生成任务详情列表](../../raw/_short/api-aimiaobi-2023-08-01-listsearchtaskdialogues-f99b815c8643ed2b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listsearchtaskdialogues)
- [RunSearchSimilarArticles](../../raw/_short/api-aimiaobi-2023-08-01-runsearchsimilararticles-0ba6542b93a5e56d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runsearchsimilararticles)
- [ListSearchTaskDialogueDatas - 查询搜索生成任务对话详情中数据列表](../../raw/_short/api-aimiaobi-2023-08-01-listsearchtaskdialogueda-b9ade5026d8c596c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listsearchtaskdialoguedatas)


