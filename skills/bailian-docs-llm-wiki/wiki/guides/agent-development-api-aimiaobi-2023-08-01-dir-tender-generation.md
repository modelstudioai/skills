# agent development api aimiaobi 2023 08 01 dir tender generation

AiMiaoBi（全妙）标书生成 API 提供从招标文档解析到标书写作、编辑和下载的完整工作流。该 API 组属于 `AiMiaoBi/2023-08-01` 版本，包含 7 个接口，覆盖异步任务提交、状态查询、内容编辑及文件导出等场景。开发者可通过这些接口将标书自动生成能力集成到自有业务系统中。

## API 总览

[标书生成](../../raw/_short/api-aimiaobi-2023-08-01-dir-tender-generation-ca1e7a54275d01f9.md) 目录下包含以下接口：

| 接口 | 功能 | RAM Action | 访问级别 |
|------|------|-----------|---------|
| AsyncUploadTenderDoc | 上传并解析招标文档 | `aimiaobi:AsyncUploadTenderDoc` | create |
| AsyncWritingBiddingDoc | 发起标书写作任务 | `aimiaobi:AsyncWritingBiddingDoc` | create |
| GetBiddingDocInfo | 查询标书写作结果与状态 | `aimiaobi:GetBiddingDocInfo` | get |
| GetBiddingRemainLimitNum | 查询剩余写作额度 | `aimiaobi:GetBiddingRemainLimitNum` | get |
| EditBiddingDoc | 编辑已生成的标书内容 | `aimiaobi:EditBiddingDoc` | update |
| DownloadBiddingDoc | 下载标书文件 | `aimiaobi:DownloadBiddingDoc` | get |
| ListBiddingDoc | 列出标书写作任务 | `aimiaobi:ListBiddingDoc` | list |

所有接口的资源类型均为"全部资源"，不支持资源级授权。

## 典型调用流程

```
1. AsyncUploadTenderDoc   → 上传招标文件，获取 TaskId
2. AsyncWritingBiddingDoc → 基于 TaskId 发起标书写作
3. GetBiddingDocInfo      → 轮询任务状态，获取生成内容
4. EditBiddingDoc         → （可选）修改标书内容
5. DownloadBiddingDoc     → 下载最终标书文件
```

辅助接口：
- **GetBiddingRemainLimitNum**：在发起写作前检查剩余额度，避免超限。
- **ListBiddingDoc**：按条件筛选历史任务，支持分页。

## 关键参数说明

### 公共参数

所有接口均接受 `WorkspaceId`（string），用于指定业务空间。虽然文档标注为"非必填"，但实际调用中缺少该值会返回 `403 NoPermission` 错误。

> **注意**：各接口文档中 WorkspaceId 的描述存在差异——[AsyncUploadTenderDoc - 招标文档解析](../../raw/_short/api-aimiaobi-2023-08-01-asyncuploadtenderdoc-c44972bda9d77b18.md) 称之为"工作空间 ID"，其余接口称为"业务空间 ID"，实际指向同一概念。建议始终传入有效的 WorkspaceId。

### AsyncUploadTenderDoc 请求参数

| 参数 | 类型 | 说明 |
|------|------|------|
| TenderDocName | string | 招标书文件名，如 `tender.pdf` |
| FileKey | string | 文件的 OSS Key，格式为 `oss://default/aimiaobi-service-prod/...` |

返回 `Data.TaskId`，后续所有操作依赖此 ID。

### AsyncWritingBiddingDoc 请求参数

| 参数 | 类型 | 说明 |
|------|------|------|
| TaskId | string | 由上传接口返回的任务 ID |
| Prompt | string | 自定义提示词，用于引导标书内容生成 |
| CompanyKeyword | string | 投标公司名称 |

详见 [AsyncWritingBiddingDoc - 标书写作](../../raw/_short/api-aimiaobi-2023-08-01-asyncwritingbiddingdoc-2448bdba888d3b83.md)。

### GetBiddingDocInfo 返回字段

| 字段 | 说明 |
|------|------|
| Step | 当前阶段：`analysis`（解析中）或 `writing`（写作中） |
| Status | 任务状态码：0=waiting, 1=running, 2=success, 3=pause, 4=fail |
| Content | 标书正文内容 |
| ContentType | 内容类型：`outline`（大纲）或 `bidding`（标书正文） |
| ContentFormat | 内容格式：`markdown` 或 `html` |
| TenderDocUrl | 原始招标书地址 |
| TenderFileType | 招标书文件类型：`pdf` 或 `docx` |

### EditBiddingDoc 请求参数

| 参数 | 类型 | 说明 |
|------|------|------|
| TaskId | string | 任务 ID |
| Content | string | 修改后的文本内容 |
| ContentType | string | `outline` 或 `bidding` |
| ContentFormat | string | `html` 或 `markdown` |

### ListBiddingDoc 分页与筛选

支持按 `TaskName`、`TaskStatus`、`CreateTimeStart`/`CreateTimeEnd` 筛选，使用 `Current`（页码）和 `Size`（每页条数，默认 10）分页。

> **注意**：`Skip`、`MaxResults`、`NextToken` 以及返回中的 `TotalCount` 字段已标记为废弃，请勿使用。分页应使用 `Current` + `Size`，总数通过返回的 `Total` 字段获取。

## 统一响应结构

所有接口返回格式一致：

```json
{
  "RequestId": "...",
  "HttpStatusCode": 200,
  "Code": "successful",
  "Message": "success",
  "Success": true,
  "Data": { ... }
}
```

判断请求是否成功应以 `Success` 字段为准。`Code` 字段在不同接口中取值略有差异（`successful` vs `success`），不建议作为唯一判断依据。

## 错误处理

所有接口共享相同的权限错误：

| HTTP 状态码 | 错误码 | 含义 |
|------------|--------|------|
| 403 | NoPermission | WorkspaceId 无效或未授权 |

更多错误码参见 [阿里云错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)。

## 限制与注意事项

1. **异步模型**：上传和写作均为异步接口，返回 TaskId 后需通过 `GetBiddingDocInfo` 轮询状态，直到 `Status=2`（success）。
2. **额度控制**：调用写作接口前建议先通过 `GetBiddingRemainLimitNum` 检查剩余额度，传入 `ApiName` 参数（如 `asyncUploadTenderDoc`）查询对应接口的可用次数。
3. **文件格式**：招标文档支持 PDF 和 DOCX；标书下载输出为 DOCX 格式（返回 URL 指向 `.docx` 文件）。
4. **调试工具**：所有接口均可在 [OpenAPI Explorer](https://api.aliyun.com/api/AiMiaoBi/2023-08-01/) 中在线调试，自动生成 SDK 代码示例。

## 来源文档

- [标书生成](../../raw/_short/api-aimiaobi-2023-08-01-dir-tender-generation-ca1e7a54275d01f9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-tender-generation)
- [AsyncUploadTenderDoc - 招标文档解析](../../raw/_short/api-aimiaobi-2023-08-01-asyncuploadtenderdoc-c44972bda9d77b18.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-asyncuploadtenderdoc)
- [GetBiddingRemainLimitNum - 获得标书写作剩余额度](../../raw/_short/api-aimiaobi-2023-08-01-getbiddingremainlimitnum-3d1bd6af4806959d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getbiddingremainlimitnum)
- [GetBiddingDocInfo - 获得标书写作结果](../../raw/_short/api-aimiaobi-2023-08-01-getbiddingdocinfo-2fba9aa02ef96557.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getbiddingdocinfo)
- [EditBiddingDoc - 编辑标书内容](../../raw/_short/api-aimiaobi-2023-08-01-editbiddingdoc-8f9a8217921fd807.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-editbiddingdoc)
- [DownloadBiddingDoc - 下载标书文件](../../raw/_short/api-aimiaobi-2023-08-01-downloadbiddingdoc-635cd728381c2cbb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-downloadbiddingdoc)
- [AsyncWritingBiddingDoc - 标书写作](../../raw/_short/api-aimiaobi-2023-08-01-asyncwritingbiddingdoc-2448bdba888d3b83.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-asyncwritingbiddingdoc)
- [ListBiddingDoc - 列出标书写作任务](../../raw/_short/api-aimiaobi-2023-08-01-listbiddingdoc-ca714519e77804be.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listbiddingdoc)


