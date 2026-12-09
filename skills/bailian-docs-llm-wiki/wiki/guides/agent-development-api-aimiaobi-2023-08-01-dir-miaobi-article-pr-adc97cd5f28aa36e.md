# agent development api aimiaobi 2023 08 01 dir miaobi article pr adc97cd5f28aa36e

本页面汇总百炼平台 AiMiaoBi（2023-08-01）中「妙笔-文章审校-规则库管理」目录下的全部 API，用于自定义审校规则库的上传、解析确认、后处理、下载、查询与删除。这组接口与公有云「智能审校」模块的自定义规则库能力一致，核心流程是：上传文件 → 结构化解析 → 人工确认 → 后处理入库 → 供审核任务使用。完整接口清单见 [妙笔-文章审校-规则库管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaobi-article-proof-586a96e5a95fa4a7.md)。

## 接口总览

| 接口 | 作用 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| SubmitAuditNote | 提交规则库文件并触发结构化解析 | `aimiaobi:SubmitAuditNote` | none |
| GetAuditNoteProcessingStatus | 查询上传/解析任务状态 | `aimiaobi:GetAuditNoteProcessingStatus` | get |
| DownloadAuditNote | 下载结构化规则库（xlsx） | `aimiaobi:DownloadAuditNote` | get |
| ConfirmAndPostProcessAuditNote | 确认解析结果并触发后处理 | `aimiaobi:ConfirmAndPostProcessAuditNote` | none |
| GetAuditNotePostProcessingStatus | 查询后处理进度 | `aimiaobi:GetAuditNotePostProcessingStatus` | get |
| GetAvailableAuditNotes | 查询当前可用于审核的规则库元信息 | `aimiaobi:GetAvailableAuditNotes` | get |
| DeleteAuditNote | 删除可用规则库 | `aimiaobi:DeleteAuditNote` | delete |

所有接口的资源类型均为「全部资源」（不支持资源级授权），无条件关键字与关联操作。可在 OpenAPI Explorer 中直接调试并生成 SDK 示例。

## 关键参数

### 公共入参

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| WorkspaceId | string | 是 | 百炼业务空间唯一标识，形如 `llm-xx` |
| NoteId | string | 否 | 规则库 ID，不填默认 `Default`；现有版本仅支持 `Default` |
| TaskId | string | 视接口 | SubmitAuditNote 返回的任务 ID，是后续接口的唯一索引，务必保存 |

### SubmitAuditNote 专有入参

- **FileKey**（string，必填）：OSS 中规则库文件的 FileKey，形如 `oss://default/your/file/key`。需先通过通用接口 `GenerateUploadConfig` 生成上传配置并上传文件。
- 文件格式限制：仅支持 `docx`、`xlsx`、`pdf`。其中 `xlsx` 必须为两列，表头固定为「审校依据」和「依据出处」，解析效果最佳；`docx` / `pdf` 由系统自动解析。
- 返回值 `Data` 为本次任务的 TaskId（如 `xxx_Default_89123748917`）。

详细字段定义见 [SubmitAuditNote](../../raw/_short/api-aimiaobi-2023-08-01-submitauditnote-4dd821cdf8013394.md)。

> **注意**：SubmitAuditNote 文档明确说明当前因鉴权限制只接受 FileKey，"预计会在未来使用可访问的文件 URL 作为入参"。请勿按 URL 方式实现，以现网 OpenAPI 定义为准。

### DownloadAuditNote 的双模式语义

TaskId 为可选参数，其有无决定下载对象：

- **传 TaskId**：下载已上传成功但**尚未后处理**的结构化规则库（用于人工核对解析质量）。
- **不传 TaskId**：下载**已后处理、当前可用于审核**的结构化规则库。

返回 `Data` 为下载链接字符串。参见 [DownloadAuditNote - 下载规则库](../../raw/_short/api-aimiaobi-2023-08-01-downloadauditnote-02e275cb53c50d03.md)。

> **注意**：DownloadAuditNote 的参数说明中将确认接口写作 `ConfirmAndProcessAuditNote`，与实际接口名 `ConfirmAndPostProcessAuditNote` 不一致，属文档笔误，调用时请使用后者。

### 状态类返回字段

两个状态接口共用同一套状态枚举：`PENDING`（待处理）、`RUNNING`（处理中）、`SUCCESSED`（成功）、`FAILED`（失败）。注意成功态拼写为 `SUCCESSED`（非 `SUCCEEDED`），做字符串判断时不要写错。

- **GetAuditNoteProcessingStatus**（上传解析阶段）返回：`Status`、`UpdateTime`、`TaskId`、`FileKey`（解析结果存储路径）、`FileSize`、`NoteName`。
- **GetAuditNotePostProcessingStatus**（后处理阶段）返回：`NoteId`、`Status`、`TotalLines`、`ProcessedLines`、`ErrorMessage`（仅失败时）、`CreateTime`、`CompletionTime`。可用 `ProcessedLines / TotalLines` 计算进度百分比。

> **注意**：GetAuditNoteProcessingStatus 中 `UpdateTime` 声明类型为 `long`，但示例值给出的是日期字符串 `2024-11-25 11:40:50`（JSON 示例中又为 `0`）；GetAvailableAuditNotes 中 `Id` 声明为 `string` 而示例为数字 `1`。反序列化时建议做宽松兼容处理。

## 典型调用流程

```text
1. GenerateUploadConfig            → 获取上传配置，上传 docx/xlsx/pdf 得到 FileKey
2. SubmitAuditNote(WorkspaceId, FileKey[, NoteId])
                                   → 返回 TaskId
3. GetAuditNoteProcessingStatus(TaskId)
                                   → 轮询至 SUCCESSED
4. DownloadAuditNote(TaskId)       → 下载解析结果 xlsx，人工核对
   ├─ 不满意：修改源文件后回到步骤 1/2 重新提交
   └─ 满意：继续
5. ConfirmAndPostProcessAuditNote(WorkspaceId, TaskId)
                                   → 触发后处理
6. GetAuditNotePostProcessingStatus(TaskId)
                                   → 轮询至 SUCCESSED
7. GetAvailableAuditNotes(WorkspaceId[, NoteId])
                                   → 确认规则库已生效，可供审核任务使用
```

第 4 步的人工二次确认是设计上的必要环节：解析结果可能不满足预期，未调用确认接口前规则库不会进入审核可用状态。确认逻辑详见 [ConfirmAndPostProcessAuditNote - 确认提交规则库用于审核](../../raw/_short/api-aimiaobi-2023-08-01-confirmandpostprocessaud-84319a0fa03a0d5f.md)。

## 响应结构与错误处理

除状态查询类接口外，多数接口的 `Data` 为字符串：

| 接口 | Data 含义 |
| --- | --- |
| SubmitAuditNote | 任务 ID（TaskId） |
| ConfirmAndPostProcessAuditNote | 与入参一致的 TaskId（便于取值） |
| DownloadAuditNote | 下载链接 |
| DeleteAuditNote | 成功时为 `SUCCESSED` |

统一外层字段：`RequestId`、`Success`(boolean)、`Code`、`Message`、`HttpStatusCode`。判断成功请以 `Success` / `HttpStatusCode` 为准——文档示例中 `Success: true` 却同时给出 `Code: "DataNotExists"`，示例值不具备参考意义。错误码统一查阅 AiMiaoBi 2023-08-01 错误中心。

> **注意**：ConfirmAndPostProcessAuditNote 的返回参数表将 `Data` 定义为 `string`，但 JSON 示例中为数字 `33`，且描述称"实际上与入参一致"。建议按字符串解析并容忍数字类型。

## 限制与注意事项

- **删除不可恢复**：DeleteAuditNote 会删除账户下可供审核使用的自定义规则库，删除后无法找回。有存档需求请先用 DownloadAuditNote（不传 TaskId）导出。
- **NoteId 目前只有 Default**：虽然多个接口开放了 `NoteId` 入参，但现有版本默认为 `Default`，不要依赖多规则库并存的能力。
- **GetAvailableAuditNotes 只返回元信息**：包含 `Id`、`NoteId`、`UpdateTime`、`FileSize`、`NoteName`，不含规则内容；查看内容必须走 DownloadAuditNote。
- **TaskId 必须持久化**：确认、后处理进度查询、未后处理结果下载都依赖它，丢失后无法定位任务。
- **异步接口需轮询**：SubmitAuditNote 与 ConfirmAndPostProcessAuditNote 均为异步提交，不要在返回后立即认为规则库可用。
- **iframe 集成**：全妙产品支持 iframe 嵌入，相关方案见「客户对接_全妙公有云 iframe 定制方案」文档。
- **入参变更**：DownloadAuditNote、DeleteAuditNote、GetAvailableAuditNotes 于 2025-11-11 发生过 OpenAPI 入参变更，升级 SDK 前请核对变更详情。

## 来源文档

- [妙笔-文章审校-规则库管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaobi-article-proof-586a96e5a95fa4a7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-miaobi-article-proofreading-rule-library-management)
- [SubmitAuditNote](../../raw/_short/api-aimiaobi-2023-08-01-submitauditnote-4dd821cdf8013394.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitauditnote)
- [ConfirmAndPostProcessAuditNote - 确认提交规则库用于审核](../../raw/_short/api-aimiaobi-2023-08-01-confirmandpostprocessaud-84319a0fa03a0d5f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-confirmandpostprocessauditnote)
- [DownloadAuditNote - 下载规则库](../../raw/_short/api-aimiaobi-2023-08-01-downloadauditnote-02e275cb53c50d03.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-downloadauditnote)
- [DeleteAuditNote - 删除规则库](../../raw/_short/api-aimiaobi-2023-08-01-deleteauditnote-7c2265362fc1e2b7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deleteauditnote)
- [GetAuditNotePostProcessingStatus - 获取规则库后处理进度](../../raw/_short/api-aimiaobi-2023-08-01-getauditnotepostprocessi-0aa9857194b67f71.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getauditnotepostprocessingstatus)
- [GetAuditNoteProcessingStatus - 查询规则库上传状态](../../raw/_short/api-aimiaobi-2023-08-01-getauditnoteprocessingst-d90bc8538711a38c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getauditnoteprocessingstatus)
- [GetAvailableAuditNotes - 查询可用规则库](../../raw/_short/api-aimiaobi-2023-08-01-getavailableauditnotes-ed16fde575f68a31.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getavailableauditnotes)


