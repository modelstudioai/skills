# agent development api aimiaobi 2023 08 01 dir miaobi article pr adc97cd5f28aa36e

本文档汇总了阿里云百炼平台“妙笔”产品中关于文章审校自定义规则库管理的 API 接口。开发者可通过这些接口实现规则库的上传、解析状态查询、确认生效、下载及删除等全生命周期管理，从而将企业内部的审校标准集成到智能审校流程中。

## 核心功能与接口概览

该模块主要包含以下 7 个核心接口，构成了规则库管理的完整闭环：

| 接口名称 | 功能描述 | 关键依赖 |
| :--- | :--- | :--- |
| **SubmitAuditNote** | 上传自定义规则库文件并触发结构化解析 | 需先通过 OSS 获取 FileKey |
| **GetAuditNoteProcessingStatus** | 查询规则库上传后的初步解析状态 | 依赖 SubmitAuditNote 返回的 TaskId |
| **DownloadAuditNote** | 下载结构化后的规则库（未后处理或已生效版本） | 支持通过 TaskId 区分版本 |
| **ConfirmAndPostProcessAuditNote** | 确认解析结果无误，提交进行后处理以用于审核 | 依赖 SubmitAuditNote 的 TaskId |
| **GetAuditNotePostProcessingStatus** | 查询规则库后处理（生效）进度 | 依赖 ConfirmAndPostProcessAuditNote |
| **GetAvailableAuditNotes** | 查询当前账户下所有可用于审核的规则库列表 | - |
| **DeleteAuditNote** | 删除指定规则库 | 操作不可逆 |

详细接口定义请参考 [妙笔-文章审校-规则库管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaobi-article-proof-586a96e5a95fa4a7.md)。

## 关键参数说明

### WorkspaceId (必填)
所有接口均需传入 `WorkspaceId`，即阿里云百炼业务空间的唯一标识。请确保调用账号拥有对应业务空间的操作权限。

### TaskId (核心索引)
`TaskId` 是连接上传、查询和确认接口的关键凭证。
*   **来源**：由 [SubmitAuditNote](../../raw/_short/api-aimiaobi-2023-08-01-submitauditnote-4dd821cdf8013394.md) 接口返回。
*   **用途**：在查询解析状态、下载中间结果以及确认提交时作为入参。
*   **注意**：务必妥善保存 `TaskId`，它是自定义规则库任务索引的唯一标识。

### NoteId (可选)
规则库 ID。若不填写，系统默认使用 `"Default"`。在多规则库场景下，建议显式指定 `NoteId` 以避免冲突。

### FileKey (上传专用)
在调用 `SubmitAuditNote` 时，必须提供存储在阿里云 OSS 中的规则库文件的 `FileKey`。
*   **格式限制**：仅支持 `docx`, `xlsx`, `pdf` 格式。
*   **推荐格式**：强烈建议使用 `xlsx` 格式以获得最佳解析效果。若使用 xlsx，表头必须严格为 **“审校依据”** 和 **“依据出处”** 两列。
*   **生成方式**：需先调用通用接口 `GenerateUploadConfig` 获取上传配置并上传文件至 OSS。

## 典型使用流程

开发者应遵循以下步骤完成自定义规则库的配置：

1.  **准备文件**：按照规范制作规则库文件（推荐 xlsx），并上传至 OSS 获取 `FileKey`。
2.  **提交上传**：调用 `SubmitAuditNote`，传入 `WorkspaceId` 和 `FileKey`，获取 `TaskId`。
3.  **轮询解析状态**：调用 `GetAuditNoteProcessingStatus`，传入 `TaskId`，直到状态变为 `SUCCESSED`。此时可预览解析结果。
4.  **确认生效**：若解析结果符合预期，调用 `ConfirmAndPostProcessAuditNote`，传入 `TaskId`。系统将开始对规则库进行后处理，使其具备审核能力。
    *   *注：若解析结果不满意，可修改源文件后重新执行步骤 2-3。*
5.  **轮询后处理状态**：调用 `GetAuditNotePostProcessingStatus`，传入 `TaskId`，直到状态变为 `SUCCESSED`。
6.  **验证可用性**：调用 `GetAvailableAuditNotes` 确认规则库已出现在可用列表中。

> **注意**：`DownloadAuditNote` 接口具有双重语义。若入参包含 `TaskId`，返回的是**未后处理**的结构化规则库（用于人工校验）；若入参不包含 `TaskId`（或仅传 `NoteId`），返回的是**已后处理**、可直接用于审核的规则库。具体逻辑详见 [DownloadAuditNote - 下载规则库](../../raw/_short/api-aimiaobi-2023-08-01-downloadauditnote-02e275cb53c50d03.md)。

## 限制与注意事项

1.  **鉴权与输入方式变更**：
    早期文档可能提及使用文件 URL，但当前版本强制要求使用 OSS `FileKey` 作为入参，以解决跨域和安全鉴权问题。未来可能会迭代支持直接访问的文件 URL，请以最新 API 文档为准。

2.  **删除操作不可逆**：
    调用 `DeleteAuditNote` 将删除用户账户下所有可供审核使用的自定义规则库。**删除后无法找回**。如有存档需求，请务必在删除前调用 `DownloadAuditNote` 备份数据。参考 [DeleteAuditNote - 删除规则库](../../raw/_short/api-aimiaobi-2023-08-01-deleteauditnote-7c2265362fc1e2b7.md)。

3.  **状态枚举值**：
    在处理异步任务（如解析和后处理）时，关注返回参数中的 `Status` 字段。常见状态包括：
    *   `PENDING`: 待处理
    *   `RUNNING`: 处理中
    *   `SUCCESSED`: 成功
    *   `FAILED`: 失败（需检查 `ErrorMessage`）

4.  **API 版本兼容性**：
    部分接口（如 `DownloadAuditNote`, `DeleteAuditNote`, `GetAvailableAuditNotes`）在 2025-11-11 有入参变更历史。集成时请注意检查 SDK 版本或 OpenAPI Explorer 的最新定义，避免因参数结构变化导致调用失败。

## 来源文档

- [妙笔-文章审校-规则库管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaobi-article-proof-586a96e5a95fa4a7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-miaobi-article-proofreading-rule-library-management)
- [ConfirmAndPostProcessAuditNote - 确认提交规则库用于审核](../../raw/_short/api-aimiaobi-2023-08-01-confirmandpostprocessaud-84319a0fa03a0d5f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-confirmandpostprocessauditnote)
- [SubmitAuditNote](../../raw/_short/api-aimiaobi-2023-08-01-submitauditnote-4dd821cdf8013394.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitauditnote)
- [DownloadAuditNote - 下载规则库](../../raw/_short/api-aimiaobi-2023-08-01-downloadauditnote-02e275cb53c50d03.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-downloadauditnote)
- [DeleteAuditNote - 删除规则库](../../raw/_short/api-aimiaobi-2023-08-01-deleteauditnote-7c2265362fc1e2b7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deleteauditnote)
- [GetAuditNotePostProcessingStatus - 获取规则库后处理进度](../../raw/_short/api-aimiaobi-2023-08-01-getauditnotepostprocessi-0aa9857194b67f71.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getauditnotepostprocessingstatus)
- [GetAuditNoteProcessingStatus - 查询规则库上传状态](../../raw/_short/api-aimiaobi-2023-08-01-getauditnoteprocessingst-d90bc8538711a38c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getauditnoteprocessingstatus)
- [GetAvailableAuditNotes - 查询可用规则库](../../raw/_short/api-aimiaobi-2023-08-01-getavailableauditnotes-ed16fde575f68a31.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getavailableauditnotes)


