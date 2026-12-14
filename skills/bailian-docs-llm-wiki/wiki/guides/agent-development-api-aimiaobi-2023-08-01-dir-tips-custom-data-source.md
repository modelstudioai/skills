# agent development api aimiaobi 2023 08 01 dir tips custom data source

本文档介绍百炼平台“妙策”产品中基于自定义数据源的选题热点分析 API。该功能允许开发者提交新闻列表或话题列表，通过异步任务进行聚类、视角分析及摘要生成，并支持结果导出。核心流程包括提交分析任务、轮询获取任务状态及结果、以及导出最终分析报告。

## 核心功能与接口概览

自定义数据源分析主要包含三个核心接口，构成完整的异步处理闭环：

1.  **SubmitCustomSourceTopicAnalysis**：提交分析任务。支持传入原始新闻数据（`News`）或已聚类的话题数据（`Topics`），系统将根据配置执行聚类及多维度的选题视角分析。
2.  **GetCustomSourceTopicAnalysisTask**：查询任务进度与中间结果。用于轮询任务状态（PENDING/RUNNING/SUCCESSED/FAILED），获取聚类后的话题数量、解析的新闻数量等元数据。
3.  **ExportCustomSourceAnalysisTask**：导出最终分析结果。将分析完成的详细报告（如热门视角、网友观点、时效性分析等）导出为 JSON Line 或 Excel 格式。

详见 [妙策-自定义数据源](../../raw/_short/api-aimiaobi-2023-08-01-dir-tips-custom-data-sou-56622e2b699cf11d.md) 中的接口索引。

## 关键参数说明

### SubmitCustomSourceTopicAnalysis (提交任务)

*   **WorkspaceId** (必填): 百炼业务空间 ID。
*   **输入数据源** (二选一):
    *   `News` / `FileUrl`: 传入原始新闻列表。支持最大 1w 条新闻。若使用 `FileUrl`，需指定 `FileType` (json/jsonLine)。
    *   `Topics` / `TopicsFileUrl`: 传入已聚类的主题列表。适用于跳过聚类步骤，直接对特定话题进行深入分析的场景。
*   **MaxTopicSize**: 控制聚合后产出的最大话题数量，默认 TOP50，最大支持 200 个。
*   **AnalysisTypes**: 指定分析维度，多选。若不传则默认分析全部类型；传空数组则仅做聚类不做选题分析。可选值包括：
    *   `HotViewPoints`: 热门选题视角
    *   `WebReviewPoints`: 网友选题视角（需数据中包含评论）
    *   `TimedViewPoints`: 时效性选题视角
    *   `FreshViewPoints`: 新颖视角
    *   `TopicSummary`: 新闻摘要

具体字段结构及示例请参考 [SubmitCustomSourceTopicAnalysis](../../raw/_short/api-aimiaobi-2023-08-01-submitcustomsourcetopica-205245308ab89fe9.md)。

### GetCustomSourceTopicAnalysisTask (查询状态)

*   **WorkspaceId** & **TaskId** (必填): 用于定位具体的异步任务。
*   **返回关键字段**:
    *   `Status`: 任务状态。只有当状态为 `SUCCESSED` 时，方可调用导出接口。
    *   `ClusterResults`: 初步的聚类结果，包含话题名称 (`Topic`) 和关联的新闻标题/URL。
    *   `usages`: Token 消耗统计，涉及 `quanmiaoMax` 或 `quanmiaoPlus` 计费项。

### ExportCustomSourceAnalysisTask (导出结果)

*   **ExportType**: 指定导出格式，支持 `jsonline` (默认) 或 `excel`。
*   **返回内容**: 一个可公网访问的 URL，指向生成的文件。JSON Line 格式中每行代表一个话题的详细分析对象，包含 `hotViewPointsResult`、`timedViewPointsResult` 等深层嵌套结构。

> **注意**：在 [ExportCustomSourceAnalysisTask](../../raw/_short/api-aimiaobi-2023-08-01-exportcustomsourceanalys-dde5bfb67e895c5b.md) 文档中，`WorkspaceId` 的描述被标记为“业务空间唯一标识：AgentKey”，而在其他接口中通常描述为“百炼业务空间 ID”。在实际开发中，请确保传入的是正确的 Workspace ID，而非 Agent Key，除非您的集成环境有特殊映射逻辑。建议以控制台实际显示的 Workspace ID 为准。

## 使用方式与最佳实践

1.  **准备数据**：
    *   若数据量较小，可直接在请求体中构造 `News` 数组。
    *   若数据量较大（接近 1w 条上限），建议使用 `FileUrl` 方式，将数据上传至 OSS 或其他可公网访问的地址，并确保文件格式符合 JSON 或 JSON Line 规范。
2.  **提交任务**：
    *   调用 `SubmitCustomSourceTopicAnalysis`，记录返回的 `TaskId`。
3.  **轮询状态**：
    *   定期调用 `GetCustomSourceTopicAnalysisTask` 检查 `Status`。
    *   监控 `ParsedNewsSize` 和 `ClusterCount` 以确认数据处理进度。
4.  **获取结果**：
    *   当 `Status` 变为 `SUCCESSED` 后，调用 `ExportCustomSourceAnalysisTask` 获取下载链接。
    *   解析导出的 JSON Line 文件，提取各视角的策划提案 (`viewPoints`) 和提纲 (`outlines`) 用于后续应用展示。

## 限制与注意事项

*   **权限要求**：所有接口均需 RAM 用户具备对应的 `aimiaobi:*` 操作权限。若遇到 `403 NoPermission` 错误，请优先检查 `WorkspaceId` 是否正确以及 RAM 策略是否生效。
*   **数据依赖**：若要启用 `WebReviewPoints`（网友视角分析），输入的 `News` 对象中必须包含 `Comments` 字段，否则该部分分析可能为空或失败。
*   **性能考量**：分析过程为异步计算，耗时取决于新闻数量和选择的分析维度。建议在业务侧设置合理的超时重试机制。
*   **Token 计费**：任务完成后，`GetCustomSourceTopicAnalysisTask` 返回的 `usages` 字段会显示 Token 消耗情况，请注意成本控制。

## 来源文档

- [妙策-自定义数据源](../../raw/_short/api-aimiaobi-2023-08-01-dir-tips-custom-data-sou-56622e2b699cf11d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-tips-custom-data-source)
- [SubmitCustomSourceTopicAnalysis](../../raw/_short/api-aimiaobi-2023-08-01-submitcustomsourcetopica-205245308ab89fe9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitcustomsourcetopicanalysis)
- [ExportCustomSourceAnalysisTask](../../raw/_short/api-aimiaobi-2023-08-01-exportcustomsourceanalys-dde5bfb67e895c5b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-exportcustomsourceanalysistask)
- [GetCustomSourceTopicAnalysisTask - 获取自定义源话题分析任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getcustomsourcetopicanal-eb47231ec72f7dad.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getcustomsourcetopicanalysistask)


