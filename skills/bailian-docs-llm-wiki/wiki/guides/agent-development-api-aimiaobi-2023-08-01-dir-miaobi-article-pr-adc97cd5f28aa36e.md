# agent development api aimiaobi 2023 08 01 dir miaobi article pr adc97cd5f28aa36e

本页面汇总百炼平台妙笔（AiMiaoBi）产品 **文章审校-规则库管理** 模块的 API 接口，API 版本为 `2023-08-01`。该模块提供自定义审校规则库的完整生命周期管理能力，包括上传、结构化解析、确认启用、下载、状态查询和删除。开发者可通过这组接口将自定义审校规则集成到自动化内容审核流程中。

## 接口总览

根据 [妙笔-文章审校-规则库管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaobi-article-proof-586a96e5a95fa4a7.md)，本模块包含以下 7 个接口：

| 接口 | 功能 | RAM Action |
|------|------|------------|
| SubmitAuditNote | 上传自定义规则库并触发结构化解析 | `aimiaobi:SubmitAuditNote` |
| ConfirmAndPostProcessAuditNote | 确认解析结果并启动后处理，使规则库可用于审核 | `aimiaobi:ConfirmAndPostProcessAuditNote` |
| GetAuditNoteProcessingStatus | 查询规则库上传后的结构化解析进度 | `aimiaobi:GetAuditNoteProcessingStatus` |
| GetAuditNotePostProcessingStatus | 查询确认后后处理任务的进度 | `aimiaobi:GetAuditNotePostProcessingStatus` |
| DownloadAuditNote | 下载结构化后的规则库文件 | `aimiaobi:DownloadAuditNote` |
| GetAvailableAuditNotes | 查询当前可用于审核的规则库信息 | `aimiaobi:GetAvailableAuditNotes` |
| DeleteAuditNote | 删除用户账户下的自定义规则库 | `aimiaobi:DeleteAuditNote` |

所有接口的资源类型均为"全部资源"，不支持资源级授权。

## 核心工作流程

规则库从上传到可用需经历两个异步阶段：**结构化解析** → **后处理**。典型调用顺序如下：

```
1. GenerateUploadConfig        → 获取 OSS FileKey
2. SubmitAuditNote(FileKey)    → 返回 TaskId，触发结构化解析
3. GetAuditNoteProcessingStatus(TaskId)  → 轮询直到 SUCCESSED
4. DownloadAuditNote(TaskId)   → （可选）下载解析结果供人工检查
5. ConfirmAndPostProcessAuditNote(TaskId) → 确认并触发后处理
6. GetAuditNotePostProcessingStatus(TaskId) → 轮询直到 SUCCESSED
7. GetAvailableAuditNotes      → 确认规则库已可用于审核
```

如果第 4 步检查发现解析结果不满意，可修改原始文件后重新调用 `SubmitAuditNote`，无需执行第 5 步。

## 关键参数说明

### 公共参数

所有接口均需传入 `WorkspaceId`（string，必填），即阿里云百炼业务空间唯一标识。

### SubmitAuditNote 入参

详见 [SubmitAuditNote](../../raw/_short/api-aimiaobi-2023-08-01-submitauditnote-4dd821cdf8013394.md)。

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| WorkspaceId | string | 是 | 业务空间 ID |
| FileKey | string | 是 | OSS 文件路径，通过 `GenerateUploadConfig` 接口获取 |
| NoteId | string | 否 | 规则库 ID，不填默认 `Default` |

**文件格式要求：**
- 支持 `docx`、`xlsx`、`pdf` 三种格式
- `xlsx` 格式限制两列，表头必须为 **"审校依据"** 和 **"依据出处"**
- 推荐使用 `xlsx` 格式以获得更好的解析效果；`docx` 和 `pdf` 由系统自动解析

返回值中的 `Data` 字段为本次提交的 **TaskId**，后续所有操作均依赖此 ID。

### DownloadAuditNote 的双模式行为

根据 [DownloadAuditNote - 下载规则库](../../raw/_short/api-aimiaobi-2023-08-01-downloadauditnote-02e275cb53c50d03.md)，该接口通过 `TaskId` 参数的有无区分两种下载模式：

| 是否传入 TaskId | 下载内容 |
|----------------|---------|
| **传入** TaskId | 已上传但**未后处理**的结构化规则库（用于人工检查解析质量） |
| **不传** TaskId | 已完成后处理、**当前可用于审核**的结构化规则库 |

返回值 `Data` 为下载链接（URL）。

### 任务状态枚举

`GetAuditNoteProcessingStatus` 和 `GetAuditNotePostProcessingStatus` 返回的 `Status` 字段取值一致：

| 状态值 | 含义 |
|--------|------|
| `PENDING` | 待处理 |
| `RUNNING` | 处理中 |
| `SUCCESSED` | 成功 |
| `FAILED` | 失败 |

> **注意**：状态值 `SUCCESSED` 并非标准英文拼写（通常为 `SUCCEEDED`），这是接口实际返回值，开发时请按此字面值进行判断。

### 后处理进度详情

[GetAuditNotePostProcessingStatus - 获取规则库后处理进度](../../raw/_short/api-aimiaobi-2023-08-01-getauditnotepostprocessi-0aa9857194b67f71.md) 额外返回以下字段，可用于展示进度条：

| 字段 | 类型 | 说明 |
|------|------|------|
| TotalLines | integer | 结构化规则库总行数 |
| ProcessedLines | integer | 已完成后处理的行数 |
| ErrorMessage | string | 仅失败时返回 |
| CreateTime | string | 任务创建时间（`YYYY-MM-DD HH:mm:ss`） |
| CompletionTime | string | 任务完成时间 |

## 统一返回结构

所有接口共享以下顶层返回字段：

```json
{
  "RequestId": "F2F366D6-E9FE-1006-BB70-2C650896AAB5",
  "Success": true,
  "Code": "...",
  "Message": "success",
  "HttpStatusCode": 200,
  "Data": "..."
}
```

`Data` 的类型因接口而异：`SubmitAuditNote` / `ConfirmAndPostProcessAuditNote` / `DownloadAuditNote` / `DeleteAuditNote` 返回 string；`GetAuditNoteProcessingStatus` / `GetAuditNotePostProcessingStatus` / `GetAvailableAuditNotes` 返回 object。

## 限制与注意事项

1. **FileKey 获取方式**：当前 `SubmitAuditNote` 仅接受通过 `GenerateUploadConfig` 生成的 OSS FileKey，不支持直接传入文件 URL。据文档说明，未来迭代可能支持可访问的文件 URL 作为入参。

2. **删除不可恢复**：`DeleteAuditNote` 会删除用户账户下可供审核使用的自定义规则库，删除后无法找回。如需存档，请提前调用 `DownloadAuditNote` 保存。

3. **NoteId 默认值**：多个接口的 `NoteId` 参数不填时默认为 `Default`。当前版本中规则库 ID 体系以 `Default` 为主。

4. **iframe 嵌入**：全妙产品支持 iframe 嵌入方式对接，具体方案参见客户对接文档。

5. **调试工具**：所有接口均可在 [OpenAPI Explorer](https://api.aliyun.com/api/AiMiaoBi/2023-08-01/) 中直接调试运行，自动生成 SDK 代码示例。

6. **错误码**：统一参考 [AiMiaoBi 错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)。

## 来源文档

- [妙笔-文章审校-规则库管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaobi-article-proof-586a96e5a95fa4a7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-miaobi-article-proofreading-rule-library-management)
- [SubmitAuditNote](../../raw/_short/api-aimiaobi-2023-08-01-submitauditnote-4dd821cdf8013394.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitauditnote)
- [ConfirmAndPostProcessAuditNote - 确认提交规则库用于审核](../../raw/_short/api-aimiaobi-2023-08-01-confirmandpostprocessaud-84319a0fa03a0d5f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-confirmandpostprocessauditnote)
- [DownloadAuditNote - 下载规则库](../../raw/_short/api-aimiaobi-2023-08-01-downloadauditnote-02e275cb53c50d03.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-downloadauditnote)
- [GetAuditNotePostProcessingStatus - 获取规则库后处理进度](../../raw/_short/api-aimiaobi-2023-08-01-getauditnotepostprocessi-0aa9857194b67f71.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getauditnotepostprocessingstatus)
- [DeleteAuditNote - 删除规则库](../../raw/_short/api-aimiaobi-2023-08-01-deleteauditnote-7c2265362fc1e2b7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deleteauditnote)
- [GetAuditNoteProcessingStatus - 查询规则库上传状态](../../raw/_short/api-aimiaobi-2023-08-01-getauditnoteprocessingst-d90bc8538711a38c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getauditnoteprocessingstatus)
- [GetAvailableAuditNotes - 查询可用规则库](../../raw/_short/api-aimiaobi-2023-08-01-getavailableauditnotes-ed16fde575f68a31.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getavailableauditnotes)


