# agent development api aimiaobi 2023 08 01 dir miaobi article pr adc97cd5f28aa36e

本页汇总 AiMiaoBi（妙笔）`2023-08-01` 版本中「文章审校 - 规则库管理」目录下的全部 OpenAPI，用于上传、解析、确认、下载和删除自定义审校规则库。规则库经结构化解析并确认后，才会被智能审校任务实际使用；整条链路以 `SubmitAuditNote` 返回的 `TaskId` 为主线串联。接口清单见 [妙笔-文章审校-规则库管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaobi-article-proof-586a96e5a95fa4a7.md)。

## 接口总览

| 接口 | 作用 | 必填入参 | RAM Action（访问级别） |
| --- | --- | --- | --- |
| SubmitAuditNote | 提交 OSS 上的规则库文件，触发结构化解析，返回 `TaskId` | `WorkspaceId`、`FileKey` | `aimiaobi:SubmitAuditNote`（none） |
| GetAuditNoteProcessingStatus | 查询上传/解析任务状态与解析结果元信息 | `WorkspaceId`、`TaskId` | `aimiaobi:GetAuditNoteProcessingStatus`（get） |
| DownloadAuditNote | 下载结构化规则库（未后处理 / 已可用于审核两种） | `WorkspaceId` | `aimiaobi:DownloadAuditNote`（get） |
| ConfirmAndPostProcessAuditNote | 确认解析结果，触发后处理使其可用于审核 | `WorkspaceId`、`TaskId` | `aimiaobi:ConfirmAndPostProcessAuditNote`（none） |
| GetAuditNotePostProcessingStatus | 查询后处理进度（行数级） | `WorkspaceId`、`TaskId` | `aimiaobi:GetAuditNotePostProcessingStatus`（get） |
| GetAvailableAuditNotes | 查询当前可用于审核的规则库信息 | `WorkspaceId` | `aimiaobi:GetAvailableAuditNotes`（get） |
| DeleteAuditNote | 删除账户下可供审核使用的自定义规则库 | `WorkspaceId` | `aimiaobi:DeleteAuditNote`（delete） |

所有接口的资源类型均为「全部资源 `*`」，不支持资源级授权，无条件关键字与关联操作。

## 典型调用流程

1. **上传文件到 OSS**：先通过通用接口 `GenerateUploadConfig` 获取上传配置并上传规则库文件，得到 `FileKey`（形如 `oss://default/your/file/key`）。
2. **提交解析**：调用 [SubmitAuditNote](../../raw/_short/api-aimiaobi-2023-08-01-submitauditnote-4dd821cdf8013394.md)，`Data` 字段返回任务 ID（如 `xxx_Default_89123748917`），务必持久化保存。
3. **轮询解析状态**：调用 [GetAuditNoteProcessingStatus - 查询规则库上传状态](../../raw/_short/api-aimiaobi-2023-08-01-getauditnoteprocessingst-d90bc8538711a38c.md)，直到 `Status = SUCCESSED`，可读取 `FileKey`、`FileSize`、`NoteName`。
4. **人工校验解析结果**：带 `TaskId` 调用 `DownloadAuditNote` 下载未后处理的结构化 xlsx，检查条目是否符合预期。
5. **确认或重传**：
   - 满意 → 调用 [ConfirmAndPostProcessAuditNote - 确认提交规则库用于审核](../../raw/_short/api-aimiaobi-2023-08-01-confirmandpostprocessaud-84319a0fa03a0d5f.md)，返回的 `Data` 与入参 `TaskId` 一致。
   - 不满意 → 修改源文件后重新执行步骤 1–4。
6. **轮询后处理进度**：调用 [GetAuditNotePostProcessingStatus - 获取规则库后处理进度](../../raw/_short/api-aimiaobi-2023-08-01-getauditnotepostprocessi-0aa9857194b67f71.md)，通过 `ProcessedLines / TotalLines` 估算进度，直到 `SUCCESSED`。
7. **验证生效**：调用 `GetAvailableAuditNotes` 确认规则库已可用于审核；需要存档或清理时分别使用 `DownloadAuditNote`（不带 `TaskId`）与 `DeleteAuditNote`。

## 关键参数

### 公共参数

- `WorkspaceId`（string，必填）：百炼业务空间唯一标识，示例 `llm-xx`。所有接口均需传入。
- `NoteId`（string，选填）：规则库 ID，不填默认 `Default`。当前版本实际只有 `Default` 一个规则库。
- `TaskId`（string）：`SubmitAuditNote` 返回的任务唯一标识。在 `GetAuditNoteProcessingStatus`、`ConfirmAndPostProcessAuditNote`、`GetAuditNotePostProcessingStatus` 中必填；在 `DownloadAuditNote` 中选填，且语义不同（见下）。

### SubmitAuditNote.FileKey 与文件格式

- 仅支持 `docx`、`xlsx`、`pdf` 三种格式。
- `xlsx` 必须为**两列**，表头必须为「审校依据」和「依据出处」；使用 xlsx 解析效果最佳，docx/pdf 由系统自动解析。
- 由于鉴权限制，当前只接受 OSS `FileKey`，不接受任意可访问 URL。

> **注意**：[SubmitAuditNote](../../raw/_short/api-aimiaobi-2023-08-01-submitauditnote-4dd821cdf8013394.md) 明确说明「接口功能正在迭代中，预计会在未来使用可访问的文件 URL 作为入参」。集成时请对入参形态做兼容封装，不要硬编码 OSS 假设。

### DownloadAuditNote 的 TaskId 语义（易错点）

| 是否传 `TaskId` | 下载内容 |
| --- | --- |
| 传 | 已通过 `SubmitAuditNote` 上传成功、但**尚未后处理**的结构化规则库 |
| 不传 | 已完成后处理、**当前可用于审核**的结构化规则库 |

返回值 `Data` 为下载链接（string）。

> **注意**：[DownloadAuditNote - 下载规则库](../../raw/_short/api-aimiaobi-2023-08-01-downloadauditnote-02e275cb53c50d03.md) 的入参说明中写作 `ConfirmAndProcessAuditNote`，而目录与实际接口名为 `ConfirmAndPostProcessAuditNote`（缺少 `Post`）。以 `ConfirmAndPostProcessAuditNote` 为准。

### 状态枚举

`GetAuditNoteProcessingStatus` 与 `GetAuditNotePostProcessingStatus` 共用同一组状态值：

- `PENDING`：待处理
- `RUNNING`：处理中
- `SUCCESSED`：成功（注意拼写为 `SUCCESSED`，非 `SUCCEEDED`）
- `FAILED`：失败

后处理状态额外返回 `NoteId`、`TotalLines`、`ProcessedLines`、`ErrorMessage`（仅失败时返回）、`CreateTime`、`CompletionTime`（格式 `YYYY-MM-DD HH:mm:ss`）。

## 返回结构与使用方式

所有接口共享统一响应外层：`RequestId`、`Success`(boolean)、`Code`(string)、`Message`(string)、`HttpStatusCode`(integer)、`Data`。业务数据全部在 `Data` 中，类型随接口不同：

- string：`SubmitAuditNote`（TaskId）、`ConfirmAndPostProcessAuditNote`（TaskId）、`DownloadAuditNote`（下载 URL）、`DeleteAuditNote`（成功返回 `SUCCESSED`）
- object：`GetAuditNoteProcessingStatus`、`GetAuditNotePostProcessingStatus`、`GetAvailableAuditNotes`

调用建议：

- 在 OpenAPI Explorer 中直接调试，可免去签名计算并自动生成 SDK 示例代码。
- 判断成功请同时校验 `Success == true` 与 `HttpStatusCode == 200`，不要依赖 `Code`/`Message`：文档示例中成功响应的 `Code` 仍为 `DataNotExists`、`Message` 为 `success`，属示例占位值。
- 解析与后处理均为异步任务，需轮询状态接口；后处理可用 `ProcessedLines/TotalLines` 做进度条。
- RAM 授权时按上表 Action 配置；写操作（Submit/Confirm）在文档中访问级别标为 `none`，读操作为 `get`，删除为 `delete`。
- 全妙产品支持 iframe 嵌入，前端集成可参考「客户对接_全妙公有云 iframe 定制方案」。

> **注意**：多处返回参数的声明类型与示例值不一致——`GetAuditNoteProcessingStatus.UpdateTime` 声明为 `long` 但描述/示例为日期字符串（示例 JSON 中为 `0`）；`GetAvailableAuditNotes.Id` 声明为 `string` 但示例为数字 `1`；`ConfirmAndPostProcessAuditNote.Data` 声明为 `string` 但示例为数字 `33`。反序列化时建议对这些字段做宽松处理（字符串/数字兼容）。

## 限制和注意事项

- **删除不可恢复**：`DeleteAuditNote` 删除账户下所有可供审核使用的自定义规则库，删除后无法找回。有存档需求请先用 `DownloadAuditNote` 保存。
- **NoteId 与删除范围**：`DeleteAuditNote` 提供选填 `NoteId`（默认 `Default`），但接口描述为「删除账户下所有可供审核使用的自定义规则库」。当前版本只有 `Default` 规则库，两者结果一致；若后续支持多规则库，请以最新文档确认删除粒度。
- **未确认即不生效**：仅调用 `SubmitAuditNote` 不会让规则库参与审核，必须经 `ConfirmAndPostProcessAuditNote` 后处理成功。
- **GetAvailableAuditNotes 只返回元信息**：仅能查询当前可用于审核的规则库（`Id`、`NoteId`、`UpdateTime`、`FileSize`、`NoteName`），查看具体条目需走 `DownloadAuditNote`。
- **TaskId 必须持久化**：查询状态、确认、下载未后处理结果都依赖它，丢失后无法定位任务。
- **请求语法不完整**：`SubmitAuditNote` 文档中的请求语法仅给出 `POST HTTP/1.1`，未列出路径；实际调用请以 OpenAPI Explorer / SDK 生成的请求为准。
- **变更历史**：`DownloadAuditNote`、`GetAvailableAuditNotes`、`DeleteAuditNote` 均记录 2025-11-11「OpenAPI 入参发生变更」，升级 SDK 前请核对变更详情。
- 错误码统一参见 AiMiaoBi 2023-08-01 错误中心。

## 来源文档

- [妙笔-文章审校-规则库管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaobi-article-proof-586a96e5a95fa4a7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-miaobi-article-proofreading-rule-library-management)
- [SubmitAuditNote](../../raw/_short/api-aimiaobi-2023-08-01-submitauditnote-4dd821cdf8013394.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitauditnote)
- [DownloadAuditNote - 下载规则库](../../raw/_short/api-aimiaobi-2023-08-01-downloadauditnote-02e275cb53c50d03.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-downloadauditnote)
- [GetAuditNotePostProcessingStatus - 获取规则库后处理进度](../../raw/_short/api-aimiaobi-2023-08-01-getauditnotepostprocessi-0aa9857194b67f71.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getauditnotepostprocessingstatus)
- [GetAuditNoteProcessingStatus - 查询规则库上传状态](../../raw/_short/api-aimiaobi-2023-08-01-getauditnoteprocessingst-d90bc8538711a38c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getauditnoteprocessingstatus)
- [GetAvailableAuditNotes - 查询可用规则库](../../raw/_short/api-aimiaobi-2023-08-01-getavailableauditnotes-ed16fde575f68a31.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getavailableauditnotes)
- [ConfirmAndPostProcessAuditNote - 确认提交规则库用于审核](../../raw/_short/api-aimiaobi-2023-08-01-confirmandpostprocessaud-84319a0fa03a0d5f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-confirmandpostprocessauditnote)
- [DeleteAuditNote - 删除规则库](../../raw/_short/api-aimiaobi-2023-08-01-deleteauditnote-7c2265362fc1e2b7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deleteauditnote)


