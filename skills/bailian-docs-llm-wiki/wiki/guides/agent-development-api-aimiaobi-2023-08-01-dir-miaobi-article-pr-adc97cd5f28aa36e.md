# agent development api aimiaobi 2023 08 01 dir miaobi article pr adc97cd5f28aa36e

本页面汇总百炼平台「妙笔-文章审校」模块中**规则库管理**相关的 API（AiMiaoBi `2023-08-01` 版本）。这组接口用于上传自定义审校规则库、对解析结果进行二次确认与后处理，并支持查询状态、下载和删除规则库。所有接口均以 `WorkspaceId`（业务空间 ID）为必选入参，通过 RAM Action `aimiaobi:*` 授权。

## 功能概览

规则库管理提供完整的生命周期操作，共 7 个接口，详见 [妙笔-文章审校-规则库管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaobi-article-proof-586a96e5a95fa4a7.md)：

| 接口 | 作用 | 访问级别 |
| --- | --- | --- |
| SubmitAuditNote | 上传自定义规则库并结构化解析 | Write |
| GetAuditNoteProcessingStatus | 查询上传/解析任务状态 | Read |
| ConfirmAndPostProcessAuditNote | 确认解析结果并触发后处理 | Write |
| GetAuditNotePostProcessingStatus | 查询后处理进度 | Read |
| DownloadAuditNote | 下载结构化规则库 | Read |
| GetAvailableAuditNotes | 查询当前可用于审核的规则库 | Read |
| DeleteAuditNote | 删除账户下可用规则库 | Delete |

> **注意**：SubmitAuditNote 文档提到"接口功能正在迭代中，预计会在未来使用可访问的文件 URL 作为入参"。当前仍需使用 OSS `FileKey`，请勿依赖尚未上线的 URL 入参方式。

## 典型调用流程

规则库从上传到可用于审核，需经过「上传解析 → 确认 → 后处理」三个阶段：

1. **上传解析**：调用 [SubmitAuditNote](../../raw/_short/api-aimiaobi-2023-08-01-submitauditnote-4dd821cdf8013394.md)，传入 `FileKey`，返回 `Data` 即本次任务的 **TaskId**（务必保存）。系统会将文件结构化为 xlsx 结果。
2. **查询解析状态**：用 TaskId 调用 GetAuditNoteProcessingStatus，直到 `Status` 为 `SUCCESSED`。
3. **检查解析结果**：调用 DownloadAuditNote（携带 TaskId）下载未后处理的结构化规则库，人工核对是否满足需求。
4. **确认后处理**：若满意，用 TaskId 调用 ConfirmAndPostProcessAuditNote；若不满意，修改文件后重新执行步骤 1。
5. **查询后处理进度**：用 TaskId 调用 GetAuditNotePostProcessingStatus，直到 `Status` 为 `SUCCESSED`，此时规则库即可用于审核。

## 关键参数

### 公共参数

- `WorkspaceId`（string，必填）：百炼业务空间唯一标识，形如 `llm-xx`。
- `NoteId`（string，可选）：规则库 ID，不填默认为 `Default`。现有版本仅支持 `Default`。
- `TaskId`（string）：由 SubmitAuditNote 返回的任务唯一标识，是后续状态查询、确认、下载的核心索引。

### SubmitAuditNote 上传要求

- `FileKey`（string，必填）：OSS 中规则库文件的 FileKey，需先通过 `GenerateUploadConfig` 生成上传配置获取。示例：`oss://default/your/file/key`。
- **文件格式限制**：仅支持 `docx`、`xlsx`、`pdf`。其中 `xlsx` 必须为两列，表头固定为「审校依据」和「依据出处」。推荐上传 xlsx 以获得更好的解析效果，docx/pdf 由系统自动解析。

### DownloadAuditNote 的双模式

DownloadAuditNote 的行为取决于是否传入 `TaskId`：

- **传入 TaskId**：下载已上传成功但**尚未后处理**的结构化规则库（用于确认前核对）。
- **不传 TaskId**：下载**已后处理、可用于审核**的结构化规则库。

返回值 `Data` 为下载链接。

> **注意**：DownloadAuditNote 文档正文将确认接口写作 `ConfirmAndProcessAuditNote`，而实际接口名为 `ConfirmAndPostProcessAuditNote`（见目录及独立文档）。以 `ConfirmAndPostProcessAuditNote` 为准。

## 状态查询返回字段

GetAuditNoteProcessingStatus 与 GetAuditNotePostProcessingStatus 均返回 `Status`，取值为 `PENDING` / `RUNNING` / `SUCCESSED` / `FAILED`（注意成功态拼写为 `SUCCESSED`，非标准英文 `SUCCEEDED`）。

- **上传状态**（[GetAuditNoteProcessingStatus](../../raw/_short/api-aimiaobi-2023-08-01-getauditnoteprocessingst-d90bc8538711a38c.md)）额外返回 `FileKey`、`FileSize`、`NoteName`、`UpdateTime`。
- **后处理进度**（GetAuditNotePostProcessingStatus）额外返回 `TotalLines`、`ProcessedLines`（可用于计算进度百分比）、`ErrorMessage`（仅失败时）、`CreateTime`、`CompletionTime`。

> **注意**：GetAuditNoteProcessingStatus 中 `UpdateTime` 声明类型为 `long`，但示例值给出的是日期字符串 `2024-11-25 11:40:50`（JSON 示例中又为 `0`）。类型与示例存在不一致，集成时建议做兼容处理并以实际返回为准。

## 使用方式

- 所有接口均可在 OpenAPI Explorer 中直接调试，自动生成 SDK 代码示例，免去手动签名。
- 授权：在 RAM 权限策略的 `Action` 中使用对应权限点（如 `aimiaobi:SubmitAuditNote`），资源类型为「全部资源」（`*`），不支持资源级授权。
- 全妙产品支持 iframe 嵌入，可参考公有云 iframe 定制方案对接前端。

## 限制与注意事项

- **删除不可恢复**：DeleteAuditNote 会删除账户下所有可供审核使用的自定义规则库，删除后无法找回。如需存档，请先用 DownloadAuditNote 保存。成功时 `Data` 返回 `SUCCESSED`。
- **查询范围区分**：GetAvailableAuditNotes 只返回**当前可用于审核**的规则库元信息（`NoteId`、`FileSize`、`NoteName`、`UpdateTime` 等），不含具体内容；查看内容需用 DownloadAuditNote。
- **TaskId 妥善保存**：多个接口依赖 SubmitAuditNote 返回的 TaskId，丢失将无法追踪对应任务。
- **错误码**：统一参见 AiMiaoBi `2023-08-01` 错误中心。

> **注意**：DownloadAuditNote、DeleteAuditNote、GetAvailableAuditNotes 均记录有 `2025-11-11` 的「OpenAPI 入参发生变更」。本页参数以当前文档为准，若使用旧版 SDK 请核对最新入参定义。

## 来源文档

- [妙笔-文章审校-规则库管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaobi-article-proof-586a96e5a95fa4a7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-miaobi-article-proofreading-rule-library-management)
- [SubmitAuditNote](../../raw/_short/api-aimiaobi-2023-08-01-submitauditnote-4dd821cdf8013394.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitauditnote)
- [ConfirmAndPostProcessAuditNote - 确认提交规则库用于审核](../../raw/_short/api-aimiaobi-2023-08-01-confirmandpostprocessaud-84319a0fa03a0d5f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-confirmandpostprocessauditnote)
- [DownloadAuditNote - 下载规则库](../../raw/_short/api-aimiaobi-2023-08-01-downloadauditnote-02e275cb53c50d03.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-downloadauditnote)
- [GetAuditNotePostProcessingStatus - 获取规则库后处理进度](../../raw/_short/api-aimiaobi-2023-08-01-getauditnotepostprocessi-0aa9857194b67f71.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getauditnotepostprocessingstatus)
- [DeleteAuditNote - 删除规则库](../../raw/_short/api-aimiaobi-2023-08-01-deleteauditnote-7c2265362fc1e2b7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deleteauditnote)
- [GetAuditNoteProcessingStatus - 查询规则库上传状态](../../raw/_short/api-aimiaobi-2023-08-01-getauditnoteprocessingst-d90bc8538711a38c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getauditnoteprocessingstatus)
- [GetAvailableAuditNotes - 查询可用规则库](../../raw/_short/api-aimiaobi-2023-08-01-getavailableauditnotes-ed16fde575f68a31.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getavailableauditnotes)


