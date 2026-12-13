# agent development api aimiaobi 2023 08 01 dir wonderful search smart search

本页汇总阿里云百炼「妙搜（AI 妙搜）- 智能搜索」在 AiMiaoBi `2023-08-01` 版本下的 API 目录，包括搜索生成、文搜文以及历史任务/对话/素材的查询接口。核心生成接口 `RunSearchGeneration` 采用 HTTP-SSE 流式协议，支持通用搜索与媒资搜索、多模态检索和多 agent 后处理；其余查询类接口为普通同步 RPC/RESTful 调用。适用于需要将妙搜搜索生成能力集成到自有应用的开发者。

## 接口清单

目录索引见 [妙搜-智能搜索](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-search-sma-1ada26f6eb7124e9.md)。

| 接口 | 用途 | 协议/方法 | RAM Action（访问级别） |
| --- | --- | --- | --- |
| RunSearchGeneration | 搜索生成（通用搜索 / 媒资搜索） | `POST /quanmiao/aimiaosou/runSearchGeneration`，HTTP-SSE | `aimiaobi:RunSearchGeneration`（create） |
| RunSearchSimilarArticles | 文搜文（以文章 URL 找相似文章） | `POST /quanmiao/aimiaosou/runSearchSimilarArticles`，SSE 事件流 | `aimiaobi:RunSearchSimilarArticles`（none） |
| ListSearchTasks | 查询历史任务列表 | 同步查询 | `aimiaobi:ListSearchTasks`（list） |
| ListSearchTaskDialogues | 查询某任务下的对话（单轮）列表 | 同步查询 | `aimiaobi:ListSearchTaskDialogues`（list） |
| ListSearchTaskDialogueDatas | 查询某轮对话引用的素材数据 | 同步查询 | `aimiaobi:ListSearchTaskDialogueDatas`（list） |

所有接口的资源类型均为「全部资源（`*`）」，不支持资源级授权，也无条件关键字与关联操作。

## 搜索数据来源与生成能力

根据 [RunSearchGeneration](../../raw/_short/api-aimiaobi-2023-08-01-runsearchgeneration-9f952fe3b300d756.md)，支持三类数据集，通过 `SearchParam.SearchSources[].Code` + `DatasetName` 唯一标识一个搜索源（两个字段必须成对传入）：

| Code | 含义 | 说明 |
| --- | --- | --- |
| `SystemSearch` | 系统内置互联网检索 | `DatasetName=QuarkCommonNews`；支持开放域文本、图片，视频暂未开放 |
| `CustomSemanticSearch` | 自建语义（RAG）数据集 | 企业私域知识库，支持文本、图片、视频，语音暂未开放 |
| `ThirdSearch` | 三方 API 数据集 | 直接集成企业自有搜索 API |

两种搜索形态：

- **通用搜索**：对数据集做语义检索，再由多 agent 后处理（总结生成、原文摘编、时间线总结等）。
- **媒资搜索**：全文检索、应搜尽搜，召回更多相关知识，后处理支持聚类、新闻要素抽取等。

## 关键参数（RunSearchGeneration）

### 会话与生成控制

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `WorkspaceId` | string | 是 | 百炼业务空间 ID，如 `llm-xxx` |
| `Prompt` | string | 否 | 搜索词 |
| `TaskId` | string | 否 | 会话任务标识；不填由系统生成，后续请求传相同值即归入同一组对话 |
| `OriginalSessionId` | string | 否 | 非空时基于该轮对话重新生成，会加载原轮参数与搜索结果并替换生成结果；适用于重新生成、换数据源、追加 agent |
| `ChatConfig.GenerateTechnology` | string | 否 | `copilotReference`（问答式搜索）/ `copilotPrecise`（纯搜索） |
| `ChatConfig.SearchModels` | array | 否 | 生成 agent：`TextGenerate`（默认总结）、`ExcerptGenerate`（原文语句）、`TimelineGenerate`（时间线）、`ClusterGenerate`（聚类）、`ExtractNewsElementGenerate`（新闻要素）、`PreciseSearch`（纯搜索/追问） |
| `ChatConfig.GenerateLevel` | string | 否 | 回答详细程度：`concise`（默认）、`enhance`、`free`、`deepResearch` |
| `ChatConfig.EnableThinking` | boolean | 否 | 是否开启思考 |
| `ChatConfig.ExcludeGenerateOptions` | array | 否 | 跳过环节：`think`（query 改写）、`multimodalSearchThink`、`queryRecommend` |

> **注意**：`SearchModels` 的文字描述包含 `PreciseSearch`，但枚举值列表未列出；`GenerateLevel` 描述包含 `free`、`deepResearch`，枚举值却只有 `concise`、`enhance`。以文字描述为准还是以枚举为准需实测确认，建议先按枚举内取值调用，避免参数校验失败。

### 检索过滤与阈值

- `SearchParam.MultimodalSearchTypes`：搜索范围 `text` / `image` / `video`（描述中另提到 `audio`）。
- `SearchParam.SearchTextMinScore` / `SearchImageMinScore` / `SearchVideoMinScore` / `SearchAudioMinScore`：取值区间 (0, 1)，**仅对自建数据源生效**，示例 `0.66`。
- 时间过滤：`StartTime` / `EndTime`（内容时间）、`CreateTimeStart` / `CreateTimeEnd`（入库时间），均为毫秒时间戳。
- 精确定位素材：`DocIds`、`DocUuids`、`CategoryUuids`、`Tags`、`Extend1~3`。

> **注意**：`MultimodalSearchTypes` 描述列出了 `audio`，但枚举值仅有 `image`/`text`/`video`；同时接口说明中明确「互联网视频、私域语音暂未开放」。传 `audio`/`video` 前请确认对应数据集是否已开放该模态。

### 自定义 Prompt 与上下文

- `ModelCustomPromptTemplate`：纯文本总结生成模板，**必须包含 `{query}` 与 `{content}` 变量**。
- `ModelCustomVlPromptTemplate`：图文（VL）总结生成模板，同样必须包含 `{query}`、`{content}`。
- `AgentContext.BizContext.MultimodalMediaSelection`：指定生成参照的数据。
  - `SelectionType=all`：取历史会话全量数据，**仅支持聚类场景**；
  - `SelectionType=selected`：取 `textSearchResult` 中选中的数据；
  - `SessionId`：参照的会话标识。

## 使用方式

### 1. 权限准备

1. 确认阿里云百炼已开通可用。
2. 主账号默认拥有全部 API 权限；**子账号默认无权限（AccessForbid）**。
3. 子账号需**同时**完成两处授权：
   - RAM 控制台授予内置策略 `AliyunAiMiaoBiFullAccess`（或自定义策略中声明对应 `aimiaobi:*` Action）；
   - 百炼控制台「权限管理」页面由主账号/管理员**添加用户**加入目标子账号。

### 2. 调用生成接口（SSE）

`RunSearchGeneration` 为 http-sse 协议，需使用 SDK 流式调用，官方提供 **Java（含异步 SDK）与 Python** 示例，参见「妙搜最佳实践」文档；Java 异步 SDK 最新版本可从 OpenAPI SDK 中心获取。

`RunSearchSimilarArticles` 的响应结构可作为 SSE 帧格式参考（见 [RunSearchSimilarArticles](../../raw/_short/api-aimiaobi-2023-08-01-runsearchsimilararticles-0ba6542b93a5e56d.md)）：

```json
{
  "Header": {
    "Event": "task-started",
    "SessionId": "3f7045e099474ba28ceca1b4eb6d6e21",
    "TaskId": "3f7045e099474ba28ceca1b4eb6d6e21",
    "ErrorCode": "", "ErrorMessage": ""
  },
  "Payload": {
    "Output": {
      "Text": "文本生成结果",
      "Articles": [
        { "DocUuid": "a26c2c1", "Title": "标题", "Url": "https://xxx",
          "Source": "xxx.com", "PubTime": "2025-01-16 18:07:22",
          "Summary": "xxx", "SearchSourceName": "互联网搜索" }
      ]
    },
    "Usage": { "InputTokens": 81, "OutputTokens": 9, "TotalTokens": 50 }
  },
  "RequestId": "3f7045e099474ba28ceca1b4eb6d6e21"
}
```

- `Header.Event` 取值：`task-started`（开始）、`task-finished`（结束）、`task-failed`（失败），客户端应据此驱动流式渲染与收尾。
- 文搜文必填 `WorkspaceId` 与 `Url`（文章地址），可选 `Title`、`DocType`（如 `html`）及与生成接口同构的 `ChatConfig.SearchParam` 过滤条件（额外支持 `DocTypes`）。
- 典型错误：HTTP 403 `NoPermission` —「You are not authorized to perform this action.」，优先检查 `WorkspaceId` 赋值与子账号双重授权。

> **注意**：`RunSearchGeneration` 一方面说明「OpenAPI 门户目前对 SSE 推理协议不兼容，无法直接调试」，另一方面又保留了「可在 OpenAPI Explorer 中直接运行该接口」的通用调试段落。生成类接口请以 SDK 流式调用为准，Explorer 仅适用于 `List*` 同步查询接口。

> **注意**：`RunSearchSimilarArticles` 返回参数中 `Usage` 的描述文字为「镜像是否已经运行在 ECS 实例中……」，属于文档串写错误；实际含义为 Token 用量统计（`InputTokens`/`OutputTokens`/`TotalTokens`）。另示例中 81+9≠50，示例数值不可作为计算依据。

### 3. 查询历史任务与素材

三个查询接口构成「任务 → 对话 → 素材」的三级下钻链路：

1. [ListSearchTasks - 查询妙搜搜索生成历史任务列表](../../raw/_short/api-aimiaobi-2023-08-01-listsearchtasks-3ff96b450681db57.md)：入参 `WorkspaceId`（必填）、`DialogueTypes`（任务类型，示例 `24`）、`PageNumber`、`PageSize`（默认 10）；返回 `TaskId`、`TaskName`、`CreateTime`、`UpdateTime`、`DialogueType`、`Username`。
2. [ListSearchTaskDialogues - 查询妙搜搜索生成任务详情列表](../../raw/_short/api-aimiaobi-2023-08-01-listsearchtaskdialogues-f99b815c8643ed2b.md)：按 `TaskId` 拉取单轮对话，返回 `SessionId`、`OriginSessionId`、`Prompt`、`ResponseBodyStr`、`Rating`（如 `thumbsUp`）、反馈 `Text`/`GoodText`/`Tags`，以及完整 `ChatConfig`（`GenerateTechnology`、`SearchParam`、`SearchModels`、`GenerateLevel`、`EndToEnd`）。可用返回的 `SessionId` 回填生成接口的 `OriginalSessionId` 实现重生成。
3. [ListSearchTaskDialogueDatas - 查询搜索生成任务对话详情中数据列表](../../raw/_short/api-aimiaobi-2023-08-01-listsearchtaskdialogueda-b9ade5026d8c596c.md)：`WorkspaceId` 与 `SessionId` **均为必填**；`OriginalSessionId` 表示全量原始素材来源，`SessionId` 表示参考素材来源。可用 `MultimodalSearchType`（如 `text`）、`SearchModel`（如 `ClusterGenerate`）、`SearchModelDataValue`（聚类分组）筛选，`IncludeContent=true` 返回正文。返回 `Articles`（含 `DocUuid`/`DocId`/`Url`/`PubTime`/`Summary`/`MultimodalMedias`）、`Images`、`Videos`、`Audios`，以及 `RealtimeSearch`、`SearchType`（如 `realtime`）。

查询类接口统一返回分页字段 `PageNumber`/`PageSize`/`TotalCount` 与 `RequestId`、`Success`、`Code`、`Message`、`HttpStatusCode`。

> **注意**：`ListSearchTaskDialogues` 与 `ListSearchTaskDialogueDatas` 中 `TaskId` 的说明沿用了生成接口的「默认无需填写，系统将自动生成」文案。在查询语境下 `TaskId` 应理解为过滤条件，不存在自动生成行为。

> **注意**：`ListSearchTaskDialogues` 的 `ResponseBodyStr` 声明为 string，但示例中给出的是 `{}` 对象；解析时建议做兼容处理（字符串则二次 JSON 反序列化）。同时多个示例在 `Success=true` 时 `Code` 仍为 `NoData`，判断成功请以 `Success`/`HttpStatusCode` 为准，不要依赖 `Code`。

## 限制与注意事项

- **协议限制**：生成类接口为 SSE，需处理 `task-started`/`task-finished`/`task-failed` 事件与断流重试；不要在 OpenAPI Explorer 中调试生成接口。
- **模态开放范围**：互联网数据集视频、私域数据集语音标注为「暂未开放」，`audio` 相关阈值与枚举可能尚不可用。
- **阈值适用范围**：`Search*MinScore` 仅对自建（`CustomSemanticSearch`）数据源生效，对内置互联网搜索无效。
- **搜索源标识**：`Code` 与 `DatasetName` 必须成对传入；内置互联网搜索固定为 `SystemSearch` + `QuarkCommonNews`。
- **Prompt 模板约束**：自定义模板必须包含 `{query}` 与 `{content}`，否则总结生成会失败或退化。
- **聚类取全量**：`SelectionType=all` 仅在聚类场景可用，其他 agent 请使用 `selected`。
- **授权粒度**：全部接口不支持资源级授权，`WorkspaceId` 是实际的隔离边界；`RunSearchSimilarArticles` 的访问级别标注为 `none`，自定义策略中仍需显式声明该 Action。
- **错误码**：统一查阅 AiMiaoBi `2023-08-01` 错误中心；`AccessForbid`/`NoPermission` 基本都指向子账号授权或 `WorkspaceId` 问题。

## 来源文档

- [妙搜-智能搜索](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-search-sma-1ada26f6eb7124e9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-search-smart-search)
- [RunSearchGeneration](../../raw/_short/api-aimiaobi-2023-08-01-runsearchgeneration-9f952fe3b300d756.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runsearchgeneration)
- [ListSearchTasks - 查询妙搜搜索生成历史任务列表](../../raw/_short/api-aimiaobi-2023-08-01-listsearchtasks-3ff96b450681db57.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listsearchtasks)
- [ListSearchTaskDialogues - 查询妙搜搜索生成任务详情列表](../../raw/_short/api-aimiaobi-2023-08-01-listsearchtaskdialogues-f99b815c8643ed2b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listsearchtaskdialogues)
- [ListSearchTaskDialogueDatas - 查询搜索生成任务对话详情中数据列表](../../raw/_short/api-aimiaobi-2023-08-01-listsearchtaskdialogueda-b9ade5026d8c596c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listsearchtaskdialoguedatas)
- [RunSearchSimilarArticles](../../raw/_short/api-aimiaobi-2023-08-01-runsearchsimilararticles-0ba6542b93a5e56d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runsearchsimilararticles)


