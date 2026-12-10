# agent development api aimiaobi 2023 08 01 dir tips custom data source

妙策（AiMiaoBi）自定义数据源 API 提供从用户自有新闻数据进行选题热点分析的完整工作流，包括提交分析任务、查询任务结果和导出分析数据三个核心接口。开发者可以将自有新闻语料接入妙策的聚类与选题策划能力，获取热门视角、时效性视角、网友视角、新颖视角等多维度分析结果。本文档基于 [妙策-自定义数据源](../../raw/_short/api-aimiaobi-2023-08-01-dir-tips-custom-data-sou-56622e2b699cf11d.md) 目录下的三篇 API 参考整理而成。

---

## 接口总览

| 接口 | 用途 | RAM Action |
|------|------|------------|
| SubmitCustomSourceTopicAnalysis | 提交自定义数据源的选题热点分析任务 | `aimiaobi:SubmitCustomSourceTopicAnalysis` |
| GetCustomSourceTopicAnalysisTask | 轮询/获取分析任务状态与聚类结果 | `aimiaobi:GetCustomSourceTopicAnalysisTask` |
| ExportCustomSourceAnalysisTask | 将分析结果导出为 jsonLine 或 Excel 文件 | `aimiaobi:ExportCustomSourceAnalysisTask` |

所有接口的资源类型均为"全部资源"，不支持资源级授权。

---

## 支持的分析模式

根据 [SubmitCustomSourceTopicAnalysis](../../raw/_short/api-aimiaobi-2023-08-01-submitcustomsourcetopica-205245308ab89fe9.md)，系统支持两种输入模式：

### 模式一：原始新闻 → 聚类 → 选题分析

传入一批新闻文章，系统先进行新闻聚类，再对聚合后的话题执行选题策划分析。

- 通过 `News`（JSON 数组）或 `FileUrl`（指向 JSON 文件的 URL）二选一传入
- 最大支持 **10,000 条**新闻
- 聚类后默认取 TOP 50 话题进行分析，可通过 `MaxTopicSize` 调整，上限 **200**

### 模式二：已聚类话题 → 直接选题分析

跳过聚类步骤，直接传入已组织好的话题列表。

- 通过 `Topics`（JSON 数组）或 `TopicsFileUrl`（jsonLine 格式文件 URL）二选一传入

### 分析类型（AnalysisTypes）

| 枚举值 | 含义 | 前置条件 |
|--------|------|----------|
| `HotViewPoints` | 热门选题视角分析 | — |
| `WebReviewPoints` | 网友选题视角分析 | 需要新闻附带评论数据 |
| `TimedViewPoints` | 时效性选题视角分析 | — |
| `FreshViewPoints` | 新颖视角分析 | — |
| `TopicSummary` | 新闻摘要分析 | — |

- 不传该参数：默认分析全部类型
- 传空数组 `[]`：仅做聚类，不做选题热点分析

---

## 关键参数说明

### 提交任务（SubmitCustomSourceTopicAnalysis）

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `WorkspaceId` | string | **是** | 百炼业务空间 ID |
| `FileUrl` | string | 否 | 新闻文件 URL，与 `News` 二选一 |
| `FileType` | string | 否 | `json`（数组格式）或 `jsonLine`（行格式） |
| `News` | array\<object\> | 否 | 新闻列表，与 `FileUrl` 二选一 |
| `MaxTopicSize` | integer | 否 | 最大分析话题数，默认 50，上限 200 |
| `AnalysisTypes` | array\<string\> | 否 | 分析类型多选，见上表 |
| `Topics` | array\<object\> | 否 | 已聚类话题列表，与 `TopicsFileUrl` 二选一 |
| `TopicsFileUrl` | string | 否 | 话题列表文件 URL（jsonLine 格式） |

**News 对象结构：**

```json
{
  "Title": "新闻标题",
  "Content": "新闻正文",
  "Url": "http://example.com/news.html",
  "Source": "来源名称",
  "Comments": [
    {
      "Text": "评论内容",
      "PubTime": "2024-01-22 10:29:00"
    }
  ]
}
```

**返回：** 成功时返回 `Data.TaskId`，用于后续查询和导出。

### 查询任务（GetCustomSourceTopicAnalysisTask）

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `WorkspaceId` | string | **是** | 业务空间标识 |
| `TaskId` | string | **是** | 提交时返回的任务 ID |

**任务状态枚举：** `PENDING` → `RUNNING` → `SUCCESSED` / `FAILED` / `CANCELED`

返回数据包含 `ParsedNewsSize`（解析新闻数）、`ClusterCount`（聚类话题数）、`ClusterResults`（聚类详情）以及 `usages`（token 消耗，计费项为 `quanmiaoMax` / `quanmiaoPlus`）。

详细字段参见 [GetCustomSourceTopicAnalysisTask - 获取自定义源话题分析任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getcustomsourcetopicanal-eb47231ec72f7dad.md)。

### 导出结果（ExportCustomSourceAnalysisTask）

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `WorkspaceId` | string | **是** | 业务空间标识 |
| `TaskId` | string | **是** | 任务 ID |
| `ExportType` | string | 否 | `jsonLine`（默认）或 `excel` |

返回 `Data` 为可公网访问的文件下载 URL。

---

## 典型调用流程

```
1. 调用 SubmitCustomSourceTopicAnalysis 提交新闻数据
   ↓ 获得 TaskId
2. 轮询 GetCustomSourceTopicAnalysisTask 直到 Status = SUCCESSED
   ↓ 确认完成
3. 调用 ExportCustomSourceAnalysisTask 获取导出文件 URL
   ↓
4. 下载并解析 jsonLine / Excel 文件
```

---

## 导出文件结构

根据 [ExportCustomSourceAnalysisTask](../../raw/_short/api-aimiaobi-2023-08-01-exportcustomsourceanalys-dde5bfb67e895c5b.md)，jsonLine 每行为一个话题对象，顶层字段：

| 字段 | 类型 | 说明 |
|------|------|------|
| `topic` | string | 话题名称 |
| `topicSummaryResult` | object | 话题摘要（含 summaries → title/summary/docList） |
| `hotViewPointsResult` | object | 热门视角（含 attitudes → attitude/ratio/viewPoints） |
| `timedViewPointsResult` | object | 时效性视角（含 attitudes → pubTime/viewPoints） |
| `webReviewPointsResult` | object | 网友视角（含 attitudes → comments/viewPoints） |
| `freshViewPointsResult` | object | 新颖视角（含 attitudes → viewPoints） |

每个视角的 `viewPoints` 数组中，单项结构统一为：

```json
{
  "point": "选题策划方向",
  "summary": "方向概要",
  "outlines": [
    { "outline": "提纲标题", "summary": "提纲概要" }
  ]
}
```

---

## 限制与注意事项

| 项目 | 限制 |
|------|------|
| 单次最大新闻数 | 10,000 条 |
| 最大聚类话题数 | 200（由 `MaxTopicSize` 控制） |
| 默认分析话题数 | TOP 50（按聚类新闻数量倒排） |
| 文件格式 | `json`（数组）或 `jsonLine`（逐行） |
| 时间格式 | `YYYY-MM-dd HH:mm:ss` |
| 权限错误 | HTTP 403 / `NoPermission`，检查 WorkspaceId 是否正确 |

> **注意**：`WorkspaceId` 在提交接口文档中描述为"百炼业务空间 ID"（示例 `llm-xx`），而在查询和导出接口中描述为"业务空间唯一标识：AgentKey"（示例 `xxxxx_p_efm`）。实际使用时请确认你的业务空间标识格式，两者应为同一值，以控制台实际展示为准。

> **注意**：`WebReviewPoints`（网友视角分析）要求输入新闻中包含 `Comments` 评论数据，否则该维度无法产出有效结果。如果你的数据源不含评论，建议在 `AnalysisTypes` 中排除该项以减少不必要的计算开销。

## 来源文档

- [妙策-自定义数据源](../../raw/_short/api-aimiaobi-2023-08-01-dir-tips-custom-data-sou-56622e2b699cf11d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-tips-custom-data-source)
- [SubmitCustomSourceTopicAnalysis](../../raw/_short/api-aimiaobi-2023-08-01-submitcustomsourcetopica-205245308ab89fe9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitcustomsourcetopicanalysis)
- [GetCustomSourceTopicAnalysisTask - 获取自定义源话题分析任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getcustomsourcetopicanal-eb47231ec72f7dad.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getcustomsourcetopicanalysistask)
- [ExportCustomSourceAnalysisTask](../../raw/_short/api-aimiaobi-2023-08-01-exportcustomsourceanalys-dde5bfb67e895c5b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-exportcustomsourceanalysistask)


