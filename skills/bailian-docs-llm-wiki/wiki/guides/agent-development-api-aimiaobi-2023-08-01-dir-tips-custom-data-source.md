# agent development api aimiaobi 2023 08 01 dir tips custom data source

妙策自定义数据源 API 提供了一组异步接口，用于对开发者自行提供的新闻数据进行聚类与选题视角分析。整个流程分为三步：提交分析任务、轮询获取结果、导出分析报告。该 API 属于 AiMiaoBi（2023-08-01）版本，适用于内容策划、热点追踪等场景。

## API 总览

根据 [妙策-自定义数据源](../../raw/_short/api-aimiaobi-2023-08-01-dir-tips-custom-data-sou-56622e2b699cf11d.md) 目录，本模块包含以下三个接口：

| 接口 | 用途 | RAM Action |
|---|---|---|
| `SubmitCustomSourceTopicAnalysis` | 提交选题热点分析任务 | `aimiaobi:SubmitCustomSourceTopicAnalysis` (create) |
| `GetCustomSourceTopicAnalysisTask` | 查询任务状态与聚类结果 | `aimiaobi:GetCustomSourceTopicAnalysisTask` (get) |
| `ExportCustomSourceAnalysisTask` | 导出分析结果为文件 | `aimiaobi:ExportCustomSourceAnalysisTask` (get) |

所有接口的资源类型均为"全部资源"，不支持资源级授权。

## 支持的分析模式

[SubmitCustomSourceTopicAnalysis](../../raw/_short/api-aimiaobi-2023-08-01-submitcustomsourcetopica-205245308ab89fe9.md) 支持两种输入模式：

### 模式一：原始新闻 → 聚类 + 选题分析

传入一批新闻文章，系统先进行新闻聚类，再对聚合后的话题执行选题策划分析。

- **数据来源**：`News`（JSON 数组）或 `FileUrl`（指向 JSON 文件的 URL），二选一。
- **文件格式**：通过 `FileType` 指定，支持 `json`（JSON 数组）和 `jsonLine`（每行一个 JSON 对象）。
- **最大新闻数**：10,000 条。
- **最大话题数**：由 `MaxTopicSize` 控制，默认取聚类后 TOP 50，上限 200。

每条新闻的字段结构：

```json
{
  "Title": "新闻标题",
  "Content": "新闻正文",
  "Url": "http://www.example.com/xxx.html",
  "Source": "来源名称",
  "Comments": [
    { "Text": "评论内容", "PubTime": "2024-01-22 10:29:00" }
  ]
}
```

### 模式二：已聚类话题 → 直接选题分析

跳过聚类步骤，直接传入已组织好的话题列表进行分析。

- **数据来源**：`Topics`（JSON 数组）或 `TopicsFileUrl`（jsonLine 格式文件 URL），二选一。
- 每个 Topic 对象包含 `Topic`（话题名称）、`News`（新闻列表）、`CustomField`（自定义筛选字段）、`TopicUrl`（透传 URL）。

## 关键参数说明

### 提交任务（SubmitCustomSourceTopicAnalysis）

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `WorkspaceId` | string | 是 | 百炼业务空间 ID |
| `FileUrl` | string | 否 | 新闻文件 URL，与 `News` 二选一 |
| `FileType` | string | 否 | `json` 或 `jsonLine` |
| `News` | array\<object\> | 否 | 新闻列表，与 `FileUrl` 二选一 |
| `MaxTopicSize` | integer | 否 | 最大话题数，默认 50，上限 200 |
| `AnalysisTypes` | array\<string\> | 否 | 分析类型，不传则全部分析；传空数组则仅聚类 |
| `Topics` | array\<object\> | 否 | 已聚类话题列表，与 `TopicsFileUrl` 二选一 |
| `TopicsFileUrl` | string | 否 | 话题文件 URL（jsonLine 格式） |

**AnalysisTypes 可选值：**

| 值 | 含义 | 前置条件 |
|---|---|---|
| `HotViewPoints` | 热门选题视角分析 | — |
| `WebReviewPoints` | 网友选题视角分析 | 新闻需包含评论数据 |
| `TimedViewPoints` | 时效性选题视角分析 | — |
| `FreshViewPoints` | 新颖视角分析 | — |
| `TopicSummary` | 新闻摘要分析 | — |

返回值为 `TaskId`，用于后续查询和导出。

### 查询任务（GetCustomSourceTopicAnalysisTask）

根据 [GetCustomSourceTopicAnalysisTask - 获取自定义源话题分析任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getcustomsourcetopicanal-eb47231ec72f7dad.md)，请求参数为 `WorkspaceId` + `TaskId`。

返回的核心字段：

| 字段 | 说明 |
|---|---|
| `Status` | 任务状态：`PENDING` / `RUNNING` / `SUCCESSED` / `FAILED` / `CANCELED` |
| `ParsedNewsSize` | 解析后的新闻数量 |
| `ClusterCount` | 聚类后的文档簇数量 |
| `MaxClusteredTopicNewsSize` | 最大簇中的新闻数量 |
| `ClusterResults` | 聚类结果列表，每项含 `Topic`（话题名）和 `ClusterNews`（新闻标题+URL，不含正文） |
| `usages` | token 消耗，付费项可能为 `quanmiaoMax` 或 `quanmiaoPlus` |
| `rt` | 总运行时长（毫秒） |

> **注意**：`Status` 字段中成功状态的拼写为 `SUCCESSED`（非标准英文 `SUCCEEDED`），开发时请以实际返回值为准进行字符串匹配。

### 导出结果（ExportCustomSourceAnalysisTask）

根据 [ExportCustomSourceAnalysisTask](../../raw/_short/api-aimiaobi-2023-08-01-exportcustomsourceanalys-dde5bfb67e895c5b.md)，请求参数为 `WorkspaceId` + `TaskId` + `ExportType`。

- `ExportType` 支持 `jsonLine`（默认）和 `excel`。
- 返回的 `Data` 字段为一个可公网访问的文件下载 URL。

导出的 jsonLine 文件中，每行对应一个话题，包含以下分析结果字段：

| 字段 | 对应 AnalysisType | 核心内容 |
|---|---|---|
| `topicSummaryResult` | TopicSummary | 话题摘要列表（标题、摘要、引用文档） |
| `hotViewPointsResult` | HotViewPoints | 热门视角及占比、策划提案（方向+概要+提纲） |
| `timedViewPointsResult` | TimedViewPoints | 按时间维度的选题策划提案 |
| `webReviewPointsResult` | WebReviewPoints | 网友评论视角及占比、策划提案 |
| `freshViewPointsResult` | FreshViewPoints | 新颖视角的策划提案 |

每种视角的策划提案（ViewPointItem）结构统一为：`point`（选题方向）、`summary`（概要）、`outlines`（提纲列表，每项含 `outline` 标题和 `summary` 概要）。

## 典型调用流程

```
1. 调用 SubmitCustomSourceTopicAnalysis
   ├─ 传入 WorkspaceId + News/FileUrl（或 Topics/TopicsFileUrl）
   ├─ 可选指定 AnalysisTypes、MaxTopicSize
   └─ 获得 TaskId

2. 轮询 GetCustomSourceTopicAnalysisTask
   ├─ 传入 WorkspaceId + TaskId
   ├─ 检查 Status 是否为 SUCCESSED
   └─ 获取 ClusterResults（聚类概览）

3. 调用 ExportCustomSourceAnalysisTask
   ├─ 传入 WorkspaceId + TaskId + ExportType
   └─ 获得下载 URL，获取完整分析报告
```

## 限制与注意事项

- **新闻数量上限**：单次提交最多 10,000 条新闻。
- **话题数量上限**：`MaxTopicSize` 最大值为 200，默认 50。
- **评论依赖**：`WebReviewPoints` 分析要求新闻数据中包含 `Comments` 字段，否则无法产出网友视角结果。
- **仅聚类模式**：将 `AnalysisTypes` 设为空数组 `[]` 可跳过选题分析，仅执行新闻聚类。
- **权限错误**：三个接口均可能返回 HTTP 403 / `NoPermission`，需检查 `WorkspaceId` 是否正确以及 RAM 策略是否授权。
- **计费项**：token 消耗通过 `usages` 字段返回，涉及 `quanmiaoMax` 和 `quanmiaoPlus` 两种付费项。
- **调试工具**：所有接口均可在 [OpenAPI Explorer](https://api.aliyun.com/api/AiMiaoBi/2023-08-01/) 中在线调试并自动生成 SDK 代码示例。

## 来源文档

- [GetCustomSourceTopicAnalysisTask - 获取自定义源话题分析任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getcustomsourcetopicanal-eb47231ec72f7dad.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getcustomsourcetopicanalysistask)
- [妙策-自定义数据源](../../raw/_short/api-aimiaobi-2023-08-01-dir-tips-custom-data-sou-56622e2b699cf11d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-tips-custom-data-source)
- [SubmitCustomSourceTopicAnalysis](../../raw/_short/api-aimiaobi-2023-08-01-submitcustomsourcetopica-205245308ab89fe9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitcustomsourcetopicanalysis)
- [ExportCustomSourceAnalysisTask](../../raw/_short/api-aimiaobi-2023-08-01-exportcustomsourceanalys-dde5bfb67e895c5b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-exportcustomsourceanalysistask)


