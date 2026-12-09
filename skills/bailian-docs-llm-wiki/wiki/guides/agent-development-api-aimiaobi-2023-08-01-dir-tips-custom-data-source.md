# agent development api aimiaobi 2023 08 01 dir tips custom data source

妙策（AiMiaoBi）自定义数据源 API 提供从用户自有新闻/文章数据中进行选题热点分析的完整工作流，包括提交分析任务、查询任务结果和导出分析报告三个核心接口。该 API 组属于 `AiMiaoBi/2023-08-01` 版本，支持新闻聚类与多维度选题视角分析（热门视角、时效性视角、网友视角、新颖视角及话题摘要）。开发者可通过异步任务模式完成大规模新闻数据的智能选题策划。

## API 概览

本目录包含以下三个接口，构成完整的异步分析流水线：

| 接口 | 用途 | RAM Action |
|------|------|------------|
| [SubmitCustomSourceTopicAnalysis](../../raw/_short/api-aimiaobi-2023-08-01-submitcustomsourcetopica-205245308ab89fe9.md) | 提交自定义数据源选题分析任务 | `aimiaobi:SubmitCustomSourceTopicAnalysis` (create) |
| [GetCustomSourceTopicAnalysisTask](../../raw/_short/api-aimiaobi-2023-08-01-getcustomsourcetopicanal-eb47231ec72f7dad.md) | 获取分析任务状态与聚类结果 | `aimiaobi:GetCustomSourceTopicAnalysisTask` (get) |
| [ExportCustomSourceAnalysisTask](../../raw/_short/api-aimiaobi-2023-08-01-exportcustomsourceanalys-dde5bfb67e895c5b.md) | 导出分析结果为文件下载链接 | `aimiaobi:ExportCustomSourceAnalysisTask` (get) |

所有接口的资源类型均为"全部资源"，不支持资源级授权。

## 两种分析模式

### 模式一：原始新闻 → 聚类 → 选题分析

传入一批新闻文章，系统先进行新闻聚类，再对聚合后的话题执行选题策划分析。

**关键参数：**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `WorkspaceId` | string | 是 | 百炼业务空间 ID |
| `News` | array\<object\> | 否 | 新闻列表（与 `FileUrl` 二选一） |
| `FileUrl` | string | 否 | 新闻文件 URL（与 `News` 二选一） |
| `FileType` | string | 否 | 文件格式：`json`（JSON 数组）或 `jsonLine`（逐行 JSON） |
| `MaxTopicSize` | integer | 否 | 最大产出话题数，默认 TOP50，上限 200 |
| `AnalysisTypes` | array\<string\> | 否 | 分析类型，不传则全部分析；传空数组则仅聚类不做选题分析 |

**News 对象结构：**

```json
{
  "Title": "新闻标题",
  "Content": "新闻正文",
  "Url": "http://www.example.com/xxx.html",
  "Source": "来源名称",
  "Comments": [
    {
      "Text": "评论内容",
      "PubTime": "2024-01-22 10:29:00"
    }
  ]
}
```

### 模式二：已聚类话题 → 直接选题分析

跳过聚类步骤，直接传入已组织好的话题及其关联新闻进行分析。

**关键参数：**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `Topics` | array\<object\> | 否 | 话题列表（与 `TopicsFileUrl` 二选一） |
| `TopicsFileUrl` | string | 否 | 话题文件 URL，jsonLine 格式（与 `Topics` 二选一） |

每个 Topic 对象包含 `Topic`（话题名称）、`News`（新闻列表）、`CustomField`（自定义筛选字段）和 `TopicUrl`（透传 URL）。

## 支持的分析类型（AnalysisTypes）

| 枚举值 | 含义 | 前置条件 |
|--------|------|----------|
| `HotViewPoints` | 热门选题视角分析 | — |
| `WebReviewPoints` | 网友选题视角分析 | 新闻需包含评论数据 |
| `TimedViewPoints` | 时效性选题视角分析 | — |
| `FreshViewPoints` | 新颖视角分析 | — |
| `TopicSummary` | 新闻摘要分析 | — |

## 使用流程

```
1. 调用 SubmitCustomSourceTopicAnalysis → 获得 TaskId
2. 轮询 GetCustomSourceTopicAnalysisTask(TaskId) → 等待 Status == "SUCCESSED"
3. 调用 ExportCustomSourceAnalysisTask(TaskId, ExportType) → 获得下载 URL
```

### 任务状态枚举

| Status | 含义 |
|--------|------|
| `PENDING` | 待执行 |
| `RUNNING` | 执行中 |
| `SUCCESSED` | 成功 |
| `FAILED` | 失败 |
| `CANCELED` | 已取消 |

### 查询结果关键字段

`GetCustomSourceTopicAnalysisTask` 返回的 `Data` 中包含：

- **ParsedNewsSize**：解析后的新闻总数
- **ClusterCount**：聚类后的话题数量
- **MaxClusteredTopicNewsSize**：单个话题下最大新闻数
- **ClusterResults**：聚类结果列表，每项含 `Topic`（话题名）和 `ClusterNews`（新闻标题+URL，不含正文）
- **usages**：token 消耗统计（付费项为 `quanmiaoMax` / `quanmiaoPlus`）
- **rt**：总运行时长（毫秒）

### 导出格式

通过 `ExportType` 参数控制：

| 值 | 格式 |
|----|------|
| `jsonLine`（默认） | 每行一个 JSON 对象 |
| `excel` | Excel 文件 |

导出的 JSON 结构中，每个话题对象包含以下分析结果字段：

| 字段 | 对应分析类型 |
|------|-------------|
| `topicSummaryResult` | TopicSummary |
| `hotViewPointsResult` | HotViewPoints |
| `timedViewPointsResult` | TimedViewPoints |
| `webReviewPointsResult` | WebReviewPoints |
| `freshViewPointsResult` | FreshViewPoints |

每种视角结果均包含 `viewPoints` 列表，每个选题提案含 `point`（方向）、`summary`（概要）和 `outlines`（提纲列表）。

## 限制与注意事项

- **新闻数量上限**：单次提交最多支持 **10,000 条**新闻。
- **话题数量上限**：`MaxTopicSize` 最大值为 **200**。
- **权限要求**：所有接口均需对应 RAM Action 授权，`WorkspaceId` 错误会返回 `403 NoPermission`。
- **评论依赖**：`WebReviewPoints` 分析需要新闻数据中包含 `Comments` 字段，否则无法生成网友视角结果。
- **计费项**：token 消耗涉及 `quanmiaoMax` 和 `quanmiaoPlus` 两个付费项，具体用量通过查询接口的 `usages` 字段获取。

> **注意**：`GetCustomSourceTopicAnalysisTask` 返回的成功状态拼写为 `SUCCESSED`（非标准英文 `SUCCEEDED`），开发时请以实际返回值为准进行字符串匹配。

> **注意**：`SubmitCustomSourceTopicAnalysis` 文档中 `WorkspaceId` 示例值为 `llm-xx`，而 `GetCustomSourceTopicAnalysisTask` 和 `ExportCustomSourceAnalysisTask` 中示例值为 `xxxxx_p_efm`，两者均指百炼业务空间 ID（AgentKey），实际使用时请统一填写您的真实 WorkspaceId。

## 来源文档

- [妙策-自定义数据源](../../raw/_short/api-aimiaobi-2023-08-01-dir-tips-custom-data-sou-56622e2b699cf11d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-tips-custom-data-source)
- [GetCustomSourceTopicAnalysisTask - 获取自定义源话题分析任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getcustomsourcetopicanal-eb47231ec72f7dad.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getcustomsourcetopicanalysistask)
- [SubmitCustomSourceTopicAnalysis](../../raw/_short/api-aimiaobi-2023-08-01-submitcustomsourcetopica-205245308ab89fe9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitcustomsourcetopicanalysis)
- [ExportCustomSourceAnalysisTask](../../raw/_short/api-aimiaobi-2023-08-01-exportcustomsourceanalys-dde5bfb67e895c5b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-exportcustomsourceanalysistask)


