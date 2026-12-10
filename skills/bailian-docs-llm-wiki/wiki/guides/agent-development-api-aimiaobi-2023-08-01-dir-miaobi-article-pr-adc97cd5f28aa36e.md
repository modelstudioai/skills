# agent development api aimiaobi 2023 08 01 dir miaobi article pr adc97cd5f28aa36e

本页面汇总了百炼平台妙笔（AiMiaoBi）产品 `2023-08-01` 版本中**文章审校规则库管理**相关的全部 API。这组接口支持用户上传自定义审校规则库、查询处理状态、确认启用、下载及删除规则库，为智能审校功能提供完整的规则库生命周期管理能力。所有接口均通过阿里云 OpenAPI 调用，需配合 RAM 授权和业务空间 ID（WorkspaceId）使用。

---

## 接口总览

根据 [妙笔-文章审校-规则库管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaobi-article-proof-586a96e5a95fa4a7.md)，该模块包含以下 7 个接口：

| 接口名称 | 功能说明 | RAM Action |
|---|---|---|
| SubmitAuditNote | 上传自定义规则库并触发结构化解析 | `aimiaobi:SubmitAuditNote` |
| GetAuditNoteProcessingStatus | 查询规则库上传/解析任务状态 | `aimiaobi:GetAuditNoteProcessingStatus` |
| ConfirmAndPostProcessAuditNote | 确认解析结果并触发后处理，使规则库可用于审核 | `aimiaobi:ConfirmAndPostProcessAuditNote` |
| GetAuditNotePostProcessingStatus | 查询规则库后处理进度 | `aimiaobi:GetAuditNotePostProcessingStatus` |
| DownloadAuditNote | 下载结构化后的规则库文件 | `aimiaobi:DownloadAuditNote` |
| GetAvailableAuditNotes | 查询当前可用于审核的规则库信息 | `aimiaobi:GetAvailableAuditNotes` |
| DeleteAuditNote | 删除账户下可供审核使用的自定义规则库 | `aimiaobi:DeleteAuditNote` |

---

## 典型调用流程

规则库从上传到可用需经历 **上传 → 解析 → 确认 → 后处理 → 可用** 的完整流程：

```
1. GenerateUploadConfig        ← 获取 OSS FileKey（通用文件上传接口）
2. SubmitAuditNote             ← 提交规则库，返回 TaskId
3. GetAuditNoteProcessingStatus← 轮询解析状态，等待 SUCCESSED
4. DownloadAuditNote(TaskId)   ← （可选）下载解析结果，人工检查
5. ConfirmAndPostProcessAuditNote ← 确认启用，触发后处理
6. GetAuditNotePostProcessingStatus ← 轮询后处理进度
7. GetAvailableAuditNotes      ← 确认规则库已可用
```

> **注意**：[SubmitAuditNote](../../raw/_short/api-aimiaobi-2023-08-01-submitauditnote-4dd821cdf8013394.md) 文档提到"接口功能正在迭代中，预计会在未来使用可访问的文件 URL 作为入参"，但当前版本仍要求使用 OSS FileKey。开发者应以实际接口参数为准。

---

## 关键参数说明

### 公共参数

所有接口均需传入 `WorkspaceId`（string，必填），即百炼业务空间唯一标识。部分接口支持可选的 `NoteId` 参数，不填时默认为 `"Default"`。

### SubmitAuditNote 核心参数

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| WorkspaceId | string | 是 | 业务空间 ID |
| FileKey | string | 是 | OSS 文件路径，通过 `GenerateUploadConfig` 接口获取 |
| NoteId | string | 否 | 规则库 ID，默认 `Default` |

**文件格式要求**：仅支持 `docx`、`xlsx`、`pdf` 三种格式。其中 `xlsx` 格式限制两列，表头必须为 **"审校依据"** 和 **"依据出处"**。推荐优先使用 xlsx 以获得更好的解析效果。

**返回值**：`Data` 字段为本次任务的 `TaskId`，后续所有状态查询和确认操作均依赖此 ID，务必妥善保存。

### DownloadAuditNote 的双模式行为

根据 [DownloadAuditNote - 下载规则库](../../raw/_short/api-aimiaobi-2023-08-01-downloadauditnote-02e275cb53c50d03.md)，该接口根据是否传入 `TaskId` 有两种行为：

- **传入 TaskId**：下载已上传解析但**尚未后处理**的结构化规则库（用于人工检查解析质量）。
- **不传 TaskId**：下载**已完成后处理、当前可用于审核**的结构化规则库。

返回的 `Data` 为下载链接 URL。

### 状态枚举值

`GetAuditNoteProcessingStatus` 和 `GetAuditNotePostProcessingStatus` 共用相同的状态枚举：

| Status 值 | 含义 |
|---|---|
| `PENDING` | 待处理 |
| `RUNNING` | 处理中 |
| `SUCCESSED` | 成功 |
| `FAILED` | 失败 |

后处理状态接口额外返回 `TotalLines`（总行数）和 `ProcessedLines`（已完成行数），可用于计算进度百分比。

---

## 各接口返回数据结构

### GetAuditNoteProcessingStatus

返回解析任务的元信息，包括 `FileKey`（解析结果存储路径）、`FileSize`（文件大小）、`NoteName`（解析后名称）等。详见 [GetAuditNoteProcessingStatus - 查询规则库上传状态](../../raw/_short/api-aimiaobi-2023-08-01-getauditnoteprocessingst-d90bc8538711a38c.md)。

### GetAuditNotePostProcessingStatus

返回后处理进度详情，包括 `NoteId`、`Status`、`TotalLines`、`ProcessedLines`、`ErrorMessage`（仅失败时）、`CreateTime`、`CompletionTime`。

### GetAvailableAuditNotes

返回当前可用规则库的摘要信息：`Id`、`NoteId`、`UpdateTime`、`FileSize`（字节）、`NoteName`。如需查看具体内容，需调用 `DownloadAuditNote`。

### ConfirmAndPostProcessAuditNote

返回的 `Data` 与入参 `TaskId` 一致，仅为方便取值。

> **注意**：[ConfirmAndPostProcessAuditNote](../../raw/_short/api-aimiaobi-2023-08-01-confirmandpostprocessaud-84319a0fa03a0d5f.md) 的返回参数表中 `Data` 类型标注为 `string`，但示例 JSON 中返回的是数字 `33`（无引号）。实际开发中建议按字符串处理，以参数表定义为准。

### DeleteAuditNote

成功时 `Data` 返回 `"SUCCESSED"`。

> **注意**：[DeleteAuditNote - 删除规则库](../../raw/_short/api-aimiaobi-2023-08-01-deleteauditnote-7c2265362fc1e2b7.md) 会删除用户账户下**所有**可供审核使用的自定义规则库，且删除后无法找回。如有存档需求，请在删除前调用 `DownloadAuditNote` 备份。

---

## 统一响应结构

所有接口共享以下外层响应字段：

```json
{
  "RequestId": "F2F366D6-E9FE-1006-BB70-2C650896AAB5",
  "Success": true,
  "Code": "...",
  "Message": "...",
  "HttpStatusCode": 200,
  "Data": "..." 
}
```

错误码可通过阿里云 [AiMiaoBi 错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode) 查阅。

---

## 限制与注意事项

1. **鉴权方式**：所有接口通过 RAM 权限策略授权，资源类型均为"全部资源"（不支持资源级授权）。需在 RAM 策略的 `Action` 中配置对应的 `aimiaobi:*` 权限。
2. **文件上传前置依赖**：`SubmitAuditNote` 不接受直接文件上传，必须先通过 `GenerateUploadConfig` 接口获取 OSS FileKey，再将文件上传至 OSS 后传入 FileKey。
3. **NoteId 默认值**：当前版本中 `NoteId` 默认为 `"Default"`，多个接口（Download、Delete、GetAvailable）均支持该可选参数。
4. **异步处理**：上传解析和后处理均为异步任务，需通过对应的状态查询接口轮询，建议设置合理的轮询间隔。
5. **调试工具**：所有接口均可在 [OpenAPI Explorer](https://api.aliyun.com/) 中直接调试运行，自动生成 SDK 代码示例。
6. **iframe 嵌入**：全妙产品支持 iframe 嵌入方式集成，具体方案参见客户对接文档。

## 来源文档

- [妙笔-文章审校-规则库管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaobi-article-proof-586a96e5a95fa4a7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-miaobi-article-proofreading-rule-library-management)
- [SubmitAuditNote](../../raw/_short/api-aimiaobi-2023-08-01-submitauditnote-4dd821cdf8013394.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitauditnote)
- [DownloadAuditNote - 下载规则库](../../raw/_short/api-aimiaobi-2023-08-01-downloadauditnote-02e275cb53c50d03.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-downloadauditnote)
- [ConfirmAndPostProcessAuditNote - 确认提交规则库用于审核](../../raw/_short/api-aimiaobi-2023-08-01-confirmandpostprocessaud-84319a0fa03a0d5f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-confirmandpostprocessauditnote)
- [DeleteAuditNote - 删除规则库](../../raw/_short/api-aimiaobi-2023-08-01-deleteauditnote-7c2265362fc1e2b7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deleteauditnote)
- [GetAuditNotePostProcessingStatus - 获取规则库后处理进度](../../raw/_short/api-aimiaobi-2023-08-01-getauditnotepostprocessi-0aa9857194b67f71.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getauditnotepostprocessingstatus)
- [GetAuditNoteProcessingStatus - 查询规则库上传状态](../../raw/_short/api-aimiaobi-2023-08-01-getauditnoteprocessingst-d90bc8538711a38c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getauditnoteprocessingstatus)
- [GetAvailableAuditNotes - 查询可用规则库](../../raw/_short/api-aimiaobi-2023-08-01-getavailableauditnotes-ed16fde575f68a31.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getavailableauditnotes)


