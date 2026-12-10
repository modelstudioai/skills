# agent development api aimiaobi 2023 08 01 dir miaobi article pr adc97cd5f28aa36e

本页汇总百炼「妙笔（AiMiaoBi）2023-08-01」版本中**文章审校 - 自定义规则库管理**相关的 OpenAPI，覆盖规则库的上传解析、二次确认与后处理、下载、查询与删除全生命周期。这些接口与公有云「智能审校」模块的自定义规则库能力一致，可用于在自有系统中以 API 方式维护审校依据（错题本）。完整接口清单见 [妙笔-文章审校-规则库管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaobi-article-proof-586a96e5a95fa4a7.md)。

## 接口清单

| 接口 | 作用 | 关键入参 | RAM Action（访问级别） |
| --- | --- | --- | --- |
| SubmitAuditNote | 提交规则库文件并触发结构化解析，返回 TaskId | WorkspaceId、FileKey、NoteId? | `aimiaobi:SubmitAuditNote`（none） |
| GetAuditNoteProcessingStatus | 查询上传/解析任务状态与解析结果文件信息 | WorkspaceId、TaskId | `aimiaobi:GetAuditNoteProcessingStatus`（get） |
| ConfirmAndPostProcessAuditNote | 确认采用解析结果，触发后处理使其可用于审核 | WorkspaceId、TaskId | `aimiaobi:ConfirmAndPostProcessAuditNote`（none） |
| GetAuditNotePostProcessingStatus | 查询后处理进度（行数级） | WorkspaceId、TaskId | `aimiaobi:GetAuditNotePostProcessingStatus`（get） |
| DownloadAuditNote | 下载结构化规则库（未后处理 / 已可用两种） | WorkspaceId、TaskId?、NoteId? | `aimiaobi:DownloadAuditNote`（get） |
| GetAvailableAuditNotes | 查询当前可用于审核的规则库元信息 | WorkspaceId、NoteId? | `aimiaobi:GetAvailableAuditNotes`（get） |
| DeleteAuditNote | 删除可用于审核的自定义规则库 | WorkspaceId、NoteId? | `aimiaobi:DeleteAuditNote`（delete） |

所有接口的资源类型均为「全部资源 `*`」，不支持资源级授权，无条件关键字与关联操作。

## 典型调用流程

```text
GenerateUploadConfig → 上传文件到 OSS，得到 FileKey
        ↓
SubmitAuditNote(FileKey) → Data = TaskId
        ↓ 轮询
GetAuditNoteProcessingStatus(TaskId) → Status = SUCCESSED
        ↓ 可选：DownloadAuditNote(TaskId) 人工核对解析结果
        ├─ 不满意 → 修改文件后重新 SubmitAuditNote
        └─ 满意   → ConfirmAndPostProcessAuditNote(TaskId)
                        ↓ 轮询
                GetAuditNotePostProcessingStatus(TaskId)
                        ↓ Status = SUCCESSED
                GetAvailableAuditNotes / DownloadAuditNote(不传 TaskId)
```

1. **上传**：受鉴权限制，[SubmitAuditNote](../../raw/_short/api-aimiaobi-2023-08-01-submitauditnote-4dd821cdf8013394.md) 只接受 OSS `FileKey`，需先通过通用接口 `GenerateUploadConfig` 生成上传配置并上传文件。接口调用后系统对规则库做结构化处理，产出 xlsx 格式的解析结果，`Data` 字段即后续所有任务型接口使用的 `TaskId`（形如 `xxx_Default_89123748917`），务必持久化保存。
2. **查上传状态**：`GetAuditNoteProcessingStatus` 返回 `Status`、`FileKey`（解析结果存储路径）、`FileSize`、`NoteName`（如 `错题本2025-07-07_解析结果`）。
3. **二次确认**：解析结果可能不符合预期，[ConfirmAndPostProcessAuditNote - 确认提交规则库用于审核](../../raw/_short/api-aimiaobi-2023-08-01-confirmandpostprocessaud-84319a0fa03a0d5f.md) 用于显式确认；确认后系统执行后处理，规则库才真正生效。返回的 `Data` 与入参 `TaskId` 一致，仅为取值方便。
4. **查后处理进度**：`GetAuditNotePostProcessingStatus` 返回 `TotalLines` / `ProcessedLines`，可据此计算百分比进度条；失败时返回 `ErrorMessage`，并带 `CreateTime`、`CompletionTime`（`YYYY-MM-DD HH:mm:ss`）。
5. **下载 / 查询 / 删除**：见下节参数语义。

## 关键参数

### 公共参数

- `WorkspaceId`（string，必填）：百炼业务空间唯一标识，示例 `llm-xx`。所有接口均需传入。
- `NoteId`（string，选填）：规则库 ID，不填默认 `Default`；当前版本实际只有 `Default` 一个规则库槽位。
- `TaskId`（string）：`SubmitAuditNote` 返回的任务唯一标识，是上传状态、后处理确认、后处理进度、下载未后处理结果的索引。

### 文件格式约束（SubmitAuditNote.FileKey）

- 仅支持 **docx、xlsx、pdf** 三种格式。
- xlsx 必须为**两列**，表头必须为「审校依据」和「依据出处」。
- xlsx 解析效果最佳；docx、pdf 由系统自动解析，效果可能下降。
- `FileKey` 形如 `oss://default/your/file/key`。

### 任务状态枚举

`Status` 在上传状态与后处理进度接口中取值一致：

| 值 | 含义 |
| --- | --- |
| PENDING | 待处理 |
| RUNNING | 处理中 |
| SUCCESSED | 成功（注意拼写为 SUCCESSED，非 SUCCEEDED） |
| FAILED | 失败 |

### DownloadAuditNote 的双语义

[DownloadAuditNote - 下载规则库](../../raw/_short/api-aimiaobi-2023-08-01-downloadauditnote-02e275cb53c50d03.md) 通过是否传 `TaskId` 区分下载对象：

- **传 `TaskId`**：下载该次上传已解析、但**尚未后处理**的结构化规则库（用于人工核对）。
- **不传 `TaskId`**：下载**已后处理、当前可用于审核**的结构化规则库。

返回 `Data` 为下载链接（string）。

### 统一响应结构

所有接口返回：`RequestId`、`Success`(boolean)、`Code`(string)、`Message`(string)、`HttpStatusCode`(integer)、`Data`。`Data` 类型随接口而异：任务 ID / 下载链接 / 删除结果字符串，或状态对象。判断成功请以 `Success` 与 `HttpStatusCode` 为准，示例中的 `Code: "DataNotExists"` 仅为字段占位示例，不代表成功码。

## 使用方式

- 请求方式：RPC 风格 OpenAPI，`SubmitAuditNote` 为 `POST`；可在 OpenAPI Explorer 中直接调试并自动生成 SDK 示例代码，免去手工签名。
- 权限：为 RAM 用户/角色授予上表中的 `aimiaobi:*` Action，资源写 `*`。
- 轮询建议：上传解析与后处理均为异步任务，建议以固定间隔轮询状态接口直至 `SUCCESSED` 或 `FAILED`，并对 `FAILED` 读取 `ErrorMessage` 后重试上传。
- 前端集成：全妙产品支持 iframe 嵌入，可参考「客户对接_全妙公有云 iframe 定制方案」，与 API 方式互补。
- 错误码统一查阅 AiMiaoBi 2023-08-01 错误中心。

## 限制和注意事项

- **删除不可恢复**：`DeleteAuditNote` 删除的是账户下可供审核使用的自定义规则库，删除后无法找回。有存档需求请先调用 `DownloadAuditNote`（不传 `TaskId`）备份。成功时 `Data` 返回字符串 `SUCCESSED`。
- **未确认即不生效**：只调用 `SubmitAuditNote` 不会让规则库参与审核，必须经 `ConfirmAndPostProcessAuditNote` 并等待后处理完成。
- **查询范围**：`GetAvailableAuditNotes` 只返回当前可用于审核的规则库元信息（`Id`、`NoteId`、`UpdateTime`、`FileSize`、`NoteName`），看不到规则内容；内容需走 `DownloadAuditNote`。

> **注意**：`DownloadAuditNote` 文档正文将确认接口写作 `ConfirmAndProcessAuditNote`，与实际接口名 `ConfirmAndPostProcessAuditNote` 不一致，集成时以接口清单中的名称为准。

> **注意**：`DeleteAuditNote` 描述为「删除用户账户下**所有**可供审核使用的自定义规则库」，但同时提供可选 `NoteId` 参数；语义存在歧义，生产环境调用前应先在测试业务空间验证删除范围，避免误删。

> **注意**：部分返回字段类型与示例不一致——`ConfirmAndPostProcessAuditNote.Data` 声明为 string 但示例为数字 `33`；`GetAuditNoteProcessingStatus.Data.UpdateTime` 声明为 long 但示例值为日期字符串 `2024-11-25 11:40:50`（JSON 示例中又为 `0`）；`GetAvailableAuditNotes.Data.Id` 声明为 string 但示例为数字 `1`。反序列化时建议做宽松类型处理（如统一按字符串接收）。

> **注意**：`SubmitAuditNote` 当前仅支持 `FileKey` 入参，官方说明该能力仍在迭代，未来可能改为可访问的文件 URL；请勿基于「URL 入参」提前设计，升级时关注变更历史。

> **注意**：`DownloadAuditNote`、`DeleteAuditNote`、`GetAvailableAuditNotes` 均记录有 **2025-11-11 OpenAPI 入参变更**（对应 `NoteId` 相关调整）。使用旧版 SDK 时请升级至最新版本，否则可能出现参数不被识别的问题。

## 来源文档

- [妙笔-文章审校-规则库管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaobi-article-proof-586a96e5a95fa4a7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-miaobi-article-proofreading-rule-library-management)
- [SubmitAuditNote](../../raw/_short/api-aimiaobi-2023-08-01-submitauditnote-4dd821cdf8013394.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitauditnote)
- [ConfirmAndPostProcessAuditNote - 确认提交规则库用于审核](../../raw/_short/api-aimiaobi-2023-08-01-confirmandpostprocessaud-84319a0fa03a0d5f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-confirmandpostprocessauditnote)
- [DownloadAuditNote - 下载规则库](../../raw/_short/api-aimiaobi-2023-08-01-downloadauditnote-02e275cb53c50d03.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-downloadauditnote)
- [DeleteAuditNote - 删除规则库](../../raw/_short/api-aimiaobi-2023-08-01-deleteauditnote-7c2265362fc1e2b7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deleteauditnote)
- [GetAuditNotePostProcessingStatus - 获取规则库后处理进度](../../raw/_short/api-aimiaobi-2023-08-01-getauditnotepostprocessi-0aa9857194b67f71.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getauditnotepostprocessingstatus)
- [GetAuditNoteProcessingStatus - 查询规则库上传状态](../../raw/_short/api-aimiaobi-2023-08-01-getauditnoteprocessingst-d90bc8538711a38c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getauditnoteprocessingstatus)
- [GetAvailableAuditNotes - 查询可用规则库](../../raw/_short/api-aimiaobi-2023-08-01-getavailableauditnotes-ed16fde575f68a31.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getavailableauditnotes)


