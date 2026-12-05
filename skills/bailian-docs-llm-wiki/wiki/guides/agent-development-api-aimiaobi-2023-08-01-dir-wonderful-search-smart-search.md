# agent development api aimiaobi 2023 08 01 dir wonderful search smart search

妙搜（AI MiaoSou）智能搜索是百炼平台 AiMiaoBi（API 版本 `2023-08-01`）下的搜索生成能力，对应妙搜首页的搜索入口，支持通用语义检索与媒资全文检索，并可在召回结果上做多 Agent 后处理（总结、摘编、时间线、聚类、新闻要素抽取）。本文汇总该目录下的 5 个接口：搜索生成、文搜文，以及任务/对话/素材三层历史查询接口，说明关键参数、调用方式与权限限制。完整接口清单见 [妙搜-智能搜索](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-search-sma-1ada26f6eb7124e9.md)。

## 接口总览

| 接口 | 作用 | RAM Action / 访问级别 |
| --- | --- | --- |
| RunSearchGeneration | 智能搜索生成（SSE 流式） | `aimiaobi:RunSearchGeneration` / create |
| RunSearchSimilarArticles | 文搜文，按文章 URL 找相似文章（SSE 流式） | `aimiaobi:RunSearchSimilarArticles` / none |
| ListSearchTasks | 分页查询历史任务列表 | `aimiaobi:ListSearchTasks` / list |
| ListSearchTaskDialogues | 查询某任务下的对话轮次详情 | `aimiaobi:ListSearchTaskDialogues` / list |
| ListSearchTaskDialogueDatas | 查询某轮对话引用的素材数据（文章/图片/视频/语音） | `aimiaobi:ListSearchTaskDialogueDatas` / list |

所有接口的资源类型均为「全部资源」，不支持资源级授权，无条件关键字与关联操作。

请求语法（两个生成类接口）：

```text
POST /quanmiao/aimiaosou/runSearchGeneration      HTTP/1.1
POST /quanmiao/aimiaosou/runSearchSimilarArticles HTTP/1.1
```

## 支持的数据源与生成能力

### 搜索数据来源（SearchSources）

每个搜索源由 `Code` + `DatasetName` 唯一确定，二者需同时传入：

| Code | 含义 | DatasetName |
| --- | --- | --- |
| `SystemSearch` | 内置互联网检索数据集 | 内置互联网搜索固定为 `QuarkCommonNews` |
| `CustomSemanticSearch` | 自建语义（RAG）索引，企业私域知识库 | 控制台数据集名称，如 `4cb0eda3fad841758262dbe8d61191` |
| `ThirdSearch` | 三方 API 数据集，直接集成企业自有搜索 API | 对应数据集标识 |

多模态范围由 `MultimodalSearchTypes` 控制：`text`（文档）、`image`（图片）、`video`（视频）、`audio`（音频）。

> **注意**：[RunSearchGeneration](../../raw/_short/api-aimiaobi-2023-08-01-runsearchgeneration-9f952fe3b300d756.md) 中说明互联网数据集的视频、语义数据集的语音「暂未开放」，但参数描述与枚举值中仍出现 `video`/`audio`（枚举列表本身只列了 image/text/video）。以实际可用性为准，接入前建议先小流量验证。

### 生成技术（GenerateTechnology）

- `copilotReference`：问答式搜索（检索 + 生成答案）
- `copilotPrecise`：纯搜索（只召回，不生成）

### 搜索/生成 Agent（SearchModels，可多选）

| 取值 | 说明 |
| --- | --- |
| `TextGenerate` | 总结生成答案（默认） |
| `ExcerptGenerate` | 用原文语句回答（摘编） |
| `TimelineGenerate` | 按时间线总结 |
| `PreciseSearch` | 纯搜索（追问） |
| `ClusterGenerate` | 聚类 |
| `ExtractNewsElementGenerate` | 抽取新闻要素 |

> **注意**：`SearchModels` 的文字描述包含 `PreciseSearch`，但同页「枚举值」列表未列出该项；`GenerateLevel` 同样存在描述含 `free`/`deepResearch`、枚举仅 `concise`/`enhance` 的不一致。文档可能滞后于服务端实现，传参前请以最新 OpenAPI 元数据或实测结果确认。

## 关键参数

### RunSearchGeneration

顶层参数：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `WorkspaceId` | string | 是 | 百炼业务空间 ID，如 `llm-xxx` |
| `Prompt` | string | 否 | 搜索词 |
| `TaskId` | string | 否 | 会话任务标识；不填由系统生成，后续请求复用同一 `TaskId` 即归入同一组对话 |
| `OriginalSessionId` | string | 否 | 原会话标识。非空时加载该轮的参数与搜索结果并**替换**其生成结果，用于重新生成、换数据源、追加 Agent |
| `ChatConfig` | object | 否 | 会话配置，见下 |
| `AgentContext.BizContext.MultimodalMediaSelection` | object | 否 | 用户输入/选中的多模态参照数据；`SelectionType=all` 取历史会话全量数据（仅聚类场景），`selected` 取 `textSearchResult` 中选中数据 |

`ChatConfig` 常用字段：

- `GenerateTechnology`、`SearchModels`、`GenerateLevel`（`concise` 简洁默认 / `enhance` 增强 / `free` 自由 / `deepResearch` 研究）
- `EnableThinking`（boolean）：是否开启思考
- `ExcludeGenerateOptions`：跳过的环节，可选 `think`（query 改写）、`multimodalSearchThink`（多模态搜索思考）、`queryRecommend`（query 推荐）
- `ModelCustomPromptTemplate` / `ModelCustomVlPromptTemplate`：自定义总结生成 prompt（纯文本 / 图文），**必须包含 `{query}` 与 `{content}` 两个变量**

`ChatConfig.SearchParam` 过滤与阈值：

- 时间：`StartTime` / `EndTime`（内容时间）、`CreateTimeStart` / `CreateTimeEnd`（入库时间），均为毫秒时间戳
- 归属过滤：`CategoryUuids`、`Tags`、`DocIds`、`DocUuids`、`Extend1~3`
- 相似度阈值：`SearchTextMinScore`、`SearchImageMinScore`、`SearchVideoMinScore`、`SearchAudioMinScore`，取值区间 (0, 1)，**仅对自建数据源生效**

最小可用请求示意：

```json
{
  "WorkspaceId": "llm-xxx",
  "Prompt": "杭州亚运会吉祥物是什么",
  "ChatConfig": {
    "GenerateTechnology": "copilotReference",
    "GenerateLevel": "concise",
    "SearchModels": ["TextGenerate"],
    "SearchParam": {
      "SearchSources": [
        { "Code": "SystemSearch", "DatasetName": "QuarkCommonNews" }
      ],
      "MultimodalSearchTypes": ["text"]
    }
  }
}
```

### RunSearchSimilarArticles（文搜文）

详见 [RunSearchSimilarArticles](../../raw/_short/api-aimiaobi-2023-08-01-runsearchsimilararticles-0ba6542b93a5e56d.md)。

- 必填：`WorkspaceId`、`Url`（待检索的文章地址）
- 可选：`Title`、`DocType`（如 `html`）、`ChatConfig.SearchParam`（`SearchSources`、类目/标签/时间/文档 ID 等过滤项，与 RunSearchGeneration 基本一致，另支持 `DocTypes`）
- 返回为 SSE 结构：`Header.Event` 取值 `task-started` / `task-finished` / `task-failed`，`Header.SessionId`、`Header.TaskId` 用于后续历史查询；`Payload.Output.Articles` 为相似文章列表（含 `DocUuid`、`Title`、`Url`、`Summary`、`PubTime`、`SearchSourceName` 等），`Payload.Usage` 给出 Token 用量
- 错误码：HTTP 403 `NoPermission` —— 优先检查 `WorkspaceId` 是否正确、子账号是否已授权

> **注意**：该接口返回参数表中 `Usage` 的描述文字为「镜像是否已经运行在 ECS 实例中……」，属文档串行错误，实际含义为 Token 用量统计（`InputTokens` / `OutputTokens` / `TotalTokens`）。示例中 81 + 9 ≠ 50 也仅为占位示例，不代表真实计算关系。

### 历史查询三件套

调用链：`ListSearchTasks` → 取 `TaskId` → `ListSearchTaskDialogues` → 取 `SessionId` → `ListSearchTaskDialogueDatas`。

- [ListSearchTasks - 查询妙搜搜索生成历史任务列表](../../raw/_short/api-aimiaobi-2023-08-01-listsearchtasks-3ff96b450681db57.md)：必填 `WorkspaceId`；可选 `DialogueTypes`（任务类型数组，示例 `24`）、`PageNumber`、`PageSize`（默认 10）。返回 `TaskId`、`TaskName`、`CreateTime`、`UpdateTime`、`DialogueType`、`Username`。
- [ListSearchTaskDialogues - 查询妙搜搜索生成任务详情列表](../../raw/_short/api-aimiaobi-2023-08-01-listsearchtaskdialogues-f99b815c8643ed2b.md)：必填 `WorkspaceId`，按 `TaskId` 过滤。返回每轮的 `SessionId`、`OriginSessionId`、`Prompt`、`ResponseBodyStr`、`CreateTime`、完整 `ChatConfig`，以及反馈信息 `Rating`（如 `thumbsUp`）、`Tags`、`Text`、`GoodText`。回放/续写对话时，从这里取 `SessionId` 作为 `OriginalSessionId` 或素材查询入参。
- [ListSearchTaskDialogueDatas - 查询搜索生成任务对话详情中数据列表](../../raw/_short/api-aimiaobi-2023-08-01-listsearchtaskdialogueda-b9ade5026d8c596c.md)：必填 `WorkspaceId` + `SessionId`（参考素材来源）；`OriginalSessionId` 指定全量原始素材来源；可用 `MultimodalSearchType`（`text` 等）、`SearchModel`（如 `ClusterGenerate`）、`SearchModelDataValue`（聚类分组下的数据）、`Query`、`IncludeContent`（是否返回正文）细分。返回 `Articles`（含 `Content`、`Summary`、`DocUuid`、`DocId`、`MultimodalMedias`）、`Images`、`Videos`、`Audios`，以及 `RealtimeSearch` / `SearchType`。

三个查询接口统一返回 `PageNumber`、`PageSize`、`TotalCount`、`RequestId`、`Success`、`Code`、`Message`、`HttpStatusCode`。

> **注意**：查询类接口成功示例中 `Code` 为 `NoData` 而 `Message` 为 `success`、`Success=true`，判断成败请以 `Success` / `HttpStatusCode` 为准，不要依赖 `Code` 字面值。另外 `ListSearchTaskDialogues` 的 `TaskId` 沿用了生成接口「不填自动生成」的说明文案，在查询场景下应理解为不传即不按任务过滤。

## 使用方式

1. **协议**：`RunSearchGeneration` 与 `RunSearchSimilarArticles` 均为 **HTTP-SSE** 流式协议，需按事件流消费；查询类接口为普通同步请求。
2. **调试限制**：OpenAPI 门户当前不兼容 SSE 推理协议，生成类接口无法在 OpenAPI Explorer 中直接调试；查询类接口可在 Explorer 中运行并自动生成 SDK 示例。
3. **SDK**：生成类接口提供 Java、Python SDK 调用示例，参见官方「妙搜最佳实践」文档；Java 建议使用 **异步 SDK（java-async-tea）** 的最新版本。
4. **典型流程**：发起 `RunSearchGeneration` → 从流中拿到 `TaskId` / `SessionId` → 需要素材明细时调 `ListSearchTaskDialogueDatas` → 需要重生成或追加 Agent 时带 `OriginalSessionId` 再次调用生成接口（保持同一 `TaskId` 以维持多轮上下文）。

## 权限与前置条件

- 已在阿里云百炼控制台开通服务并处于可用状态。
- 主账号默认拥有全部 API 权限。
- 子账号默认无权限（`AccessForbid`），需**同时**完成两处授权：
  1. RAM 控制台授予内置策略 `AliyunAiMiaoBiFullAccess`（或按 Action 自定义策略，如 `aimiaobi:RunSearchGeneration`、`aimiaobi:ListSearchTasks`）；
  2. 百炼控制台「权限管理」页面由主账号/管理员**添加用户**，加入目标子账号。
- `WorkspaceId` 必填且需与授权的业务空间一致，否则会返回 403 `NoPermission`。

## 其他限制与注意事项

- 相似度阈值参数只对自建语义数据源生效，对内置互联网搜索和三方 API 数据源无效。
- 自定义 prompt 模板缺少 `{query}` 或 `{content}` 变量会导致模板不可用；图文场景请使用 `ModelCustomVlPromptTemplate`。
- `SelectionType=all`（取历史会话全量素材）仅支持聚类场景，其他 Agent 请使用 `selected`。
- 分页默认 `PageSize=10`，历史素材量大时需自行翻页；`IncludeContent=false` 可减少响应体积。
- 更多错误码统一查阅 AiMiaoBi 2023-08-01 的错误中心。

## 来源文档

- [妙搜-智能搜索](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-search-sma-1ada26f6eb7124e9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-search-smart-search)
- [ListSearchTasks - 查询妙搜搜索生成历史任务列表](../../raw/_short/api-aimiaobi-2023-08-01-listsearchtasks-3ff96b450681db57.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listsearchtasks)
- [ListSearchTaskDialogues - 查询妙搜搜索生成任务详情列表](../../raw/_short/api-aimiaobi-2023-08-01-listsearchtaskdialogues-f99b815c8643ed2b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listsearchtaskdialogues)
- [RunSearchGeneration](../../raw/_short/api-aimiaobi-2023-08-01-runsearchgeneration-9f952fe3b300d756.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runsearchgeneration)
- [ListSearchTaskDialogueDatas - 查询搜索生成任务对话详情中数据列表](../../raw/_short/api-aimiaobi-2023-08-01-listsearchtaskdialogueda-b9ade5026d8c596c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listsearchtaskdialoguedatas)
- [RunSearchSimilarArticles](../../raw/_short/api-aimiaobi-2023-08-01-runsearchsimilararticles-0ba6542b93a5e56d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runsearchsimilararticles)


