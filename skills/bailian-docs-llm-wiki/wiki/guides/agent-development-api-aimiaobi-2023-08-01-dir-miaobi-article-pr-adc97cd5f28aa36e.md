# agent development api aimiaobi 2023 08 01 dir miaobi article pr adc97cd5f28aa36e

本文档介绍阿里云百炼平台“妙笔”产品中，用于文章审校功能的自定义规则库管理 API。开发者可以通过这些接口上传、解析、确认、查询及删除自定义审校规则，实现个性化的内容合规性检查。该模块支持将非结构化文档（如 Word、PDF）或特定格式的 Excel 文件转换为系统可识别的结构化规则库。

## 核心功能与工作流程

规则库管理遵循“上传 -> 解析 -> 确认 -> 生效”的生命周期。主要涉及以下关键操作：

1.  **提交规则库 (SubmitAuditNote)**：用户上传包含审校依据的文件，系统对其进行结构化处理。
2.  **查询处理状态 (GetAuditNoteProcessingStatus)**：轮询上传文件的解析进度，获取初步生成的结构化结果信息。
3.  **下载中间结果 (DownloadAuditNote)**：在正式启用前，开发者可下载未后处理的结构化规则库进行人工校验。
4.  **确认并后处理 (ConfirmAndPostProcessAuditNote)**：用户确认解析结果无误后，触发后处理流程，使规则库可用于实际审核任务。
5.  **查询后处理进度 (GetAuditNotePostProcessingStatus)**：监控规则库最终生效前的后处理状态。
6.  **查询可用规则库 (GetAvailableAuditNotes)**：获取当前已生效、可直接用于审校的规则库列表。
7.  **删除规则库 (DeleteAuditNote)**：移除不再需要的自定义规则库。

详细接口定义请参考 [妙笔-文章审校-规则库管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaobi-article-proof-586a96e5a95fa4a7.md)。

## 关键参数说明

所有接口均需传入 `WorkspaceId`（业务空间 ID）。以下是各接口的特有参数重点：

### SubmitAuditNote (上传)
*   **FileKey** (必填): 阿里云 OSS 中存储的规则库文件 Key。需先通过通用接口 `GenerateUploadConfig` 获取上传配置并上传文件。
*   **文件格式限制**: 仅支持 `docx`, `xlsx`, `pdf`。
    *   **xlsx**: 必须为两列，表头严格限定为 **“审校依据”** 和 **“依据出处”**。推荐格式，解析效果最佳。
    *   **docx/pdf**: 系统自动解析，但准确率可能低于 xlsx。
*   **NoteId** (选填): 规则库标识，默认为 `Default`。

参考文档：[SubmitAuditNote](../../raw/_short/api-aimiaobi-2023-08-01-submitauditnote-4dd821cdf8013394.md)

### DownloadAuditNote (下载)
*   **TaskId** (选填): 由 `SubmitAuditNote` 返回的任务 ID。
    *   **包含 TaskId**: 下载**未后处理**的结构化规则库（即刚解析完，尚未确认可用的版本）。
    *   **不包含 TaskId**: 下载**已后处理**、当前可用于审核的结构化规则库。
*   **NoteId** (选填): 规则库 ID，默认 `Default`。

参考文档：[DownloadAuditNote - 下载规则库](../../raw/_short/api-aimiaobi-2023-08-01-downloadauditnote-02e275cb53c50d03.md)

### ConfirmAndPostProcessAuditNote (确认)
*   **TaskId** (必填): 必须使用 `SubmitAuditNote` 返回的 TaskId。此操作不可逆，确认后系统将开始构建正式可用的规则库。

### GetAuditNotePostProcessingStatus (查询后处理)
*   **TaskId** (必填): 同上。
*   **返回状态**: `PENDING` (待处理), `RUNNING` (处理中), `SUCCESSED` (成功), `FAILED` (失败)。

## 使用方式示例

典型的集成流程如下：

1.  **准备文件**：将规则整理为符合要求的 `.xlsx` 文件（表头：“审校依据”，“依据出处”）。
2.  **上传至 OSS**：调用 `GenerateUploadConfig` 获取临时凭证，将文件上传至 OSS，获得 `FileKey`。
3.  **提交解析**：
    ```json
    POST /api/aimiaobi/2023-08-01/SubmitAuditNote
    {
      "WorkspaceId": "llm-xx",
      "FileKey": "oss://default/path/to/file.xlsx",
      "NoteId": "MyCustomRules"
    }
    // 响应 Data 字段即为 TaskId: "xxx_Default_123456"
    ```
4.  **轮询解析状态**：调用 `GetAuditNoteProcessingStatus` 直到状态为 `SUCCESSED`。
5.  **预览与校验**：调用 `DownloadAuditNote` (带 TaskId) 下载解析结果，人工检查准确性。
6.  **确认生效**：若无误，调用 `ConfirmAndPostProcessAuditNote` (带 TaskId)。
7.  **轮询后处理状态**：调用 `GetAuditNotePostProcessingStatus` 直到状态为 `SUCCESSED`。
8.  **验证可用性**：调用 `GetAvailableAuditNotes` 确认规则库已出现在列表中。

## 限制与注意事项

> **注意**：
> 1.  **TaskId 的重要性**：`TaskId` 是连接上传、解析、确认和后处理全流程的唯一索引。务必妥善保存 `SubmitAuditNote` 返回的 `Data` 字段值，后续多个接口均依赖此 ID。
> 2.  **删除操作不可恢复**：调用 [DeleteAuditNote - 删除规则库](../../raw/_short/api-aimiaobi-2023-08-01-deleteauditnote-7c2265362fc1e2b7.md) 将删除账户下所有可供审核使用的自定义规则库。**删除后无法找回**。如有存档需求，请在删除前使用 `DownloadAuditNote` 备份。
> 3.  **API 变更历史**：部分接口（如 `DownloadAuditNote`, `DeleteAuditNote`, `GetAvailableAuditNotes`）在 2025-11-11 有入参变更。请确保您的 SDK 或 HTTP 请求逻辑与最新文档保持一致，特别是关于 `TaskId` 和 `NoteId` 的可选/必填属性变化。
> 4.  **文件格式严格性**：对于 `xlsx` 格式，表头名称必须完全匹配“审校依据”和“依据出处”，否则可能导致解析失败或数据错位。
> 5.  **异步处理**：上传解析和后处理均为异步过程，建议采用轮询机制查询状态，避免同步等待导致超时。

## 来源文档

- [妙笔-文章审校-规则库管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaobi-article-proof-586a96e5a95fa4a7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-miaobi-article-proofreading-rule-library-management)
- [DownloadAuditNote - 下载规则库](../../raw/_short/api-aimiaobi-2023-08-01-downloadauditnote-02e275cb53c50d03.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-downloadauditnote)
- [SubmitAuditNote](../../raw/_short/api-aimiaobi-2023-08-01-submitauditnote-4dd821cdf8013394.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitauditnote)
- [ConfirmAndPostProcessAuditNote - 确认提交规则库用于审核](../../raw/_short/api-aimiaobi-2023-08-01-confirmandpostprocessaud-84319a0fa03a0d5f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-confirmandpostprocessauditnote)
- [DeleteAuditNote - 删除规则库](../../raw/_short/api-aimiaobi-2023-08-01-deleteauditnote-7c2265362fc1e2b7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deleteauditnote)
- [GetAuditNotePostProcessingStatus - 获取规则库后处理进度](../../raw/_short/api-aimiaobi-2023-08-01-getauditnotepostprocessi-0aa9857194b67f71.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getauditnotepostprocessingstatus)
- [GetAuditNoteProcessingStatus - 查询规则库上传状态](../../raw/_short/api-aimiaobi-2023-08-01-getauditnoteprocessingst-d90bc8538711a38c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getauditnoteprocessingstatus)
- [GetAvailableAuditNotes - 查询可用规则库](../../raw/_short/api-aimiaobi-2023-08-01-getavailableauditnotes-ed16fde575f68a31.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getavailableauditnotes)


