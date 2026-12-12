# agent development api aimiaobi 2023 08 01 dir tips custom data source

本页面汇总 AiMiaoBi（2023-08-01）「妙策-自定义数据源」目录下的三个 API：提交选题热点分析、查询任务结果、导出分析结果。开发者可以传入自有新闻语料（或已聚类好的话题），由服务端完成新闻聚类与选题视角策划分析，再以异步任务方式获取和导出结果。目录索引见 [妙策-自定义数据源](../../raw/_short/api-aimiaobi-2023-08-01-dir-tips-custom-data-sou-56622e2b699cf11d.md)。

## 接口概览

| 接口 | 作用 | RAM Action（访问级别） |
| --- | --- | --- |
| SubmitCustomSourceTopicAnalysis | 从自定义数据源提交选题热点分析，返回 TaskId | `aimiaobi:SubmitCustomSourceTopicAnalysis`（create） |
| GetCustomSourceTopicAnalysisTask | 查询任务状态与新闻聚类结果 | `aimiaobi:GetCustomSourceTopicAnalysisTask`（get） |
| ExportCustomSourceAnalysisTask | 导出完整分析结果，返回可公网访问的文件 URL | `aimiaobi:ExportCustomSourceAnalysisTask`（get） |

三个接口均为「全部资源」级授权，不支持资源级授权，无关联操作。可在 OpenAPI Explorer 中直接调试并生成 SDK 示例。

## 支持的分析类型

通过 `AnalysisTypes`（数组，多选）指定，不传默认分析全部；**传空数组则只做聚类、不做选题热点分析**。

| 取值 | 含义 | 前置条件 |
| --- | --- | --- |
| `HotViewPoints` | 热门选题视角分析 | — |
| `WebReviewPoints` | 网友选题视角分析 | 新闻需带 `Comments` |
| `TimedViewPoints` | 时效性选题视角分析 | 建议提供 `PubTime` |
| `FreshViewPoints` | 新颖视角分析 | — |
| `TopicSummary` | 新闻摘要分析 | — |

## 两种分析模式

参见 [SubmitCustomSourceTopicAnalysis](../../raw/_short/api-aimiaobi-2023-08-01-submitcustomsourcetopica-205245308ab89fe9.md)。

1. **原始新闻模式**：传入新闻列表 → 服务端聚类 → 选题策划分析。使用 `News` 或 `FileUrl`（二选一）。
2. **已聚类模式**：直接传入话题列表，跳过聚类直接做选题策划分析。使用 `Topics` 或 `TopicsFileUrl`（二选一）。

## 关键参数

### SubmitCustomSourceTopicAnalysis

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `WorkspaceId` | string | 是 | 业务空间标识 |
| `News` | array\<object\> | 否 | 新闻列表，与 `FileUrl` 二选一 |
| `FileUrl` | string | 否 | 新闻文件 URL，结构同 `News` |
| `FileType` | string | 否 | `json`（JSON 数组）/ `jsonLine`（每行一个 JSON） |
| `MaxTopicSize` | integer | 否 | 最大分析话题数，默认按聚类新闻数倒排取 TOP 50，上限 200 |
| `AnalysisTypes` | array\<string\> | 否 | 分析类型，见上表 |
| `Topics` | array\<object\> | 否 | 已聚类话题列表，与 `TopicsFileUrl` 二选一 |
| `TopicsFileUrl` | string | 否 | 话题列表文件 URL，json line 格式 |

`News` 元素字段：`Title`、`Content`、`Url`、`Source`、`PubTime`（`YYYY-MM-dd HH:mm:ss`）、`Comments`（元素含 `Text`、`PubTime`、`Source`）。

`Topics` 元素字段：`Topic`（话题名）、`News`（HottopicNews 列表）、`CustomField`（自定义字段，可供 `ListHotTopics` 筛选）、`TopicUrl`（仅供 `ListHotTopics` 透传，无其他作用）。

`FileUrl` 文件示例：

```json
[
  {
    "Title": "人工智能技术的发展趋势",
    "Content": "这是一篇关于人工智能技术的示例文章……",
    "Source": "科技日报"
  },
  {
    "Title": "可再生能源的未来",
    "Content": "随着气候变化问题日益严重……",
    "Source": "环保周刊"
  }
]
```

返回 `Data.TaskId`、`Data.TaskName`，外层为统一的 `Code` / `Message` / `RequestId` / `Success` / `HttpStatusCode`。

### GetCustomSourceTopicAnalysisTask

请求参数仅 `WorkspaceId`、`TaskId`（均必填）。返回 `Data` 主要字段：

- `Status`：`PENDING` / `RUNNING` / `SUCCESSED` / `FAILED` / `CANCELED`
- `ErrorMessage`：失败原因
- `ParsedNewsSize`：解析后的新闻数
- `ClusterCount`：聚类后的话题数
- `MaxClusteredTopicNewsSize`：单个聚类中的最大新闻数
- `ClusterResults[]`：`Topic` + `ClusterNews[]`（仅 `Title`、`Url`，**不含正文**）
- `usages`：token 用量，计费项可能为 `quanmiaoMax`、`quanmiaoPlus`
- `rt`：总运行时长（毫秒）

详见 [GetCustomSourceTopicAnalysisTask - 获取自定义源话题分析任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getcustomsourcetopicanal-eb47231ec72f7dad.md)。

### ExportCustomSourceAnalysisTask

请求参数：`WorkspaceId`、`TaskId`（必填），`ExportType`（可选，默认 jsonLine，可选 excel）。返回 `Data` 为可公网访问的文件 URL。

## 使用方式

典型调用链：

1. 调用 `SubmitCustomSourceTopicAnalysis` 提交语料，拿到 `TaskId`。
2. 轮询 `GetCustomSourceTopicAnalysisTask`，直到 `Status` 为 `SUCCESSED`（或 `FAILED` / `CANCELED`），期间可读取聚类统计与 `ClusterResults`。
3. 调用 `ExportCustomSourceAnalysisTask` 获取结果文件 URL，下载解析完整的选题视角分析结果。

> **注意**：`GetCustomSourceTopicAnalysisTask` 的返回体只包含任务状态与聚类结果，**不返回各类视角分析内容**；完整的选题策划结果需通过导出接口获取。

## 导出结果结构

jsonLine 每行一个话题对象（字段为小驼峰，与请求参数的大驼峰不同）：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `topic` | string | 话题名称 |
| `topicSummaryResult` | array\<TopicSummaryResult\> | 话题摘要 |
| `hotViewPointsResult` | HotViewPointsResult | 热门视角 |
| `timedViewPointsResult` | TimedViewPointsResult | 时效性视角 |
| `webReviewPointsResult` | WebReviewPointsResult | 网友视角 |
| `freshViewPointsResult` | FreshViewPointsResult | 新颖视角 |

各视角结构的公共要点：

- 顶层均为 `attitudes` 数组（`TopicSummaryResult` 为 `summaries`）。
- 策划提案统一为 `viewPoints[]`，元素含 `point`（策划方向）、`summary`（概要）、`outlines[]`（`outline` 标题 + `summary` 概要）。
- `HotAttitudeItem` / `WebReviewAttitudeItem` 含 `attitude`、`attitudeType`、`ratio`（该视角在话题中的占比），并分别通过 `news[]`（title/url/source）或 `comments[]`（text/source/url/title）给出证据。
- `TimedAttitudeItem` 以单条新闻为粒度：`docUuid`、`title`、`url`、`source`、`pubTime`。
- `FreshAttitudeItem` 仅含 `viewPoints[]`。
- `SummaryItem` 含 `title`、`summary`、`docList[]`（title/url/source）。

完整字段表见 [ExportCustomSourceAnalysisTask](../../raw/_short/api-aimiaobi-2023-08-01-exportcustomsourceanalys-dde5bfb67e895c5b.md)。

## 限制与注意事项

- **规模上限**：单次最多分析 1 万条新闻；最多产出 200 个聚合话题（由 `MaxTopicSize` 控制，默认 TOP 50）。
- **互斥参数**：`News` / `FileUrl` 二选一；`Topics` / `TopicsFileUrl` 二选一。混用行为未定义，建议只传一组。
- **评论依赖**：`WebReviewPoints` 需要新闻带 `Comments`，否则该维度无有效产出。
- **权限**：三个接口均返回 403 `NoPermission`（`You are not authorized to perform this action.`），优先排查 `WorkspaceId` 取值与 RAM 授权。
- **计费**：`usages` 中可能出现 `quanmiaoMax`、`quanmiaoPlus` 计费项，按 token 计量。
- **导出链接**：返回的是可公网访问 URL，含业务语料，注意及时下载与访问控制。

> **注意**：`WorkspaceId` 在不同文档中描述不一致——Submit 接口写作「百炼业务空间 ID」，示例 `llm-xx`；Get / Export 接口写作「业务空间唯一标识：AgentKey」，示例 `xxxxx_p_efm`。接入时请以控制台实际获取的业务空间标识为准，并在三个接口中保持一致。

> **注意**：`ExportType` 的取值大小写在原文中不统一（说明文字为 `jsonline`，默认值与示例为 `jsonLine`）。建议按 `jsonLine` / `excel` 传入，如遇参数校验失败可尝试全小写形式。

## 来源文档

- [妙策-自定义数据源](../../raw/_short/api-aimiaobi-2023-08-01-dir-tips-custom-data-sou-56622e2b699cf11d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-tips-custom-data-source)
- [SubmitCustomSourceTopicAnalysis](../../raw/_short/api-aimiaobi-2023-08-01-submitcustomsourcetopica-205245308ab89fe9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitcustomsourcetopicanalysis)
- [GetCustomSourceTopicAnalysisTask - 获取自定义源话题分析任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getcustomsourcetopicanal-eb47231ec72f7dad.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getcustomsourcetopicanalysistask)
- [ExportCustomSourceAnalysisTask](../../raw/_short/api-aimiaobi-2023-08-01-exportcustomsourceanalys-dde5bfb67e895c5b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-exportcustomsourceanalysistask)


