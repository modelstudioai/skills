# agent development api aimiaobi 2023 08 01 dir tips openapi

本文档汇总了百炼平台妙策（AiMiaoBi）Agent 开发中关于内容聚合与选题视角分析的 OpenAPI 接口。主要涵盖提交任务、获取结果以及自定义分析视角的核心功能，旨在帮助开发者通过 API 实现新闻热点的自动聚类与多维度选题生成。所有接口均基于 `2023-08-01` 版本，需配合有效的 `AgentKey` 进行调用。

## 核心功能模块

该系列 API 主要提供两类能力：**内容聚合**与**选题视角分析**。

### 1. 内容聚合 (Doc Cluster)
用于将多篇文档按主题进行聚类，生成标题和摘要。
*   **提交任务**：[SubmitDocClusterTask - 提交内容聚合任务](../../raw/_short/api-aimiaobi-2023-08-01-submitdocclustertask-54ca4a8668e488bc.md)
*   **获取结果**：[GetDocClusterTask - 获取内容聚合任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getdocclustertask-8b6e25a105e3999f.md)

### 2. 选题视角分析 (Topic Selection Perspective)
支持对热点事件进行多视角分析，包括热门、时效、网评、新颖等维度，也支持自定义 Prompt 分析。
*   **标准分析**：
    *   [SubmitTopicSelectionPerspectiveAnalysisTask - 提交选题热点分析任务](../../raw/_short/api-aimiaobi-2023-08-01-submittopicselectionpers-122ab8b66568eb05.md)
    *   [GetTopicSelectionPerspectiveAnalysisTask - 获取选题视角分析任务结果](../../raw/_short/api-aimiaobi-2023-08-01-gettopicselectionperspec-ef7ec32a61ba11fd.md)
*   **自定义分析**：
    *   [SubmitCustomTopicSelectionPerspectiveAnalysisTask - 提交自定义热点选题视角分析任务](../../raw/_short/api-aimiaobi-2023-08-01-submitcustomtopicselecti-e062bab5658516ce.md)
    *   [GetCustomTopicSelectionPerspectiveAnalysisTask - 获取自定义选题视角分析任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getcustomtopicselectionp-9fc38ab6a2f293a9.md)

## 关键参数说明

所有接口均需传入 `AgentKey`（业务空间唯一标识）。以下是各接口的核心请求参数差异：

| 接口类型 | 必填参数 | 可选/条件参数 | 说明 |
| :--- | :--- | :--- | :--- |
| **SubmitDocClusterTask** | `AgentKey`, `Documents` | `TopicCount`, `TitleLength`, `SummaryLength` | `Documents` 数组中每个对象必须包含 `Content`。若部分文档传 `DocId` 而部分不传，会报错；建议全传或全不传。 |
| **GetDocClusterTask** | `AgentKey`, `TaskId` | - | `TaskId` 由提交任务时返回。 |
| **SubmitTopicSelection...** | `AgentKey` | `Documents`, `Topic`, `PerspectiveTypes` | `Documents` 与 `Topic` 二者至少传一个。`PerspectiveTypes` 默认为空表示分析所有视角。 |
| **SubmitCustomTopic...** | `AgentKey`, `Prompt` | `Documents`, `Topic` | `Prompt` 为必填项，用于定义自定义观点的分析逻辑。 |
| **Get...Task** | `AgentKey`, `TaskId` | - | 注意：在部分 Get 接口文档描述中提及 TaskId 默认无需填写，但实际调用获取特定任务结果时通常需显式传入提交时获得的 `TaskId`。 |

## 使用方式与工作流

这些 API 采用**异步任务模式**，典型调用流程如下：

1.  **提交任务**：调用 `Submit...Task` 接口，传入待处理的数据（如文档列表或主题词）。
2.  **获取 TaskId**：从响应中提取 `Data.TaskId`。
3.  **轮询结果**：定期调用对应的 `Get...Task` 接口，传入 `AgentKey` 和 `TaskId`。
4.  **判断状态**：检查返回数据中的 `Status` 字段。
    *   `PENDING`: 待执行
    *   `RUNNING`: 执行中
    *   `SUCCESSED`: 成功（此时可解析 `Topics` 或 `ViewPoints` 等业务数据）
    *   `FAILED`: 失败（查看 `ErrorMessage`）

> **注意**：在 [GetDocClusterTask](../../raw/_short/api-aimiaobi-2023-08-01-getdocclustertask-8b6e25a105e3999f.md) 和 [GetTopicSelectionPerspectiveAnalysisTask](../../raw/_short/api-aimiaobi-2023-08-01-gettopicselectionperspec-ef7ec32a61ba11fd.md) 的参数描述中，提到“TaskId 默认无需填写，系统将自动生成”，这通常适用于对话场景中的上下文关联。但在本系列的独立任务查询场景中，为了获取特定提交任务的结果，**必须**传入之前提交接口返回的 `TaskId`。请开发者以实际调试为准，避免混淆。

## 限制与注意事项

1.  **权限配置**：调用前需在 RAM 策略中授予相应的 Action 权限，例如 `aimiaobi:SubmitDocClusterTask` 和 `aimiaobi:GetDocClusterTask`。
2.  **文档格式**：
    *   在内容聚合中，`Document` 对象的 `Content` 是必填项。
    *   在选题分析中，若传入 `Documents`，其内部 `Content` 也是必填项。
3.  **视角类型枚举**：标准选题分析支持的 `PerspectiveType` 包括：
    *   `TopicSummary`: 主题事件摘要
    *   `HotViewPoints`: 热门视角选题
    *   `TimedViewPoints`: 时效视角选题
    *   `WebReviewPoints`: 网评视角选题
    *   `FreshViewPoints`: 新颖视角选题
4.  **错误处理**：所有接口返回结构统一包含 `Success` (boolean), `Code` (string), `Message` (string)。务必检查 `Success` 字段而非仅依赖 HTTP 状态码。详细错误码请参考阿里云 API 错误中心。

## 来源文档

- [妙策-openapi](../../raw/_short/api-aimiaobi-2023-08-01-dir-tips-openapi-590ed30ea4fff28a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-tips-openapi)
- [SubmitDocClusterTask - 提交内容聚合任务](../../raw/_short/api-aimiaobi-2023-08-01-submitdocclustertask-54ca4a8668e488bc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitdocclustertask)
- [GetDocClusterTask - 获取内容聚合任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getdocclustertask-8b6e25a105e3999f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdocclustertask)
- [SubmitTopicSelectionPerspectiveAnalysisTask - 提交选题热点分析任务](../../raw/_short/api-aimiaobi-2023-08-01-submittopicselectionpers-122ab8b66568eb05.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submittopicselectionperspectiveanalysistask)
- [GetTopicSelectionPerspectiveAnalysisTask - 获取选题视角分析任务结果](../../raw/_short/api-aimiaobi-2023-08-01-gettopicselectionperspec-ef7ec32a61ba11fd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-gettopicselectionperspectiveanalysistask)
- [SubmitCustomTopicSelectionPerspectiveAnalysisTask - 提交自定义热点选题视角分析任务](../../raw/_short/api-aimiaobi-2023-08-01-submitcustomtopicselecti-e062bab5658516ce.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitcustomtopicselectionperspectiveanalysistask)
- [GetCustomTopicSelectionPerspectiveAnalysisTask - 获取自定义选题视角分析任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getcustomtopicselectionp-9fc38ab6a2f293a9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getcustomtopicselectionperspectiveanalysistask)


