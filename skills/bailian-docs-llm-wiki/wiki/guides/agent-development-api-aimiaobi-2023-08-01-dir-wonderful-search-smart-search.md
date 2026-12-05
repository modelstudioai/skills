# agent development api aimiaobi 2023 08 01 dir wonderful search smart search

妙搜-智能搜索是 AiMiaoBi（API 版本 `2023-08-01`）下的搜索生成能力集合，对应百炼控制台妙搜首页的搜索入口。它把「检索」与「多 Agent 后处理」串成一条链路：先按数据源召回素材，再做总结生成、摘编、时间线、聚类或新闻要素抽取。本目录共 5 个接口，分为两类——SSE 流式的执行类接口（`RunSearchGeneration`、`RunSearchSimilarArticles`）和普通 HTTP 的历史查询类接口（三个 `List*`）。

## 接口总览

| 接口 | 用途 | 协议 / RAM Action |
| --- | --- | --- |
| RunSearchGeneration | 通用搜索 + 媒资搜索，支持问题澄清、多模态检索、多 Agent 生成 | HTTP-SSE，`aimiaobi:RunSearchGeneration`（create） |
| RunSearchSimilarArticles | 文搜文，按一篇文章找相似文章 | SSE，`aimiaobi:RunSearchSimilarArticles` |
| ListSearchTasks | 分页查询历史任务列表 | `aimiaobi:ListSearchTasks`（list） |
| ListSearchTaskDialogues | 查询某任务下的对话轮次详情 | `aimiaobi:ListSearchTaskDialogues`（list） |
| ListSearchTaskDialogueDatas | 查询某轮对话引用的素材数据 | `aimiaobi:ListSearchTaskDialogueDatas`（list） |

完整清单见 [妙搜-智能搜索](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-search-sma-1ada26f6eb7124e9.md)。所有接口的资源类型均为「全部资源」，不支持资源级授权。

## 搜索数据来源

三类数据集通过 `ChatConfig.SearchParam.SearchSources[]` 指定，`Code` + `DatasetName` 两个字段共同唯一标识一个搜索源：

| Code | 含义 | DatasetName |
| --- | --- | --- |
| `SystemSearch` | 内置互联网检索 | 固定为 `QuarkCommonNews` |
| `CustomSemanticSearch` | 自建语义（RAG）数据集，企业私域知识库 | 页面数据集名称，如 `4cb0eda3fad841758262dbe8d61191` |
| `ThirdSearch` | 三方 API 数据集，集成企业自有搜索服务 | 自定义 |

多模态范围由 `MultimodalSearchTypes` 控制，取值 `text` / `image` / `audio` / `video`。

> **注意**：[RunSearchGeneration](../../raw/_short/api-aimiaobi-2023-08-01-runsearchgeneration-9f952fe3b300d756.md) 中，正文说明「互联网视频暂未开放」「语义数据集语音暂未开放」，但参数枚举里只列了 `image/text/video`（无 `audio`），同时又提供了 `SearchAudioMinScore` 阈值字段。以实际接口返回为准，不要依赖 audio/video 在所有数据源上可用。

## RunSearchGeneration 关键参数

请求语法：`POST /quanmiao/aimiaosou/runSearchGeneration`

### 会话与输入

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| `WorkspaceId` | 是 | 百炼业务空间 ID，形如 `llm-xxx` |
| `Prompt` | 否 | 搜索词 |
| `TaskId` | 否 | 不填则系统自动生成；后续请求复用同一 `TaskId` 表示同一组对话 |
| `OriginalSessionId` | 否 | 非空时基于该轮对话重新生成，会加载原始参数与搜索结果并替换生成结果。适用于重新生成、换数据源、追加 Agent |

### 生成策略

- `GenerateTechnology`：`copilotReference`（问答式搜索）/ `copilotPrecise`（纯搜索）。
- `SearchModels[]`：后处理 Agent 列表。
  - `TextGenerate` 总结生成答案（默认）
  - `ExcerptGenerate` 用原文语句回答
  - `TimelineGenerate` 按时间线总结
  - `PreciseSearch` 纯搜索（追问）
  - `ClusterGenerate` 聚类
  - `ExtractNewsElementGenerate` 抽取新闻要素
- `GenerateLevel`：回答详细程度，`concise`（默认）/ `enhance` / `free` / `deepResearch`。
- `EnableThinking`：是否开启思考。
- `ExcludeGenerateOptions[]`：跳过中间步骤，可选 `think`（query 改写）、`multimodalSearchThink`（多模态搜索思考）、`queryRecommend`（query 推荐）。对延迟敏感的场景可用来裁剪链路。

> **注意**：`GenerateLevel` 的描述列出 4 个取值，但同文档的「枚举值」只声明了 `concise` 和 `enhance`；`SearchModels` 描述含 `PreciseSearch`，枚举值中同样缺失。SDK 若按枚举做强校验可能拒绝这些值，建议直接传字符串并以服务端行为为准。

### 检索过滤

- 时间：`StartTime` / `EndTime`（内容时间）、`CreateTimeStart` / `CreateTimeEnd`（入库时间），均为毫秒时间戳。
- 相似度阈值：`SearchTextMinScore`、`SearchImageMinScore`、`SearchVideoMinScore`、`SearchAudioMinScore`，取值区间 (0, 1)，**仅对自建数据源生效**。
- 精确定位：`CategoryUuids[]`、`Tags[]`、`DocIds[]`、`DocUuids[]`、`Extend1~3`。

### 自定义 Prompt

`ModelCustomPromptTemplate`（纯文本）与 `ModelCustomVlPromptTemplate`（图文）用于覆盖「问答式搜索-总结生成答案」环节的模板，**必须包含 `{query}` 和 `{content}` 两个变量**。建议在模板中显式写明拒识文案，避免模型在检索结果不足时编造内容。

### 上下文引用

`AgentContext.BizContext.MultimodalMediaSelection` 用于把上一轮的素材带入本轮生成：

- `SelectionType=all`：取历史会话全量数据，**仅支持聚类场景**。
- `SelectionType=selected`：取 `textSearchResult` 中被选中的数据。
- `SessionId`：参照会话的唯一标识。

## RunSearchSimilarArticles（文搜文）

请求语法：`POST /quanmiao/aimiaosou/runSearchSimilarArticles`

必填参数只有两个：`WorkspaceId` 和 `Url`（待检索的文章地址）。可选传 `Title`、`DocType`（如 `html`）辅助理解，以及 `ChatConfig.SearchParam` 下与 `RunSearchGeneration` 同构的过滤字段（`SearchSources`、`CategoryUuids`、`Tags`、`DocIds`、`DocUuids`、`DocTypes`、时间区间、`Extend1~3`）。

响应为 SSE 结构，分 `Header` 与 `Payload`：

```json
{
  "Header": {
    "Event": "task-started",
    "SessionId": "3f7045e099474ba28ceca1b4eb6d6e21",
    "TaskId": "3f7045e099474ba28ceca1b4eb6d6e21"
  },
  "Payload": {
    "Output": {
      "Text": "文本生成结果",
      "Articles": [{ "DocUuid": "a26c2c1", "Title": "标题", "Url": "https://xxx", "PubTime": "2025-01-16 18:07:22" }]
    },
    "Usage": { "InputTokens": 81, "OutputTokens": 9, "TotalTokens": 50 }
  },
  "RequestId": "3f7045e099474ba28ceca1b4eb6d6e21"
}
```

`Header.Event` 三态：`task-started` / `task-finished` / `task-failed`，失败时读 `ErrorCode`、`ErrorMessage`。已知错误：HTTP 403 `NoPermission`，通常是 `WorkspaceId` 赋值有误或未授权。

> **注意**：[RunSearchSimilarArticles](../../raw/_short/api-aimiaobi-2023-08-01-runsearchsimilararticles-0ba6542b93a5e56d.md) 中 `Usage` 字段的描述文字误写为 ECS 镜像状态说明，属文档复制残留；实际含义就是 Token 用量统计。另外该示例中 `InputTokens=81`、`OutputTokens=9` 而 `TotalTokens=50`，数值不自洽，仅为占位示例，不要据此推算计费。

## 历史查询接口

三个 List 接口构成「任务 → 对话轮次 → 素材」的下钻路径，均以 `WorkspaceId` 为必填，统一分页参数 `PageNumber`（默认 1）、`PageSize`（默认 10），返回体带 `TotalCount`、`RequestId`、`Success`、`Code`、`Message`、`HttpStatusCode`。

**1. ListSearchTasks** — 可按 `DialogueTypes[]`（任务类型，示例值 `24`）过滤，返回 `TaskId`、`TaskName`、`CreateTime`、`UpdateTime`、`DialogueType`、`Username`。详见 [ListSearchTasks - 查询妙搜搜索生成历史任务列表](../../raw/_short/api-aimiaobi-2023-08-01-listsearchtasks-3ff96b450681db57.md)。

**2. ListSearchTaskDialogues** — 传 `TaskId` 拉取该任务下的所有轮次。每轮返回 `SessionId`、`OriginSessionId`、`Prompt`、`ResponseBodyStr`、`CreateTime`，以及完整的 `ChatConfig`（可用于复现或改写上一轮参数）。还包含反馈字段：`Rating`（如 `thumbsUp`）、`Tags[]`、`Text`（客户反馈意见）、`GoodText`（客户认可的生成内容）。

**3. ListSearchTaskDialogueDatas** — 取某轮对话引用的原始素材，`SessionId` **必填**。常用组合：

| 参数 | 作用 |
| --- | --- |
| `SessionId` | 参考素材来源（必填） |
| `OriginalSessionId` | 全量原始素材来源 |
| `MultimodalSearchType` | 数据类型，如 `text` |
| `SearchModel` | Agent 类型，如 `ClusterGenerate` |
| `SearchModelDataValue` | 该 Agent 分类下的具体数据（如某个聚类簇） |
| `IncludeContent` | 是否返回正文，默认建议按需开启以控制响应体积 |
| `Query` | 查询条件 |

返回 `RealtimeSearch`、`SearchType`（如 `realtime`），以及 `Articles[]`（含 `Title`、`Content`、`Summary`、`Source`、`Author`、`PubTime`、`Url`、`DocId`、`DocUuid`、`DocType`、`CategoryUuid`、`Extend1~3`、`MultimodalMedias[]`）和独立的 `Images[]`、`Videos[]`、`Audios[]` 列表。字段定义见 [ListSearchTaskDialogueDatas - 查询搜索生成任务对话详情中数据列表](../../raw/_short/api-aimiaobi-2023-08-01-listsearchtaskdialogueda-b9ade5026d8c596c.md)。

> **注意**：`ListSearchTaskDialogues` 的参数表把 `TaskId` 标为非必填，且沿用了执行类接口的「系统自动生成」说明——这对查询接口不适用。实际使用中应显式传入从 `ListSearchTasks` 获得的 `TaskId`，否则无法定位目标任务。

## 调用方式

1. **执行类接口走 SSE**，OpenAPI Explorer 门户不兼容 SSE 推理协议，无法在线调试。请使用 SDK，官方提供 Java、Python 版本示例，参见妙搜最佳实践文档；Java 异步 SDK 需取最新版本。
2. **查询类接口**可直接在 OpenAPI Explorer 调试并生成 SDK 代码。
3. 典型编排：`RunSearchGeneration` 拿到 `TaskId` / `SessionId` → `ListSearchTaskDialogueDatas` 取素材明细 → 用户选中若干素材后，带 `OriginalSessionId` 或 `MultimodalMediaSelection` 再次调用 `RunSearchGeneration` 做二次生成。

## 权限与限制

- 前置条件：阿里云百炼已开通且处于可用状态。
- 主账号默认拥有全部 API 权限。
- **子账号默认无权限（AccessForbid）**，必须同时完成两处授权：
  1. RAM 控制台授予 `AliyunAiMiaoBiFullAccess`（或自定义策略中声明对应 `aimiaobi:*` Action）；
  2. 百炼控制台「权限管理」页面添加该子账号为用户。
  
  只做其中一处仍会调用失败。
- 所有接口不支持资源级授权，RAM 策略中资源需写 `*`。
- 相似度阈值参数只对自建语义数据集生效，对内置互联网搜索无效。
- `SelectionType=all` 仅在聚类场景下可用。
- 错误码统一查阅 AiMiaoBi 2023-08-01 错误中心。

## 来源文档

- [妙搜-智能搜索](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-search-sma-1ada26f6eb7124e9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-search-smart-search)
- [ListSearchTasks - 查询妙搜搜索生成历史任务列表](../../raw/_short/api-aimiaobi-2023-08-01-listsearchtasks-3ff96b450681db57.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listsearchtasks)
- [ListSearchTaskDialogues - 查询妙搜搜索生成任务详情列表](../../raw/_short/api-aimiaobi-2023-08-01-listsearchtaskdialogues-f99b815c8643ed2b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listsearchtaskdialogues)
- [RunSearchGeneration](../../raw/_short/api-aimiaobi-2023-08-01-runsearchgeneration-9f952fe3b300d756.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runsearchgeneration)
- [ListSearchTaskDialogueDatas - 查询搜索生成任务对话详情中数据列表](../../raw/_short/api-aimiaobi-2023-08-01-listsearchtaskdialogueda-b9ade5026d8c596c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listsearchtaskdialoguedatas)
- [RunSearchSimilarArticles](../../raw/_short/api-aimiaobi-2023-08-01-runsearchsimilararticles-0ba6542b93a5e56d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runsearchsimilararticles)


