# agent development api aimiaobi 2023 08 01 dir miaoce enterprise voc mining

妙策企业 VOC（Voice of Customer）挖掘 API 提供了一套完整的异步任务处理流程，支持从上传模板校验、提交分析任务到获取结果及导出明细的全链路操作。该模块允许开发者通过定义标签体系对评论、工单或对话内容进行自动化分类与观点提取，适用于大规模非结构化文本数据的洞察分析场景。

## 核心功能与工作流

VOC 挖掘采用“提交-轮询/查询-导出”的异步工作模式。主要包含以下关键步骤：

1.  **模板校验**：在正式提交前，使用 `ValidateUploadTemplate` 接口检查上传文件的格式合规性及数据量统计 [原文标题](../../raw/_short/api-aimiaobi-2023-08-01-validateuploadtemplate-66737360c2dfa698.md)。
2.  **任务提交**：调用 `SubmitEnterpriseVocAnalysisTask` 创建分析任务，指定模型、素材内容及标签定义，系统返回唯一的 `TaskId` [原文标题](../../raw/_short/api-aimiaobi-2023-08-01-submitenterprisevocanaly-3dc1a2175631556e.md)。
3.  **状态与结果查询**：通过 `GetEnterpriseVocAnalysisTask` 监控任务状态（PENDING, RUNNING, SUCCESSED, FAILED），并获取统计概览和 Token 消耗情况。
4.  **明细获取与导出**：任务成功后，可使用 `ListAnalysisTagDetailByTaskId` 分页获取标签明细，或通过 `ExportAnalysisTagDetailByTaskId` 生成临时 Excel 下载链接 [原文标题](../../raw/_short/api-aimiaobi-2023-08-01-exportanalysistagdetailb-b8456d8de7d22dff.md)。此外，`GetCategoriesByTaskId` 可用于获取自动生成的分类树结构。

## 关键参数说明

### 通用参数
*   **WorkspaceId** (必填)：阿里云百炼业务空间唯一标识。
*   **TaskId** (部分接口必填)：任务唯一 ID。注意：在提交任务时通常无需填写，由系统自动生成；但在后续查询、导出等接口中必须传入此前获得的 TaskId。

### SubmitEnterpriseVocAnalysisTask 特有参数
*   **ModelId** (必填)：指定用于分析的模型 ID，例如 `qwen-max`。
*   **MaterialType** (可选)：素材类型，支持 `shortContent`（长短评论/工单）或 `dialogue`（对话）。
*   **ContentTags** (必填)：内容标签配置数组，每个对象包含：
    *   `TagName`: 标签名称。
    *   `TagDefinePrompt`: 标签定义的 Prompt。
    *   `TagValueDefinePrompt`: 标签值枚举或总结 Prompt。
    *   `TagTaskType`: 任务类型，包括 `singleTagValue`（单标签）、`multiTagValues`（多标签）、`summaryAndOverview`（总结概括）、`filter`（筛选）。
*   **FileKey / Contents**: 二选一。可通过 OSS FileKey 引用文件，或直接传入 `Contents` 数组中的文本内容。

### ValidateUploadTemplate 特有参数
*   **TemplateType** (必填)：模板类型，如 `Content`（内容素材）或 `PositiveSample`（正面样本）。
*   **FileKey** (必填)：待校验文件的 Key。

## 使用方式与注意事项

1.  **权限配置**：所有接口均需在 RAM 策略中授予对应的 Action 权限，例如 `aimiaobi:SubmitEnterpriseVocAnalysisTask`。资源类型通常为全部资源 (`*`)。
2.  **导出链接时效性**：调用 `ExportAnalysisTagDetailByTaskId` 返回的 URL 为临时访问地址，有效期仅为 **1 小时**，请在获取后立即下载 [原文标题](../../raw/_short/api-aimiaobi-2023-08-01-exportanalysistagdetailb-b8456d8de7d22dff.md)。
3.  **分页机制**：`ListAnalysisTagDetailByTaskId` 支持两种分页方式：基于 `NextToken` 的游标分页和基于 `Current`/`Size` 的传统页码分页。建议优先使用 NextToken 以保证大数据量下的性能稳定性。
4.  **任务状态轮询**：由于是异步任务，提交后需轮询 `GetEnterpriseVocAnalysisTask` 直到状态变为 `SUCCESSED` 或 `FAILED`。若失败，请检查返回的 `ErrorMessage`。

> **注意**：在 `SubmitEnterpriseVocAnalysisTask` 文档中，`TaskId` 的描述提到“默认无需填写，系统将自动生成”，而在其他查询类接口（如 `GetEnterpriseVocAnalysisTask`）中 `TaskId` 为必填项。开发者需注意区分“创建任务时的输入”与“后续操作时的引用”，避免混淆导致调用失败。

## 来源文档

- [妙策-企业VOC挖掘](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaoce-enterprise-vo-a7ab49071e679b62.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-miaoce-enterprise-voc-mining)
- [ExportAnalysisTagDetailByTaskId - 导出标签挖掘结果](../../raw/_short/api-aimiaobi-2023-08-01-exportanalysistagdetailb-b8456d8de7d22dff.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-exportanalysistagdetailbytaskid)
- [ValidateUploadTemplate - 校验VOC上传模板](../../raw/_short/api-aimiaobi-2023-08-01-validateuploadtemplate-66737360c2dfa698.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-validateuploadtemplate)
- [SubmitEnterpriseVocAnalysisTask - 提交企业VOC分析任务](../../raw/_short/api-aimiaobi-2023-08-01-submitenterprisevocanaly-3dc1a2175631556e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitenterprisevocanalysistask)
- [ListAnalysisTagDetailByTaskId - 根据任务ID获取标签分析明细列表](../../raw/_short/api-aimiaobi-2023-08-01-listanalysistagdetailbyt-e0dcf88e65760df1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listanalysistagdetailbytaskid)
- [GetEnterpriseVocAnalysisTask - 获取企业VOC挖掘任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getenterprisevocanalysis-007980209765d6cc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getenterprisevocanalysistask)
- [GetCategoriesByTaskId - 根据任务ID获取分类列表](../../raw/_short/api-aimiaobi-2023-08-01-getcategoriesbytaskid-29e8a5a3ec522b51.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getcategoriesbytaskid)


