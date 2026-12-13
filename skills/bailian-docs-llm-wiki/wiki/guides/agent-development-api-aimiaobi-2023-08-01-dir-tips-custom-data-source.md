# agent development api aimiaobi 2023 08 01 dir tips custom data source

本页汇总百炼「妙策」自定义数据源相关的 OpenAPI（产品代号 `AiMiaoBi`，版本 `2023-08-01`）。这组接口用于把自有的新闻/文章（可带评论）提交给妙策做聚类与选题视角分析，异步获取任务结果，并把结果导出为 jsonLine 或 Excel。整体是「提交任务 → 轮询结果 → 导出文件」的三段式异步流程，接口清单见 [妙策-自定义数据源](../../raw/_short/api-aimiaobi-2023-08-01-dir-tips-custom-data-sou-56622e2b699cf11d.md)。

## 接口清单

| 接口 | 作用 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| SubmitCustomSourceTopicAnalysis | 提交聚类 + 选题热点分析任务，返回 `TaskId` | `aimiaobi:SubmitCustomSourceTopicAnalysis` | create |
| GetCustomSourceTopicAnalysisTask | 查询任务状态与聚类结果 | `aimiaobi:GetCustomSourceTopicAnalysisTask` | get |
| ExportCustomSourceAnalysisTask | 导出分析结果，返回可公网访问的文件 URL | `aimiaobi:ExportCustomSourceAnalysisTask` | get |

三个接口均为「全部资源」级授权，不支持资源级授权，无条件关键字与关联操作。可在 OpenAPI Explorer 中直接调试并生成 SDK 示例。

## 支持的分析能力

通过 `AnalysisTypes`（数组，多选）控制，不传表示全部分析；**传空数组表示只聚类、不做选题热点分析**。

| 取值 | 含义 | 依赖 |
| --- | --- | --- |
| `HotViewPoints` | 热门选题视角分析 | — |
| `WebReviewPoints` | 网友选题视角分析 | 输入需带 `Comments` |
| `TimedViewPoints` | 时效性选题视角分析 | 建议提供 `PubTime` |
| `FreshViewPoints` | 新颖视角分析 | — |
| `TopicSummary` | 新闻摘要分析 | — |

底层模型能力由妙策服务封装，计费项体现在返回的 `usages` 中，可能出现的付费项为 `quanmiaoMax`、`quanmiaoPlus`（token 数量）。

## 两种输入模式

详见 [SubmitCustomSourceTopicAnalysis](../../raw/_short/api-aimiaobi-2023-08-01-submitcustomsourcetopica-205245308ab89fe9.md)。

**模式 A：原始新闻 → 聚类 → 选题分析**

- `News`（数组）与 `FileUrl`（字符串）**二选一**；使用 `FileUrl` 时文件结构须与 `News` 一致。
- `FileType`：`json`（JSON 数组）或 `jsonLine`（每行一个 JSON）。
- `MaxTopicSize`：最大产出话题数，默认按聚类后新闻数量倒排取 TOP50，上限 200。

**模式 B：已聚类话题 → 直接选题分析**

- `Topics`（数组）与 `TopicsFileUrl`（jsonLine 格式 URL）**二选一**。
- `Topics[].Topic` 为话题名，`Topics[].News` 为 `HottopicNews` 结构列表。
- `CustomField`：自定义字段，后续可通过 `ListHotTopics` 按该字段筛选。
- `TopicUrl`：仅作 `ListHotTopics` 透传，无其他作用。

### News 对象字段

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `Title` | string | 新闻标题 |
| `Content` | string | 新闻正文 |
| `Url` | string | 新闻链接 |
| `Source` | string | 新闻来源，如「百度」 |
| `PubTime` | string | 发布时间，格式 `YYYY-MM-dd HH:mm:ss` |
| `Comments` | array\<object\> | 评论列表，元素含 `Text` |

`FileUrl` 指向的文件示例：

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

## 关键参数与返回

### 公共请求参数

- `WorkspaceId`（string，必填）：百炼业务空间 ID，三个接口都需要。
- `TaskId`（string，必填）：查询与导出接口的任务标识，来自提交接口的 `Data.TaskId`。

> **注意**：`WorkspaceId` 在不同文档中描述不一致——[SubmitCustomSourceTopicAnalysis](../../raw/_short/api-aimiaobi-2023-08-01-submitcustomsourcetopica-205245308ab89fe9.md) 标注为「百炼业务空间 ID」（示例 `llm-xx`），而查询/导出接口标注为「业务空间唯一标识：AgentKey」（示例 `xxxxx_p_efm`）。实际调用请统一使用控制台获取的百炼业务空间 ID，并保证同一任务的提交、查询、导出使用同一值，否则会返回 403 `NoPermission`。

### 提交返回

```json
{
  "Code": "NoData",
  "Data": { "TaskId": "3f7045e099474ba28ceca1b4eb6d6e21", "TaskName": "任务名称" },
  "HttpStatusCode": 200,
  "Message": "success",
  "RequestId": "1813ceee-7fe5-41b4-87e5-982a4d18cca5",
  "Success": true
}
```

### 查询返回（核心字段）

| 字段 | 说明 |
| --- | --- |
| `Data.Status` | `PENDING` 待执行 / `RUNNING` 执行中 / `SUCCESSED` 成功 / `FAILED` 失败 / `CANCELED` 已取消 |
| `Data.ErrorMessage` | 任务级错误信息 |
| `Data.ParsedNewsSize` | 解析文件后的新闻数量 |
| `Data.ClusterCount` | 聚类后的文档（话题）数量 |
| `Data.MaxClusteredTopicNewsSize` | 单个话题聚合到的最大新闻数 |
| `Data.ClusterResults[]` | 聚类结果：`Topic` + `ClusterNews[]`（仅 `Title`、`Url`，**不含正文**） |
| `Data.usages` | token 用量 map，key 为计费项 |
| `Data.rt` | 总运行时长（毫秒） |

> **注意**：成功状态的字面量是 `SUCCESSED`（非标准拼写 `SUCCEEDED`），判断时请严格按文档取值。另外正常返回示例中 `Code` 仍为 `NoData`，判断成功应以 `Success` / `HttpStatusCode` 为准，不要依赖 `Code`。完整字段见 [GetCustomSourceTopicAnalysisTask - 获取自定义源话题分析任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getcustomsourcetopicanal-eb47231ec72f7dad.md)。

## 使用方式（推荐流程）

1. 调用 `SubmitCustomSourceTopicAnalysis`，选择模式 A 或 B，设置 `AnalysisTypes` 与 `MaxTopicSize`，记录 `Data.TaskId`。
2. 轮询 `GetCustomSourceTopicAnalysisTask`，直到 `Status` 为 `SUCCESSED`（或 `FAILED` / `CANCELED` 时终止并读取 `ErrorMessage`）。建议指数退避，避免高频轮询。
3. 调用 `ExportCustomSourceAnalysisTask` 获取结果文件 URL，下载解析。

导出接口参数与返回（见 [ExportCustomSourceAnalysisTask](../../raw/_short/api-aimiaobi-2023-08-01-exportcustomsourceanalys-dde5bfb67e895c5b.md)）：

- `ExportType`：默认 `jsonLine`，可选 Excel 格式。
- `Data`：string，可公网访问的文件 URL。

> **注意**：导出格式取值大小写在原文中不统一（描述里写作 `jsonline`，默认值与示例写作 `jsonLine`）。建议按示例传 `jsonLine`；Excel 传 `excel`。

### 导出文件结构（jsonLine，每行一个话题对象）

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `topic` | string | 话题名称 |
| `topicSummaryResult` | array\<TopicSummaryResult\> | 话题摘要，含 `summaries[].title/summary/docList` |
| `hotViewPointsResult` | HotViewPointsResult | `attitudes[]`：`attitude`、`attitudeType`、`ratio`、`news[]`、`viewPoints[]` |
| `timedViewPointsResult` | TimedViewPointsResult | `attitudes[]`：`docUuid`、`title`、`url`、`source`、`pubTime`、`viewPoints[]` |
| `webReviewPointsResult` | WebReviewPointsResult | `attitudes[]`：`attitude`、`attitudeType`、`ratio`、`comments[]`、`viewPoints[]` |
| `freshViewPointsResult` | FreshViewPointsResult | `attitudes[].viewPoints[]` |

各视角的策划提案（`viewPoints`）结构一致：`point`（策划方向）、`summary`（概要）、`outlines[]`（`outline` 提纲标题 + `summary` 提纲概要）。引用文档统一为 `title` / `url` / `source`；网友评论为 `text` / `source` / `url` / `title`。

## 限制与注意事项

- **输入规模**：单次最多 1 万条新闻；最多产出 200 个聚合话题（由 `MaxTopicSize` 控制，默认 TOP50）。
- **互斥参数**：`News` 与 `FileUrl` 二选一；`Topics` 与 `TopicsFileUrl` 二选一。同时传入的行为文档未定义，避免混用。
- **评论依赖**：`WebReviewPoints` 需要输入包含 `Comments`，否则该视角无有效结果。
- **仅聚类场景**：`AnalysisTypes` 传空数组可只做聚类，节省 token；不传则默认全量分析，费用更高。
- **查询结果不含正文**：`ClusterNews` 只返回 `Title` 与 `Url`，需要正文与完整策划提案请走导出接口。
- **权限**：三个接口均返回 403 `NoPermission`（`You are not authorized to perform this action.`），排查方向为 `WorkspaceId` 取值与 RAM 授权。更多错误码见 AiMiaoBi 2023-08-01 错误中心。
- **导出 URL 为公网可访问**：包含业务分析内容，注意下载后及时落库并控制分发范围。
- **计费**：按 `usages` 中的 `quanmiaoMax` / `quanmiaoPlus` token 用量计费，可用 `rt` 观察耗时。

## 来源文档

- [妙策-自定义数据源](../../raw/_short/api-aimiaobi-2023-08-01-dir-tips-custom-data-sou-56622e2b699cf11d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-tips-custom-data-source)
- [GetCustomSourceTopicAnalysisTask - 获取自定义源话题分析任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getcustomsourcetopicanal-eb47231ec72f7dad.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getcustomsourcetopicanalysistask)
- [SubmitCustomSourceTopicAnalysis](../../raw/_short/api-aimiaobi-2023-08-01-submitcustomsourcetopica-205245308ab89fe9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitcustomsourcetopicanalysis)
- [ExportCustomSourceAnalysisTask](../../raw/_short/api-aimiaobi-2023-08-01-exportcustomsourceanalys-dde5bfb67e895c5b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-exportcustomsourceanalysistask)


