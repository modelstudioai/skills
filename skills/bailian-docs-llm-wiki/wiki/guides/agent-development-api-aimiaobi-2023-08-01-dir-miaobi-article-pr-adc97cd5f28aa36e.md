# agent development api aimiaobi 2023 08 01 dir miaobi article pr adc97cd5f28aa36e

本页面汇总 AiMiaoBi（妙笔）`2023-08-01` 版本中「文章审校 - 规则库管理」目录下的全部 API，用于在百炼业务空间内上传、解析、确认、下载和删除自定义审校规则库。整套接口围绕一个 `TaskId` 串联：先提交文件得到任务 ID，轮询解析状态，确认后触发后处理，最终使规则库可用于智能审校任务。完整接口清单见 [妙笔-文章审校-规则库管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaobi-article-proof-586a96e5a95fa4a7.md)。

## 接口总览

| 接口 | 作用 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| SubmitAuditNote | 提交规则库文件并启动结构化解析 | `aimiaobi:SubmitAuditNote` | none |
| GetAuditNoteProcessingStatus | 查询上传/解析进度与结果元信息 | `aimiaobi:GetAuditNoteProcessingStatus` | get |
| ConfirmAndPostProcessAuditNote | 确认采用解析结果，触发后处理 | `aimiaobi:ConfirmAndPostProcessAuditNote` | none |
| GetAuditNotePostProcessingStatus | 查询后处理进度（按行统计） | `aimiaobi:GetAuditNotePostProcessingStatus` | get |
| DownloadAuditNote | 获取结构化规则库下载链接 | `aimiaobi:DownloadAuditNote` | get |
| GetAvailableAuditNotes | 查询当前可用于审核的规则库 | `aimiaobi:GetAvailableAuditNotes` | get |
| DeleteAuditNote | 删除可用规则库（不可恢复） | `aimiaobi:DeleteAuditNote` | delete |

所有接口的资源类型均为「全部资源」（`*`），不支持资源级授权，无条件关键字与关联操作。

## 关键参数

### 公共入参

- `WorkspaceId`（string，必填）：百炼业务空间唯一标识，形如 `llm-xx`。所有接口均需传入。
- `NoteId`（string，选填）：规则库 ID，不填默认为 `Default`。出现在 SubmitAuditNote、DownloadAuditNote、DeleteAuditNote、GetAvailableAuditNotes 中。
- `TaskId`（string）：由 SubmitAuditNote 返回的任务唯一标识，形如 `xxx_Default_89123748917`。**必须妥善保存**，后续状态查询、确认、下载均依赖它。

### 文件入参约束

[SubmitAuditNote](../../raw/_short/api-aimiaobi-2023-08-01-submitauditnote-4dd821cdf8013394.md) 使用 `FileKey`（OSS 路径，如 `oss://default/your/file/key`）而非可访问 URL：

- FileKey 需通过 `GenerateUploadConfig`（通用文件上传下载接口）生成。
- 仅支持 `docx`、`xlsx`、`pdf` 三种格式。
- `xlsx` 限制为两列，表头必须为「审校依据」和「依据出处」；该格式解析效果最佳，docx/pdf 由系统自动解析。

> **注意**：SubmitAuditNote 文档明确说明「接口功能正在迭代中，预计会在未来使用可访问的文件 URL 作为入参」。当前实现仍以 `FileKey` 为准，请勿按 URL 方式编码。

### 状态枚举

两个状态查询接口共用同一套 `Status` 取值：`PENDING`（待处理）、`RUNNING`（处理中）、`SUCCESSED`（成功）、`FAILED`（失败）。注意成功态拼写为 `SUCCESSED`（非标准英文 `SUCCEEDED`），字符串比较时不要写错。

### 返回结构差异

- SubmitAuditNote / ConfirmAndPostProcessAuditNote / DownloadAuditNote / DeleteAuditNote：`Data` 为 string（分别是 TaskId、TaskId、下载 URL、`SUCCESSED`）。
- GetAuditNoteProcessingStatus：`Data` 为 object，含 `Status`、`UpdateTime`、`TaskId`、`FileKey`、`FileSize`、`NoteName`。
- GetAuditNotePostProcessingStatus：`Data` 为 object，含 `NoteId`、`Status`、`TotalLines`、`ProcessedLines`、`ErrorMessage`、`CreateTime`、`CompletionTime`，可用 `ProcessedLines / TotalLines` 计算进度百分比。
- GetAvailableAuditNotes：`Data` 为 object，含 `Id`、`NoteId`、`UpdateTime`、`FileSize`（字节）、`NoteName`。

外层统一包含 `RequestId`、`Success`、`Code`、`Message`、`HttpStatusCode`。

> **注意**：多处示例存在类型不一致——ConfirmAndPostProcessAuditNote 声明 `Data` 为 string 但示例返回数字 `33`；GetAvailableAuditNotes 声明 `Id` 为 string 但示例为数字 `1`；GetAuditNoteProcessingStatus 的 `UpdateTime` 声明为 long，描述示例却是日期字符串 `2024-11-25 11:40:50`，而 JSON 示例中为 `0`。建议客户端做宽松解析（按字符串兜底），不要强绑定类型。另外所有示例中的 `Code` 均为 `DataNotExists` 却同时 `Success: true`，属文档示例遗留问题，判断成败请以 `Success` / `HttpStatusCode` 为准。

## 使用方式

### 标准调用链

```text
GenerateUploadConfig → 上传文件到 OSS，得到 FileKey
        ↓
SubmitAuditNote(WorkspaceId, FileKey[, NoteId]) → TaskId
        ↓
轮询 GetAuditNoteProcessingStatus(TaskId) 直到 Status = SUCCESSED
        ↓
（可选）DownloadAuditNote(TaskId) 取回 xlsx 解析结果，人工核对
        ↓
满意 → ConfirmAndPostProcessAuditNote(TaskId)
不满意 → 修改源文件后重新 SubmitAuditNote
        ↓
轮询 GetAuditNotePostProcessingStatus(TaskId) 直到 Status = SUCCESSED
        ↓
GetAvailableAuditNotes() 确认规则库已生效 → 供审校任务使用
```

### DownloadAuditNote 的双模式

[DownloadAuditNote - 下载规则库](../../raw/_short/api-aimiaobi-2023-08-01-downloadauditnote-02e275cb53c50d03.md) 的行为由是否传 `TaskId` 决定：

- **传 `TaskId`**：下载已上传解析成功、但尚未后处理的结构化规则库（用于二次确认前的核对）。
- **不传 `TaskId`**：下载已完成后处理、当前可用于审核的结构化规则库（配合 `NoteId` 指定目标库）。

返回值是下载链接字符串，需自行发起 HTTP GET 获取文件。

> **注意**：DownloadAuditNote 的参数说明中将确认接口写作 `ConfirmAndProcessAuditNote`，与实际接口名 `ConfirmAndPostProcessAuditNote` 不一致，以 [ConfirmAndPostProcessAuditNote - 确认提交规则库用于审核](../../raw/_short/api-aimiaobi-2023-08-01-confirmandpostprocessaud-84319a0fa03a0d5f.md) 为准。

### 调试与鉴权

所有接口均可在 OpenAPI Explorer 中直接运行（免签名），并自动生成 SDK 示例代码。RAM 用户/角色需在权限策略的 `Action` 中授予对应的 `aimiaobi:*` 权限点。错误码统一查阅 AiMiaoBi `2023-08-01` 错误中心。

## 限制和注意事项

1. **删除不可逆且范围较大**。[DeleteAuditNote - 删除规则库](../../raw/_short/api-aimiaobi-2023-08-01-deleteauditnote-7c2265362fc1e2b7.md) 的描述为「删除用户账户下所有可供审核使用的自定义规则库」，删除后无法找回。需要存档时请先调用 DownloadAuditNote 保存。

   > **注意**：该接口同时提供了可选的 `NoteId` 参数（默认 `Default`），与「删除全部」的文字描述存在歧义。生产环境请显式传入 `NoteId` 并在测试空间验证实际删除范围，避免误删。

2. **NoteId 目前实质只有 Default**。GetAuditNotePostProcessingStatus 明确写明「现有版本默认为 Default」，多规则库并行管理能力尚不完整，不要依赖自定义 NoteId 做隔离。

3. **异步任务需轮询**。SubmitAuditNote 与 ConfirmAndPostProcessAuditNote 均为异步提交，返回成功仅代表任务已受理。必须分别用 GetAuditNoteProcessingStatus 和 GetAuditNotePostProcessingStatus 确认终态后再进行下一步；`FAILED` 时读取 `ErrorMessage`。

4. **TaskId 无列表接口**。文档未提供按 WorkspaceId 反查历史 TaskId 的能力，丢失 TaskId 将无法定位未后处理的解析结果，建议在业务侧持久化。

5. **GetAvailableAuditNotes 只返回已生效的库**，看不到上传中或待确认的规则库；查看内容需改用 DownloadAuditNote。

6. **入参近期有变更**。DownloadAuditNote、DeleteAuditNote、GetAvailableAuditNotes 三个接口在 2025-11-11 均有「OpenAPI 入参发生变更」记录。集成前请以 OpenAPI Explorer 中的最新元数据校验参数，本页内容可能滞后。

7. **iframe 嵌入场景**另有对接方案（全妙公有云 iframe 定制方案），与本组 OpenAPI 调用路径不同，勿混用。

## 来源文档

- [SubmitAuditNote](../../raw/_short/api-aimiaobi-2023-08-01-submitauditnote-4dd821cdf8013394.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitauditnote)
- [妙笔-文章审校-规则库管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaobi-article-proof-586a96e5a95fa4a7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-miaobi-article-proofreading-rule-library-management)
- [ConfirmAndPostProcessAuditNote - 确认提交规则库用于审核](../../raw/_short/api-aimiaobi-2023-08-01-confirmandpostprocessaud-84319a0fa03a0d5f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-confirmandpostprocessauditnote)
- [DownloadAuditNote - 下载规则库](../../raw/_short/api-aimiaobi-2023-08-01-downloadauditnote-02e275cb53c50d03.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-downloadauditnote)
- [DeleteAuditNote - 删除规则库](../../raw/_short/api-aimiaobi-2023-08-01-deleteauditnote-7c2265362fc1e2b7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deleteauditnote)
- [GetAuditNotePostProcessingStatus - 获取规则库后处理进度](../../raw/_short/api-aimiaobi-2023-08-01-getauditnotepostprocessi-0aa9857194b67f71.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getauditnotepostprocessingstatus)
- [GetAuditNoteProcessingStatus - 查询规则库上传状态](../../raw/_short/api-aimiaobi-2023-08-01-getauditnoteprocessingst-d90bc8538711a38c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getauditnoteprocessingstatus)
- [GetAvailableAuditNotes - 查询可用规则库](../../raw/_short/api-aimiaobi-2023-08-01-getavailableauditnotes-ed16fde575f68a31.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getavailableauditnotes)


