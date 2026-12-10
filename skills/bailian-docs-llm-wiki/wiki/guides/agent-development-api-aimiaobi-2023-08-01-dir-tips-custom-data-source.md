# agent development api aimiaobi 2023 08 01 dir tips custom data source

妙策（AiMiaoBi 2023-08-01）自定义数据源 API 用于把开发者自有的新闻/文章数据提交给平台，完成新闻聚类与选题视角分析，并异步获取或导出分析结果。整条链路由三个接口组成：提交分析任务、查询任务状态与聚类结果、导出完整分析结果。本文汇总三个接口的参数、调用顺序、结果结构与限制，便于快速接入。

## 接口总览

目录页见 [妙策-自定义数据源](../../raw/_short/api-aimiaobi-2023-08-01-dir-tips-custom-data-sou-56622e2b699cf11d.md)，包含以下三个接口：

| 接口 | 作用 | RAM Action（访问级别） |
| --- | --- | --- |
| SubmitCustomSourceTopicAnalysis | 提交自定义数据源的选题热点分析任务，返回 TaskId | `aimiaobi:SubmitCustomSourceTopicAnalysis`（create） |
| GetCustomSourceTopicAnalysisTask | 查询任务状态、聚类统计与聚类结果 | `aimiaobi:GetCustomSourceTopicAnalysisTask`（get） |
| ExportCustomSourceAnalysisTask | 导出完整分析结果，返回可公网访问的文件 URL | `aimiaobi:ExportCustomSourceAnalysisTask`（get） |

三个接口均不支持资源级授权（资源类型为「全部资源 `*`」），无条件关键字与关联操作。均可在 OpenAPI Explorer 中直接调试并生成 SDK 示例代码。

## 支持的分析能力

分析类型由提交接口的 `AnalysisTypes` 控制，可多选：

| 取值 | 含义 | 依赖 |
| --- | --- | --- |
| `HotViewPoints` | 热门选题视角分析 | — |
| `WebReviewPoints` | 网友选题视角分析 | 输入需包含 `Comments` 评论数据 |
| `TimedViewPoints` | 时效性选题视角分析 | 建议提供 `PubTime` |
| `FreshViewPoints` | 新颖视角分析 | — |
| `TopicSummary` | 新闻摘要分析 | — |

- 不传 `AnalysisTypes`：默认分析全部类型。
- 传空数组 `[]`：不做选题热点分析，仅做新闻聚类。

计费相关的 token 用量在查询接口返回的 `usages` 中体现，可能涉及的付费项为 `quanmiaoMax`、`quanmiaoPlus`。

## 两种输入模式

根据 [SubmitCustomSourceTopicAnalysis](../../raw/_short/api-aimiaobi-2023-08-01-submitcustomsourcetopica-205245308ab89fe9.md)，提交时可选择：

**模式一：提交原始新闻，先聚类再分析**

- 使用 `News`（新闻对象数组）或 `FileUrl`（文件 URL），二者二选一。
- 使用 `FileUrl` 时通过 `FileType` 指定格式：`json`（JSON 数组）或 `jsonLine`（每行一个 JSON）。
- 文件内元素结构与 `News` 字段一致。

**模式二：提交已聚类的话题，直接做选题分析**

- 使用 `Topics`（话题对象数组）或 `TopicsFileUrl`，二者二选一。
- `TopicsFileUrl` 必须为 json line 格式，每行一个 JSON。
- 话题对象中的新闻元素结构参考 `HottopicNews` 结构体。

### 新闻对象字段

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| Title | string | 新闻标题 |
| Content | string | 新闻正文 |
| Url | string | 新闻 URL |
| Source | string | 新闻来源 |
| PubTime | string | 发布时间，格式 `YYYY-MM-dd HH:mm:ss` |
| Comments | array\<object\> | 评论列表，元素含 `Text`（评论内容） |

### 话题对象字段

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| Topic | string | 话题名称 |
| News | array\<HottopicNews\> | 该话题下的新闻列表 |
| CustomField | string | 自定义字段，后续可通过 `ListHotTopics` 按此字段筛选 |
| TopicUrl | string | 话题 URL，仅供 `ListHotTopics` 透传，无其他作用 |

### FileUrl 文件示例（json 数组）

```json
[
  {
    "Title": "人工智能技术的发展趋势",
    "Content": "这是一篇关于人工智能技术的示例文章……",
    "Source": "科技日报"
  },
  {
    "Title": "可再生能源的未来",
    "Content": "随着气候变化问题日益严重，可再生能源成为全球关注的焦点……",
    "Source": "环保周刊"
  }
]
```

## 关键参数

### SubmitCustomSourceTopicAnalysis

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| WorkspaceId | string | 是 | 业务空间标识 |
| News / FileUrl | array / string | 否 | 二选一，原始新闻输入 |
| FileType | string | 否 | `json` / `jsonLine` |
| Topics / TopicsFileUrl | array / string | 否 | 二选一，已聚类话题输入 |
| MaxTopicSize | integer | 否 | 最大分析话题数，默认按聚类后新闻数量倒排取 TOP 50，上限 200 |
| AnalysisTypes | array\<string\> | 否 | 分析类型，见上表 |

返回 `Data.TaskId`（任务唯一 ID）与 `Data.TaskName`，用于后续查询与导出。

> **注意**：`WorkspaceId` 的取值在原始文档中描述不一致。提交接口标注为「百炼业务空间 ID」，示例 `llm-xx`；而 [GetCustomSourceTopicAnalysisTask](../../raw/_short/api-aimiaobi-2023-08-01-getcustomsourcetopicanal-eb47231ec72f7dad.md) 与导出接口标注为「业务空间唯一标识：AgentKey」，示例 `xxxxx_p_efm`。实际调用时三个接口应使用同一个业务空间标识；若返回 403 `NoPermission`，优先排查该字段取值。

### GetCustomSourceTopicAnalysisTask

请求参数仅 `WorkspaceId` 与 `TaskId`，均必填。返回的 `Data` 包含：

| 字段 | 说明 |
| --- | --- |
| Status | `PENDING` 待执行 / `RUNNING` 执行中 / `SUCCESSED` 成功 / `FAILED` 失败 / `CANCELED` 已取消 |
| ErrorMessage | 任务失败时的错误信息 |
| ParsedNewsSize | 解析文件后的新闻数量 |
| ClusterCount | 聚类后的文档（话题）数量 |
| MaxClusteredTopicNewsSize | 聚合后单个话题的最大新闻数量 |
| ClusterResults | 聚类结果列表，元素含 `Topic` 与 `ClusterNews`（仅 `Title`、`Url`，**不含正文**） |
| usages | token 用量映射，key 为付费项名（如 `quanmiaoMax`） |
| rt | 总运行时长，单位毫秒 |

> **注意**：查询接口返回体中只有聚类结果与统计信息，**不包含选题视角分析内容**。要获取热门/时效性/网友/新颖视角及摘要结果，必须调用导出接口下载结果文件。

### ExportCustomSourceAnalysisTask

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| WorkspaceId | string | 是 | 业务空间标识 |
| TaskId | string | 是 | 任务唯一 ID |
| ExportType | string | 否 | `jsonLine`（默认）或 `excel` |

返回 `Data` 为一个可公网访问的文件 URL。

> **注意**：导出格式取值大小写在原文中不统一，参数说明写作 `jsonline`，默认值与示例写作 `jsonLine`。建议按示例值 `jsonLine` 传入。

## 使用方式

典型调用顺序：

1. 调用 `SubmitCustomSourceTopicAnalysis`，传入 `News`/`FileUrl`（或 `Topics`/`TopicsFileUrl`）与 `AnalysisTypes`，拿到 `TaskId`。
2. 轮询 `GetCustomSourceTopicAnalysisTask`，直到 `Status` 为 `SUCCESSED`；失败时读取 `ErrorMessage`。可在此阶段校验 `ParsedNewsSize`、`ClusterCount` 是否符合预期。
3. 调用 `ExportCustomSourceAnalysisTask` 获取结果文件 URL，下载并解析。

三个接口的返回均为 `PlainResult` 包装：`Code`、`Message`、`RequestId`、`Success`、`HttpStatusCode` 加 `Data`。判断成功应以 `Success` 为准（示例中 `Code` 为 `NoData` 但 `Success` 为 `true`）。

## 导出结果结构

jsonLine 文件每行一个 JSON 对象，顶层字段：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| topic | string | 话题名称 |
| topicSummaryResult | array\<TopicSummaryResult\> | 话题摘要列表 |
| hotViewPointsResult | HotViewPointsResult | 热门视角分析结果 |
| timedViewPointsResult | TimedViewPointsResult | 时效性视角分析结果 |
| webReviewPointsResult | WebReviewPointsResult | 网友视角分析结果 |
| freshViewPointsResult | FreshViewPointsResult | 新颖视角分析结果 |

各视角结构的公共设计：外层为 `attitudes` 数组，视角元素内含 `viewPoints` 策划提案列表；每个提案统一为 `point`（策划方向）、`summary`（方向概要）、`outlines`（提纲数组，元素为 `outline` + `summary`）。

差异点：

- **TopicSummaryResult**：`summaries` → `SummaryItem{title, summary, docList}`，`docList` 元素为 `{title, url, source}`。
- **HotViewPointsResult**：`HotAttitudeItem{attitude, attitudeType, ratio, news[], viewPoints[]}`，`news` 元素为 `{title, url, source}`，`ratio` 为该视角在话题中的占比（string）。
- **TimedViewPointsResult**：`TimedAttitudeItem` 以单篇新闻为粒度，含 `docUuid, title, url, source, pubTime, viewPoints[]`，无 `ratio`。
- **WebReviewPointsResult**：`WebReviewAttitudeItem{attitude, attitudeType, ratio, comments[], viewPoints[]}`，`comments` 元素为 `{text, source, url, title}`。
- **FreshViewPointsResult**：`FreshAttitudeItem` 仅含 `viewPoints[]`。

完整字段定义见 [ExportCustomSourceAnalysisTask](../../raw/_short/api-aimiaobi-2023-08-01-exportcustomsourceanalys-dde5bfb67e895c5b.md)。

## 限制与注意事项

- **输入规模**：单次最多支持 1 万条新闻。
- **话题数量**：最多产出 200 个聚合话题，由 `MaxTopicSize` 控制；不传时默认取聚类后新闻数倒排的 TOP 50。
- **互斥参数**：`News` 与 `FileUrl` 二选一；`Topics` 与 `TopicsFileUrl` 二选一。不要同时传入两种模式的输入。
- **评论依赖**：`WebReviewPoints` 需要输入中带 `Comments`，否则该维度无有效产出。
- **时间格式**：`PubTime` 必须为 `YYYY-MM-dd HH:mm:ss`，影响时效性视角分析。
- **聚类结果不含正文**：`ClusterNews` 只返回 `Title` 与 `Url`，需要正文请自行保留原始数据映射。
- **导出链接**：返回的是可公网访问 URL，注意结果数据的下载与留存策略，避免敏感内容长期暴露。
- **错误码**：三个接口共同返回 403 `NoPermission`（`You are not authorized to perform this action.`），排查方向为 `WorkspaceId` 赋值与 RAM 授权。更多错误码见 AiMiaoBi 2023-08-01 错误中心。
- **异步语义**：提交接口成功仅代表任务已创建，不代表分析完成；务必以查询接口的 `Status` 为准再导出。

## 来源文档

- [妙策-自定义数据源](../../raw/_short/api-aimiaobi-2023-08-01-dir-tips-custom-data-sou-56622e2b699cf11d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-tips-custom-data-source)
- [SubmitCustomSourceTopicAnalysis](../../raw/_short/api-aimiaobi-2023-08-01-submitcustomsourcetopica-205245308ab89fe9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitcustomsourcetopicanalysis)
- [GetCustomSourceTopicAnalysisTask - 获取自定义源话题分析任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getcustomsourcetopicanal-eb47231ec72f7dad.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getcustomsourcetopicanalysistask)
- [ExportCustomSourceAnalysisTask](../../raw/_short/api-aimiaobi-2023-08-01-exportcustomsourceanalys-dde5bfb67e895c5b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-exportcustomsourceanalysistask)


