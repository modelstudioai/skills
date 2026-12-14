# agent development api aimiaobi 2023 08 01 dir tips openapi

本文档汇总了百炼平台“妙策”（AiMiaoBi）Agent 开发中关于内容聚合与选题视角分析的 OpenAPI 接口。主要涵盖提交任务、获取任务结果以及自定义分析等核心功能，旨在帮助开发者通过 API 实现新闻热点挖掘、观点分析及文章聚类自动化流程。所有接口均基于 `2023-08-01` 版本，需配合有效的 `AgentKey` 进行调用。

## 核心功能模块

该 API 集合主要提供两类核心能力：**内容聚合**与**选题视角分析**。

### 1. 内容聚合 (Doc Cluster)
用于将多篇文档根据语义相似度进行聚类，生成主题摘要和标题。适用于从海量资讯中提取热点事件或整理相关报道。
*   **提交任务**：[SubmitDocClusterTask - 提交内容聚合任务](../../raw/_short/api-aimiaobi-2023-08-01-submitdocclustertask-54ca4a8668e488bc.md)
*   **获取结果**：[GetDocClusterTask - 获取内容聚合任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getdocclustertask-8b6e25a105e3999f.md)

### 2. 选题视角分析 (Topic Selection Perspective)
针对特定主题或文档集，从多个维度（如热门、新颖、时效性、网评等）分析观点并生成大纲。支持标准分析和自定义 Prompt 分析两种模式。
*   **标准分析**：
    *   提交：[SubmitTopicSelectionPerspectiveAnalysisTask - 提交选题热点分析任务](../../raw/_short/api-aimiaobi-2023-08-01-submittopicselectionpers-122ab8b66568eb05.md)
    *   获取：[GetTopicSelectionPerspectiveAnalysisTask - 获取选题视角分析任务结果](../../raw/_short/api-aimiaobi-2023-08-01-gettopicselectionperspec-ef7ec32a61ba11fd.md)
*   **自定义分析**：允许用户传入特定的 `Prompt` 来引导观点生成方向。
    *   提交：[SubmitCustomTopicSelectionPerspectiveAnalysisTask - 提交自定义热点选题视角分析任务](../../raw/_short/api-aimiaobi-2023-08-01-submitcustomtopicselecti-e062bab5658516ce.md)
    *   获取：[GetCustomTopicSelectionPerspectiveAnalysisTask - 获取自定义选题视角分析任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getcustomtopicselectionp-9fc38ab6a2f293a9.md)

## 关键参数说明

所有接口均需包含以下基础鉴权参数：

| 参数名 | 类型 | 必填 | 描述 |
| :--- | :--- | :--- | :--- |
| `AgentKey` | string | 是 | 业务空间唯一标识。需在控制台获取，格式通常为 `xxxxx_p_efm`。 |

不同接口的特有参数如下：

### 内容聚合接口 (`SubmitDocClusterTask`)
*   `Documents`: 数组，包含待聚类的文档对象。每个对象需包含 `Content` (必填)，可选 `Title`, `DocId`。
*   `TopicCount`: 整数，最大聚合总数。
*   `TitleLength` / `SummaryLength`: 整数，限制生成标题和摘要的字数。

### 选题分析接口 (`SubmitTopicSelectionPerspectiveAnalysisTask`)
*   `Documents` 或 `Topic`: 二者至少传一个。若传 `Documents`，需包含 `Content`；若仅传 `Topic`，系统将基于全网数据进行分析。
*   `PerspectiveTypes`: 数组，指定要分析的视角类型。可选值包括：
    *   `TopicSummary`: 主题事件摘要
    *   `HotViewPoints`: 热门视角选题
    *   `TimedViewPoints`: 时效视角选题
    *   `WebReviewPoints`: 网评视角选题
    *   `FreshViewPoints`: 新颖视角选题
    *   *注：默认为空，表示分析所有类型。*

### 自定义选题分析接口 (`SubmitCustomTopicSelectionPerspectiveAnalysisTask`)
*   `Prompt`: 字符串，**必填**。用于定义自定义观点生成的输入提示词。
*   `Documents` 或 `Topic`: 同标准分析接口，二者至少传一个。

## 使用方式与工作流

由于这些任务均为异步处理，推荐采用 **“提交 -> 轮询状态 -> 获取结果”** 的工作流：

1.  **提交任务**：调用对应的 `Submit...Task` 接口。成功响应中将返回 `TaskId`。
2.  **查询状态**：使用返回的 `TaskId` 调用对应的 `Get...Task` 接口。
3.  **判断完成**：检查返回参数中的 `Status` 字段。
    *   `PENDING`: 待执行
    *   `RUNNING`: 执行中
    *   `SUCCESSED`: 成功（注意拼写为 SUCCESSED，非 SUCCESS）
    *   `FAILED`: 失败
    *   `SUSPENDED`: 暂停
    *   `CANCELED`: 取消
4.  **解析结果**：当 `Status` 为 `SUCCESSED` 时，解析 `Data` 字段中的具体业务数据（如 `Topics` 列表或 `ViewPoints` 结构）。

> **注意**：在 [GetTopicSelectionPerspectiveAnalysisTask](../../raw/_short/api-aimiaobi-2023-08-01-gettopicselectionperspec-ef7ec32a61ba11fd.md) 和 [GetCustomTopicSelectionPerspectiveAnalysisTask](../../raw/_short/api-aimiaobi-2023-08-01-getcustomtopicselectionp-9fc38ab6a2f293a9.md) 的文档描述中，`TaskId` 被标记为“否”（非必填），但在实际业务逻辑中，获取特定任务结果必须依赖提交时返回的 `TaskId`。若未填写 `TaskId`，系统可能无法定位到具体的历史任务实例，建议始终显式传递 `TaskId`。

## 限制与注意事项

1.  **权限配置**：调用前需确保 RAM 用户或角色拥有对应操作的权限。例如，提交任务需要 `aimiaobi:SubmitDocClusterTask` (create 级别)，获取结果需要 `aimiaobi:GetDocClusterTask` (get 级别)。
2.  **文档 ID 一致性**：在 [SubmitDocClusterTask](../../raw/_short/api-aimiaobi-2023-08-01-submitdocclustertask-54ca4a8668e488bc.md) 中，如果部分文档传入了 `DocId` 而部分未传，会导致报错。要么全部不传（系统使用索引），要么全部传入唯一的 `DocId`。
3.  **调试工具**：阿里云提供了 OpenAPI Explorer，可直接在线运行接口并自动生成 SDK 代码示例，免去手动计算签名的麻烦。
4.  **错误码**：遇到异常时，请查阅各接口文档末尾链接至的“错误中心”，以获取详细的错误码含义及排查建议。

## 来源文档

- [SubmitDocClusterTask - 提交内容聚合任务](../../raw/_short/api-aimiaobi-2023-08-01-submitdocclustertask-54ca4a8668e488bc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitdocclustertask)
- [GetTopicSelectionPerspectiveAnalysisTask - 获取选题视角分析任务结果](../../raw/_short/api-aimiaobi-2023-08-01-gettopicselectionperspec-ef7ec32a61ba11fd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-gettopicselectionperspectiveanalysistask)
- [GetDocClusterTask - 获取内容聚合任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getdocclustertask-8b6e25a105e3999f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdocclustertask)
- [SubmitCustomTopicSelectionPerspectiveAnalysisTask - 提交自定义热点选题视角分析任务](../../raw/_short/api-aimiaobi-2023-08-01-submitcustomtopicselecti-e062bab5658516ce.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitcustomtopicselectionperspectiveanalysistask)
- [GetCustomTopicSelectionPerspectiveAnalysisTask - 获取自定义选题视角分析任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getcustomtopicselectionp-9fc38ab6a2f293a9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getcustomtopicselectionperspectiveanalysistask)
- [妙策-openapi](../../raw/_short/api-aimiaobi-2023-08-01-dir-tips-openapi-590ed30ea4fff28a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-tips-openapi)
- [SubmitTopicSelectionPerspectiveAnalysisTask - 提交选题热点分析任务](../../raw/_short/api-aimiaobi-2023-08-01-submittopicselectionpers-122ab8b66568eb05.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submittopicselectionperspectiveanalysistask)


