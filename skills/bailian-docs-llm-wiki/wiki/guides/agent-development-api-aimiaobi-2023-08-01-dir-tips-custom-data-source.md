# agent development api aimiaobi 2023 08 01 dir tips custom data source

本文档介绍百炼平台“妙策”产品中基于自定义数据源的选题热点分析 API。该功能允许开发者提交新闻列表或话题列表，通过异步任务进行聚类、视角分析及摘要生成，并支持结果导出。核心流程包括提交分析任务、轮询获取任务状态及结果、以及导出最终分析报告。

## 核心功能与接口概览

自定义数据源分析主要包含三个核心接口，构成完整的异步处理链路：

1.  **SubmitCustomSourceTopicAnalysis**：提交分析任务。支持传入原始新闻数据（`News` 数组或 `FileUrl`）或已聚类的话题数据（`Topics` 数组或 `TopicsFileUrl`）。
2.  **GetCustomSourceTopicAnalysisTask**：查询任务执行状态及中间结果。返回任务状态（PENDING/RUNNING/SUCCESSED/FAILED）、聚类统计信息及 Token 消耗详情。
3.  **ExportCustomSourceAnalysisTask**：导出最终分析结果。支持 JSON Line 或 Excel 格式，返回可公网访问的文件 URL。

详细接口定义请参考 [妙策-自定义数据源](../../raw/_short/api-aimiaobi-2023-08-01-dir-tips-custom-data-sou-56622e2b699cf11d.md)。

## 关键参数说明

### SubmitCustomSourceTopicAnalysis (提交任务)

*   **WorkspaceId** (必填): 百炼业务空间 ID。
*   **输入模式二选一**:
    *   **模式 A (原始新闻)**: 提供 `News` 数组或 `FileUrl`。系统会自动进行新闻聚类。
        *   `News` 对象需包含 `Title`, `Content`, `Url`, `PubTime`, `Source` 等字段。若需网友视角分析，必须提供 `Comments` 列表。
        *   `MaxTopicSize`: 控制最大分析话题数，默认 TOP50，最大 200。
    *   **模式 B (预聚类话题)**: 提供 `Topics` 数组或 `TopicsFileUrl`。跳过聚类步骤，直接进行选题策划分析。
*   **AnalysisTypes** (可选): 指定分析维度。不传则默认分析全部类型。
    *   `HotViewPoints`: 热门选题视角
    *   `WebReviewPoints`: 网友选题视角 (依赖评论数据)
    *   `TimedViewPoints`: 时效性选题视角
    *   `FreshViewPoints`: 新颖视角
    *   `TopicSummary`: 新闻摘要
*   **CustomField / TopicUrl**: 用于透传自定义标识，便于后续在 `ListHotTopics` 中筛选或展示。

具体参数结构及示例请参见 [SubmitCustomSourceTopicAnalysis](../../raw/_short/api-aimiaobi-2023-08-01-submitcustomsourcetopica-205245308ab89fe9.md)。

### GetCustomSourceTopicAnalysisTask (查询结果)

*   **TaskId** (必填): 提交任务时返回的唯一 ID。
*   **Status**: 关注此字段判断任务是否完成 (`SUCCESSED`)。
*   **ClusterResults**: 当任务成功时，返回聚合后的话题列表及其包含的新闻标题和 URL。注意此处不包含正文内容。
*   **usages**: 返回 Token 使用量，可能涉及 `quanmiaoMax` 或 `quanmiaoPlus` 计费项。

### ExportCustomSourceAnalysisTask (导出报告)

*   **ExportType**: 默认为 `jsonLine`，也可选择 `excel`。
*   **Data**: 返回一个临时有效的公网下载链接。导出的 JSON 文件包含详细的视角分析结果，如 `hotViewPointsResult` (含态度占比、引用文章、策划提案)、`timedViewPointsResult` 等结构化数据。

## 使用方式与最佳实践

1.  **准备数据**:
    *   若使用 `FileUrl`，确保文件格式为 JSON 数组或 JSON Line。JSON 数组示例如下：
        ```json
        [
          { "Title": "...", "Content": "...", "Source": "..." }
        ]
        ```
    *   若需进行“网友视角”分析，务必在 `News` 对象中填充 `Comments` 字段。

2.  **提交任务**:
    *   调用 `SubmitCustomSourceTopicAnalysis`，获取 `TaskId`。
    *   建议根据业务需求显式指定 `AnalysisTypes` 以节省计算资源。

3.  **轮询状态**:
    *   定期调用 `GetCustomSourceTopicAnalysisTask` 检查 `Status`。
    *   当状态变为 `SUCCESSED` 后，可获取初步的聚类结果 (`ClusterResults`)。

4.  **获取完整报告**:
    *   调用 `ExportCustomSourceAnalysisTask` 获取包含所有视角分析细节的最终文件 URL。
    *   解析导出的 JSON 文件，提取 `viewPoints` 中的 `point` (策划方向) 和 `outlines` (提纲) 用于内容创作。

> **注意**：关于 `News` 字段的数量限制，文档指出“支持分析的新闻数最大支持 1w 条”，但 `MaxTopicSize` 参数描述中提到“默认情况下会按照聚类后的新闻数量倒排，取 TOP50...最大 200 条”。这意味着虽然输入上限高，但实际产出的聚合话题数量受 `MaxTopicSize` 严格限制，超出部分将被忽略或合并。此外，`GetCustomSourceTopicAnalysisTask` 返回的 `ClusterResults` 仅包含标题和 URL，如需正文或详细分析内容，必须通过 `ExportCustomSourceAnalysisTask` 获取。

## 限制与注意事项

*   **权限要求**: 所有接口均需配置 RAM 权限，Action 分别为 `aimiaobi:SubmitCustomSourceTopicAnalysis` (Create), `aimiaobi:GetCustomSourceTopicAnalysisTask` (Get), `aimiaobi:ExportCustomSourceAnalysisTask` (Get)。
*   **错误处理**: 常见错误码 `403 NoPermission` 通常由 `WorkspaceId` 赋值错误或权限不足引起。
*   **异步特性**: 分析过程耗时较长，严禁同步等待。必须采用轮询机制。
*   **数据一致性**: 若使用 `TopicsFileUrl`，文件格式必须为 JSON Line（每行一个 JSON 对象），而非标准 JSON 数组。

## 来源文档

- [妙策-自定义数据源](../../raw/_short/api-aimiaobi-2023-08-01-dir-tips-custom-data-sou-56622e2b699cf11d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-tips-custom-data-source)
- [SubmitCustomSourceTopicAnalysis](../../raw/_short/api-aimiaobi-2023-08-01-submitcustomsourcetopica-205245308ab89fe9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitcustomsourcetopicanalysis)
- [GetCustomSourceTopicAnalysisTask - 获取自定义源话题分析任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getcustomsourcetopicanal-eb47231ec72f7dad.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getcustomsourcetopicanalysistask)
- [ExportCustomSourceAnalysisTask](../../raw/_short/api-aimiaobi-2023-08-01-exportcustomsourceanalys-dde5bfb67e895c5b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-exportcustomsourceanalysistask)


