# agent development api aimiaobi 2023 08 01 dir miaoce enterprise voc mining

妙策企业 VOC（Voice of Customer）挖掘 API 提供了一套完整的异步任务处理流程，支持从模板校验、任务提交到结果查询与导出的全链路操作。该功能允许开发者利用大模型对企业评论、工单或对话数据进行标签挖掘、分类统计及观点总结。所有接口均基于阿里云百炼平台，需通过 WorkspaceId 进行业务空间隔离。

## 核心工作流与 API 列表

VOC 挖掘通常遵循“校验 -> 提交 -> 轮询/查询 -> 导出”的标准流程。以下是各阶段对应的关键接口：

| 阶段 | API 名称 | 描述 |
| :--- | :--- | :--- |
| **准备** | `ValidateUploadTemplate` | 校验上传的 Excel/CSV 模板格式及内容合法性 [原文标题](../../raw/_short/api-aimiaobi-2023-08-01-validateuploadtemplate-66737360c2dfa698.md) |
| **执行** | `SubmitEnterpriseVocAnalysisTask` | 提交异步分析任务，返回 TaskId [原文标题](../../raw/_short/api-aimiaobi-2023-08-01-submitenterprisevocanaly-3dc1a2175631556e.md) |
| **监控** | `GetEnterpriseVocAnalysisTask` | 获取任务状态（PENDING/RUNNING/SUCCESSED/FAILED）及统计概览 [原文标题](../../raw/_short/api-aimiaobi-2023-08-01-getenterprisevocanalysis-007980209765d6cc.md) |
| **详情** | `ListAnalysisTagDetailByTaskId` | 分页获取具体的标签挖掘明细数据 |
| **分类** | `GetCategoriesByTaskId` | 获取挖掘结果中的分类树结构及数量分布 |
| **导出** | `ExportAnalysisTagDetailByTaskId` | 生成临时 URL 下载包含详细结果的 Excel 文件 |

## 关键参数说明

### 通用必填参数
*   **WorkspaceId**: 阿里云百炼业务空间唯一标识。所有接口均需传入此参数以定位资源归属。
*   **TaskId**: 任务唯一 ID。在提交任务后由系统生成，后续查询、导出等操作需依赖此 ID。

### SubmitEnterpriseVocAnalysisTask 特有参数
提交任务是配置挖掘逻辑的核心环节，主要参数包括：
*   **ModelId**: 指定用于分析的大模型 ID（如 `qwen-max`）。
*   **MaterialType**: 素材类型，可选 `shortContent`（长短评论/工单）或 `dialogue`（对话）。
*   **FileKey / Contents**: 
    *   若使用文件上传，需提供 `FileKey`（OSS 路径）。
    *   若直接传入文本，需在 `Contents` 数组中提供待挖掘的素材对象。
*   **ContentTags**: 定义需要挖掘的内容标签。每个标签对象包含：
    *   `TagName`: 标签名称。
    *   `TagTaskType`: 任务类型，支持 `singleTagValue`（单标签）、`multiTagValues`（多标签）、`summaryAndOverview`（总结概括）、`filter`（筛选）。
    *   `TagDefinePrompt` / `TagValueDefinePrompt`: 用于指导模型如何识别和定义标签值的 Prompt。
*   **PositiveSample**: 可选，提供正面样本文件或内容以提升准确率。

> **注意**：在 `SubmitEnterpriseVocAnalysisTask` 文档中，`TaskId` 的描述提到“默认无需填写，系统将自动生成”，但在其他查询类接口（如 `GetEnterpriseVocAnalysisTask`）中 `TaskId` 为必填项。开发者需注意区分“提交时不传”与“后续查询必传”的逻辑差异。

## 使用方式示例

### 1. 提交分析任务
调用 `SubmitEnterpriseVocAnalysisTask`，传入 WorkspaceId、模型 ID 及标签定义。成功响应将返回 `Data.TaskId`。

```json
{
  "WorkspaceId": "xxxx",
  "ModelId": "qwen-max",
  "MaterialType": "shortContent",
  "ContentTags": [
    {
      "TagName": "情感倾向",
      "TagTaskType": "singleTagValue",
      "TagValueDefinePrompt": "是,否"
    }
  ]
}
```

### 2. 查询任务状态
使用返回的 `TaskId` 调用 `GetEnterpriseVocAnalysisTask`。建议采用轮询机制，直到 `Status` 变为 `SUCCESSED` 或 `FAILED`。

### 3. 获取明细与导出
*   **分页查询**：调用 `ListAnalysisTagDetailByTaskId`，可通过 `NextToken` 和 `MaxResults` 控制分页，适合前端展示或后端数据处理。
*   **文件导出**：调用 `ExportAnalysisTagDetailByTaskId`，返回一个有效期为 1 小时的临时 URL，指向生成的 `.xlsx` 文件。

## 限制与注意事项

1.  **异步处理特性**：VOC 挖掘为耗时操作，提交后不会立即返回结果。必须通过轮询 `GetEnterpriseVocAnalysisTask` 检查状态，避免频繁请求导致限流。
2.  **导出链接时效性**：`ExportAnalysisTagDetailByTaskId` 返回的下载 URL 仅有效 **1 小时**，请在获取后立即下载并持久化存储。
3.  **权限配置**：所有接口均需要在 RAM 策略中授予对应的 Action 权限（如 `aimiaobi:SubmitEnterpriseVocAnalysisTask`），否则将返回鉴权错误。
4.  **Token 消耗**：任务完成后，`GetEnterpriseVocAnalysisTask` 的返回结果中包含 `Usage` 字段，记录了输入和输出的 Token 数，可用于成本核算。
5.  **模板校验前置**：建议在正式提交大规模数据前，先使用 `ValidateUploadTemplate` 校验文件格式，避免因格式错误导致任务失败。

## 来源文档

- [妙策-企业VOC挖掘](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaoce-enterprise-vo-a7ab49071e679b62.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-miaoce-enterprise-voc-mining)
- [ExportAnalysisTagDetailByTaskId - 导出标签挖掘结果](../../raw/_short/api-aimiaobi-2023-08-01-exportanalysistagdetailb-b8456d8de7d22dff.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-exportanalysistagdetailbytaskid)
- [ValidateUploadTemplate - 校验VOC上传模板](../../raw/_short/api-aimiaobi-2023-08-01-validateuploadtemplate-66737360c2dfa698.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-validateuploadtemplate)
- [SubmitEnterpriseVocAnalysisTask - 提交企业VOC分析任务](../../raw/_short/api-aimiaobi-2023-08-01-submitenterprisevocanaly-3dc1a2175631556e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitenterprisevocanalysistask)
- [ListAnalysisTagDetailByTaskId - 根据任务ID获取标签分析明细列表](../../raw/_short/api-aimiaobi-2023-08-01-listanalysistagdetailbyt-e0dcf88e65760df1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listanalysistagdetailbytaskid)
- [GetEnterpriseVocAnalysisTask - 获取企业VOC挖掘任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getenterprisevocanalysis-007980209765d6cc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getenterprisevocanalysistask)
- [GetCategoriesByTaskId - 根据任务ID获取分类列表](../../raw/_short/api-aimiaobi-2023-08-01-getcategoriesbytaskid-29e8a5a3ec522b51.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getcategoriesbytaskid)


