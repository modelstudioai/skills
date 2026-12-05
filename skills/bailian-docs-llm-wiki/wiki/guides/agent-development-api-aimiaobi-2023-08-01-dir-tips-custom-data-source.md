# agent development api aimiaobi 2023 08 01 dir tips custom data source

妙策（AiMiaoBi）自定义数据源 API 提供从用户自有新闻数据进行选题热点分析的完整工作流，包括提交分析任务、查询任务结果和导出分析报告三个核心接口。开发者可通过该 API 将批量新闻文章进行聚类，并从热门视角、时效性、网友观点、新颖视角等多个维度生成选题策划建议。本文档汇总了 [妙策-自定义数据源](../../raw/_short/api-aimiaobi-2023-08-01-dir-tips-custom-data-sou-56622e2b699cf11d.md) 目录下所有接口的关键参数与使用方式。

## API 概览

本模块包含以下三个接口，构成异步任务处理的完整链路：

| 接口 | 用途 | RAM Action |
|------|------|------------|
| SubmitCustomSourceTopicAnalysis | 提交选题热点分析任务 | `aimiaobi:SubmitCustomSourceTopicAnalysis` |
| GetCustomSourceTopicAnalysisTask | 查询任务状态与聚类结果 | `aimiaobi:GetCustomSourceTopicAnalysisTask` |
| ExportCustomSourceAnalysisTask | 导出分析结果为文件 | `aimiaobi:ExportCustomSourceAnalysisTask` |

典型调用流程：**提交任务 → 轮询状态 → 导出结果**。

## 支持的分析类型

通过 [SubmitCustomSourceTopicAnalysis](../../raw/_short/api-aimiaobi-2023-08-01-submitcustomsourcetopica-205245308ab89fe9.md) 的 `AnalysisTypes` 参数控制，支持多选：

| 类型标识 | 说明 | 前置条件 |
|----------|------|----------|
| `HotViewPoints` | 热门选题视角分析 | — |
| `WebReviewPoints` | 网友选题视角分析 | 需要提供评论数据（Comments） |
| `TimedViewPoints` | 时效性选题视角分析 | — |
| `FreshViewPoints` | 新颖视角分析 | — |
| `TopicSummary` | 新闻摘要分析 | — |

- 不传 `AnalysisTypes`：默认分析全部类型。
- 传空数组 `[]`：仅做新闻聚类，不做选题热点分析。

## 两种输入模式

### 模式一：原始新闻聚类 + 分析

传入一批新闻文章，系统先聚类再分析。通过 `News`（内联 JSON）或 `FileUrl`（远程文件 URL）二选一提供数据。

**关键限制：**
- 最大支持 **10,000 条**新闻
- 最大产出聚合话题 **200 个**（由 `MaxTopicSize` 控制，默认 TOP 50）

**文件格式：** `FileType` 支持 `json`（JSON 数组）和 `jsonLine`（每行一个 JSON 对象）。

**新闻对象结构：**

```json
{
  "Title": "新闻标题",
  "Content": "新闻正文",
  "Url": "http://www.example.com/xxx.html",
  "Source": "来源名称",
  "PubTime": "2024-01-22 10:29:00",
  "Comments": [
    { "Text": "评论内容" }
  ]
}
```

### 模式二：已聚类话题直接分析

跳过聚类步骤，直接对已有话题进行选题策划分析。通过 `Topics`（内联）或 `TopicsFileUrl`（jsonLine 格式文件）二选一提供数据。

话题对象支持 `CustomField`（自定义字段，可用于后续 ListHotTopics 筛选）和 `TopicUrl`（透传字段）。

## 关键参数速查

### SubmitCustomSourceTopicAnalysis 请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| WorkspaceId | string | 是 | 百炼业务空间 ID |
| News / FileUrl | array / string | 二选一 | 原始新闻数据 |
| FileType | string | 否 | `json` 或 `jsonLine` |
| MaxTopicSize | integer | 否 | 最大话题数，默认 50，上限 200 |
| AnalysisTypes | array\<string\> | 否 | 分析类型列表 |
| Topics / TopicsFileUrl | array / string | 二选一 | 已聚类话题数据 |

返回 `Data.TaskId` 用于后续查询和导出。

### GetCustomSourceTopicAnalysisTask 请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| WorkspaceId | string | 是 | 业务空间 ID |
| TaskId | string | 是 | 提交时返回的任务 ID |

**任务状态枚举：** `PENDING`（待执行）、`RUNNING`（执行中）、`SUCCESSED`（成功）、`FAILED`（失败）、`CANCELED`（已取消）。

返回数据包含 `ClusterResults`（聚类结果列表），每个聚类包含 `Topic`（话题名称）和 `ClusterNews`（新闻标题+URL，不含正文）。同时返回 `ParsedNewsSize`、`ClusterCount`、`MaxClusteredTopicNewsSize` 等统计信息及 token 用量（`usages`）。

### ExportCustomSourceAnalysisTask 请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| WorkspaceId | string | 是 | 业务空间 ID |
| TaskId | string | 是 | 任务 ID |
| ExportType | string | 否 | `jsonLine`（默认）或 `excel` |

返回 `Data` 为可公网访问的文件下载 URL。详细导出结构参见 [ExportCustomSourceAnalysisTask](../../raw/_short/api-aimiaobi-2023-08-01-exportcustomsourceanalys-dde5bfb67e895c5b.md)。

## 导出文件结构

导出的 jsonLine 文件中，每行为一个话题对象，顶层字段：

| 字段 | 说明 |
|------|------|
| `topic` | 话题名称 |
| `topicSummaryResult` | 话题摘要（含引用文档列表） |
| `hotViewPointsResult` | 热门视角分析（含占比、策划提案及提纲） |
| `timedViewPointsResult` | 时效性视角分析（按单篇新闻维度） |
| `webReviewPointsResult` | 网友视角分析（含评论引用及占比） |
| `freshViewPointsResult` | 新颖视角分析 |

每种视角的策划提案（ViewPointItem）统一包含 `point`（方向）、`summary`（概要）、`outlines`（提纲列表，每项含 `outline` + `summary`）。

## 使用示例

```python
# 1. 提交分析任务
submit_response = client.submit_custom_source_topic_analysis(
    WorkspaceId="your_workspace_id",
    FileUrl="https://example.com/news.json",
    FileType="json",
    MaxTopicSize=50,
    AnalysisTypes=["HotViewPoints", "TopicSummary"]
)
task_id = submit_response["Data"]["TaskId"]

# 2. 轮询任务状态
while True:
    result = client.get_custom_source_topic_analysis_task(
        WorkspaceId="your_workspace_id",
        TaskId=task_id
    )
    status = result["Data"]["Status"]
    if status in ("SUCCESSED", "FAILED", "CANCELED"):
        break
    time.sleep(5)

# 3. 导出结果
export_response = client.export_custom_source_analysis_task(
    WorkspaceId="your_workspace_id",
    TaskId=task_id,
    ExportType="jsonLine"
)
download_url = export_response["Data"]
```

## 限制与注意事项

- **权限要求：** 所有接口均需对应 RAM Action 授权，资源类型为全部资源（`*`）。WorkspaceId 错误会返回 HTTP 403 `NoPermission`。
- **计费项：** token 消耗记录在 `usages` 字段中，可能涉及 `quanmiaoMax`、`quanmiaoPlus` 付费项。
- **异步模型：** 提交后需轮询 GetCustomSourceTopicAnalysisTask 获取状态，建议间隔 5-10 秒。
- **数据互斥：** `News` 与 `FileUrl` 二选一；`Topics` 与 `TopicsFileUrl` 二选一。两组输入模式不可混用。

> **注意：** GetCustomSourceTopicAnalysisTask 返回的 `ClusterResults` 仅包含聚类后的新闻标题和 URL（不含正文），完整的选题分析结果需通过 ExportCustomSourceAnalysisTask 导出获取。查询接口侧重于任务状态监控和聚类概览，而非最终分析内容。

- **调试工具：** 所有接口均可在 [OpenAPI Explorer](https://api.aliyun.com/api/AiMiaoBi/2023-08-01/) 中在线调试并自动生成 SDK 代码。

## 来源文档

- [GetCustomSourceTopicAnalysisTask - 获取自定义源话题分析任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getcustomsourcetopicanal-eb47231ec72f7dad.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getcustomsourcetopicanalysistask)
- [妙策-自定义数据源](../../raw/_short/api-aimiaobi-2023-08-01-dir-tips-custom-data-sou-56622e2b699cf11d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-tips-custom-data-source)
- [SubmitCustomSourceTopicAnalysis](../../raw/_short/api-aimiaobi-2023-08-01-submitcustomsourcetopica-205245308ab89fe9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitcustomsourcetopicanalysis)
- [ExportCustomSourceAnalysisTask](../../raw/_short/api-aimiaobi-2023-08-01-exportcustomsourceanalys-dde5bfb67e895c5b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-exportcustomsourceanalysistask)


