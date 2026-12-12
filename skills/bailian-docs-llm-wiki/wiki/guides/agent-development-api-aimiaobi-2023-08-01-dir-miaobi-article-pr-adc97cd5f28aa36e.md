# agent development api aimiaobi 2023 08 01 dir miaobi article pr adc97cd5f28aa36e

本页汇总百炼「妙笔（AiMiaoBi）2023-08-01」版本中**文章审校 - 规则库管理**目录下的 7 个 OpenAPI 接口，用于上传、解析、确认、下载、查询和删除自定义审校规则库。规则库是文章审校任务的判定依据来源，需先完成「上传解析 → 二次确认 → 后处理」三段式流程，才能被审核任务使用。接口清单见 [妙笔-文章审校-规则库管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaobi-article-proof-586a96e5a95fa4a7.md)。

## 接口清单

| 接口 | 作用 | 关键入参 | 关键出参 |
| --- | --- | --- | --- |
| SubmitAuditNote | 提交规则库文件，触发结构化解析 | WorkspaceId、FileKey、NoteId | Data = TaskId |
| GetAuditNoteProcessingStatus | 查询上传/解析任务状态 | WorkspaceId、TaskId | Status、FileKey、FileSize、NoteName |
| DownloadAuditNote | 下载结构化规则库 | WorkspaceId、TaskId(可选)、NoteId | Data = 下载链接 |
| ConfirmAndPostProcessAuditNote | 确认解析结果并触发后处理 | WorkspaceId、TaskId | Data = TaskId |
| GetAuditNotePostProcessingStatus | 查询后处理进度 | WorkspaceId、TaskId | Status、TotalLines、ProcessedLines |
| GetAvailableAuditNotes | 查询当前可用于审核的规则库元信息 | WorkspaceId、NoteId | NoteId、NoteName、FileSize、UpdateTime |
| DeleteAuditNote | 删除可用于审核的规则库 | WorkspaceId、NoteId | Data = "SUCCESSED" |

所有接口的 RAM 权限点形如 `aimiaobi:<接口名>`，资源类型为「全部资源」（`*`），不支持资源级授权，无条件关键字与关联操作。

## 关键参数

### WorkspaceId（全部接口必填）
阿里云百炼业务空间唯一标识，示例 `llm-xx`。所有规则库操作均以业务空间为隔离边界。

### FileKey（SubmitAuditNote 必填）
规则库文件在阿里云 OSS 中的 FileKey，示例 `oss://default/your/file/key`。需先通过通用接口 `GenerateUploadConfig` 上传文件获得。文件格式约束见 [SubmitAuditNote](../../raw/_short/api-aimiaobi-2023-08-01-submitauditnote-4dd821cdf8013394.md)：

- 仅支持 `docx`、`xlsx`、`pdf`；
- `xlsx` 必须为两列，表头固定为「审校依据」和「依据出处」；
- 推荐 `xlsx`，解析效果最好；`docx`/`pdf` 由系统自动解析。

### TaskId
`SubmitAuditNote` 返回的任务唯一标识（示例 `xxx_Default_89123748917`），贯穿状态查询、下载、确认三类接口，**必须持久化保存**。

### NoteId
规则库 ID，选填，不填默认为 `Default`。当前版本实际只有 `Default` 一个规则库槽位（`GetAuditNotePostProcessingStatus` 明确说明「现有版本默认为 Default」）。

### 状态枚举
`GetAuditNoteProcessingStatus` 与 `GetAuditNotePostProcessingStatus` 共用同一套状态值：

- `PENDING`：待处理
- `RUNNING`：处理中
- `SUCCESSED`：成功（注意拼写为 SUCCESSED，非 SUCCEEDED）
- `FAILED`：失败，后处理接口会额外返回 `ErrorMessage`

后处理进度可通过 `ProcessedLines / TotalLines` 计算百分比。

## 使用方式

标准调用链：

1. **上传文件**：调用 `GenerateUploadConfig` 获取上传配置并上传规则库文件，拿到 `FileKey`。
2. **提交解析**：`SubmitAuditNote(WorkspaceId, FileKey[, NoteId])` → 保存返回的 `TaskId`。系统会生成 xlsx 格式的结构化解析结果。
3. **轮询解析状态**：`GetAuditNoteProcessingStatus(TaskId)` 直到 `Status = SUCCESSED`，可读取 `FileKey`、`FileSize`、`NoteName`。
4. **人工校验**：`DownloadAuditNote(WorkspaceId, TaskId)` 下载**未后处理**的解析结果，检查条目是否符合预期。
   - 不满意：修改源文件后回到第 1 步重新 `SubmitAuditNote`。
   - 满意：进入第 5 步。
5. **确认并后处理**：`ConfirmAndPostProcessAuditNote(WorkspaceId, TaskId)`，详见 [ConfirmAndPostProcessAuditNote - 确认提交规则库用于审核](../../raw/_short/api-aimiaobi-2023-08-01-confirmandpostprocessaud-84319a0fa03a0d5f.md)。
6. **轮询后处理进度**：`GetAuditNotePostProcessingStatus(TaskId)` 直到 `SUCCESSED`。
7. **投入使用**：`GetAvailableAuditNotes` 确认规则库已生效；不带 `TaskId` 调用 `DownloadAuditNote` 可下载当前生效版本。

### DownloadAuditNote 的双语义

`TaskId` 是否传入决定下载对象，这是最容易踩坑的点（见 [DownloadAuditNote - 下载规则库](../../raw/_short/api-aimiaobi-2023-08-01-downloadauditnote-02e275cb53c50d03.md)）：

| 是否传 TaskId | 下载内容 |
| --- | --- |
| 传 | 已上传解析成功、但**尚未后处理**的结构化规则库（用于校验） |
| 不传 | 已后处理、**当前可用于审核**的结构化规则库（用于存档） |

### 调试与 SDK

所有接口均可在 OpenAPI Explorer（`https://api.aliyun.com/api/AiMiaoBi/2023-08-01/<接口名>`）直接调试并自动生成 SDK 示例代码，免去手工签名。错误码统一查阅错误中心 `https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`。

### 统一响应结构

```json
{
  "RequestId": "F2F366D6-E9FE-1006-BB70-2C650896AAB5",
  "Success": true,
  "Code": "DataNotExists",
  "Message": "success",
  "HttpStatusCode": 200,
  "Data": "..."
}
```

判断成功请以 `Success` / `HttpStatusCode` 为准。

> **注意**：官方示例中 `Success: true` 与 `Code: "DataNotExists"` 同时出现，`Code` 字段在示例里只是占位值，不要把 `Code == "DataNotExists"` 当作成功判据。

## 限制和注意事项

- **删除不可恢复**：`DeleteAuditNote` 删除后无法找回，存档需求请先用 `DownloadAuditNote`（不传 TaskId）保存。
- **FileKey 而非 URL**：当前 `SubmitAuditNote` 因鉴权限制只接受 OSS FileKey。
- **xlsx 表头强约束**：列数与表头文案不符会直接影响解析质量。
- **必须二次确认**：解析完成不等于生效，未调用 `ConfirmAndPostProcessAuditNote` 的规则库不会进入审核可用集合，`GetAvailableAuditNotes` 也查不到。
- **TaskId 丢失不可补**：文档反复强调需妥善保存，接口未提供按 NoteId 反查 TaskId 的能力。
- **iframe 集成**：全妙产品支持 iframe 嵌入，参见「客户对接_全妙公有云 iframe 定制方案」。

### 文档中的不一致与待确认项

> **注意**：`DownloadAuditNote` 的参数说明中把确认接口写作 `ConfirmAndProcessAuditNote`，而目录与实际接口名为 **`ConfirmAndPostProcessAuditNote`**（缺少 `Post`）。以目录与 OpenAPI Explorer 中的实际接口名为准。

> **注意**：`DeleteAuditNote` 的功能描述为「删除用户账户下**所有**可供审核使用的自定义规则库」，但入参又提供了可选的 `NoteId`（默认 Default）。删除粒度究竟是账户级还是 NoteId 级存在歧义，生产环境调用前建议先在测试业务空间验证。

> **注意**：`SubmitAuditNote` 说明「接口功能正在迭代中，预计会在未来使用可访问的文件 URL 作为入参」。该表述为规划性描述，当前仍必须使用 FileKey；集成时请对入参形态做兼容封装。

> **注意**：部分返回字段的类型声明与示例不一致——`ConfirmAndPostProcessAuditNote.Data` 声明为 string 但示例为数字 `33`；`GetAuditNoteProcessingStatus.Data.UpdateTime` 声明为 long 但描述示例为 `2024-11-25 11:40:50`、JSON 示例为 `0`；`GetAvailableAuditNotes.Data.Id` 声明为 string 但示例为数字 `1`。反序列化时建议按宽松类型（字符串/数字兼容）处理。

> **注意**：`DownloadAuditNote`、`DeleteAuditNote`、`GetAvailableAuditNotes` 的变更历史均记录「2025-11-11 OpenAPI 入参发生变更」（主要为新增 `NoteId`）。使用旧版 SDK 时可能缺少 `NoteId` 字段，请升级 SDK 或以最新 OpenAPI 元数据为准。

## 来源文档

- [妙笔-文章审校-规则库管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaobi-article-proof-586a96e5a95fa4a7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-miaobi-article-proofreading-rule-library-management)
- [ConfirmAndPostProcessAuditNote - 确认提交规则库用于审核](../../raw/_short/api-aimiaobi-2023-08-01-confirmandpostprocessaud-84319a0fa03a0d5f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-confirmandpostprocessauditnote)
- [SubmitAuditNote](../../raw/_short/api-aimiaobi-2023-08-01-submitauditnote-4dd821cdf8013394.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitauditnote)
- [DownloadAuditNote - 下载规则库](../../raw/_short/api-aimiaobi-2023-08-01-downloadauditnote-02e275cb53c50d03.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-downloadauditnote)
- [DeleteAuditNote - 删除规则库](../../raw/_short/api-aimiaobi-2023-08-01-deleteauditnote-7c2265362fc1e2b7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deleteauditnote)
- [GetAuditNotePostProcessingStatus - 获取规则库后处理进度](../../raw/_short/api-aimiaobi-2023-08-01-getauditnotepostprocessi-0aa9857194b67f71.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getauditnotepostprocessingstatus)
- [GetAvailableAuditNotes - 查询可用规则库](../../raw/_short/api-aimiaobi-2023-08-01-getavailableauditnotes-ed16fde575f68a31.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getavailableauditnotes)
- [GetAuditNoteProcessingStatus - 查询规则库上传状态](../../raw/_short/api-aimiaobi-2023-08-01-getauditnoteprocessingst-d90bc8538711a38c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getauditnoteprocessingstatus)


