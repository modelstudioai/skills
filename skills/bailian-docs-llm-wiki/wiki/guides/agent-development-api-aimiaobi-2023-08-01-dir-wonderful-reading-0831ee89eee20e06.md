# agent development api aimiaobi 2023 08 01 dir wonderful reading 0831ee89eee20e06

本页汇总 AiMiaoBi（妙笔）`2023-08-01` 版本中「妙读-基础操作类」目录下的 6 个 OpenAPI 接口，覆盖文档/书籍上传、文档信息查询、字数统计、列表查询与批量删除。这些接口是妙读上层能力（文档摘要、全文脑图、问答总结、关键词抽取、改写等）的前置依赖：必须先完成文档导入并确认导入状态，才能调用后续生成类接口。所有接口均以 `WorkspaceId`（百炼业务空间 ID）为必填参数，且不支持资源级 RAM 授权。

## 接口清单与功能

参见目录页 [妙读-基础操作类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ba-5d8a869c59e15d95.md)。

| 接口 | 功能 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| UploadDoc | 文档上传（异步导入） | `aimiaobi:UploadDoc` | create |
| UploadBook | 书籍上传（批量） | `aimiaobi:UploadBook` | create |
| GetDocInfo | 查询单个文档信息与导入状态 | `aimiaobi:GetDocInfo` | get |
| GetFileContentLength | 获取文件字数 | `aimiaobi:GetFileContentLength` | get |
| ListDocs | 分页获取文档列表 | `aimiaobi:ListDocs` | list |
| DeleteDocs | 批量删除文档 | `aimiaobi:DeleteDocs` | delete |

所有接口的资源类型均为「全部资源（`*`）」，无条件关键字、无关联操作。

## 关键参数

### 公共参数

- `WorkspaceId`（string，必填）：百炼业务空间唯一标识，形如 `llm-2setzb9x4ewsd`。取值错误会直接返回 403 `NoPermission`。
- `CategoryId`（string，选填）：文档所在目录，不传时默认为 `default`。上传、查询、列表接口需保持一致，否则可能查不到目标文档。

### 上传类

[UploadDoc - 文档上传](../../raw/_short/api-aimiaobi-2023-08-01-uploaddoc-65330797e2012078.md) 与 [UploadBook - 书籍上传](../../raw/_short/api-aimiaobi-2023-08-01-uploadbook-70a69960e8a10bde.md) 的请求结构一致：

- `Docs`：`array<object>`，必填。每个元素包含 `DocName`、`FileUrl`、`CategoryId`。
- 返回 `Data.DocIds`（成功导入的文档 ID 数组）与 `Data.ExistedIds`（因已存在而未能上传的文档 ID 数组）。业务上需分别处理这两个数组，不能仅依据 `Success=true` 判定全部上传成功。

> **注意**：`DocName` / `FileUrl` 在 UploadDoc 中标注为**必填**，在 UploadBook 中标注为**选填**。建议统一按必填传入，避免书籍上传时因缺字段导致导入失败。

### 查询类

- GetDocInfo：`DocId`（必填）、`CategoryId`（选填）。返回 `DocName`、`DocType`、`FileUrl`、`Status`、`StatusMessage`、`VideoContents`（视频语音转写文本数组）、`PageInfo`（`Width` / `Height`）。
- GetFileContentLength：`DocName`、`FileUrl` 均为选填，返回 `Data.WordNum`（long，文件字数）。该接口按文件地址统计，不依赖 `DocId`。
- ListDocs：支持 `DocName`、`DocType`、`CategoryId`、`Statuses`（状态值数组）过滤；分页参数为 `Skip`、`MaxResults`、`NextToken`，返回 `TotalCount` 与下一页 `NextToken`。
- DeleteDocs：`DocIds`（`array<string>`，必填），返回体不含 `Data`，仅通过 `Success` / `Code` 判定结果。

### 公共返回字段

`RequestId`、`Code`（成功为 `successful`）、`HttpStatusCode`、`Message`、`Success`。建议以 `Success` + `Code` 双重判定，并记录 `RequestId` 便于排障。

## 使用方式

标准接入流程（异步导入 + 轮询）：

1. 调用 `UploadDoc`（或 `UploadBook`）提交 `FileUrl`，拿到 `DocIds`。
2. 轮询 [GetDocInfo](../../raw/_short/api-aimiaobi-2023-08-01-getdocinfo-e63b147cceaff4cb.md)，直到 `Data.Status == 1`。
3. 状态就绪后再调用摘要、全文脑图、问答内容总结、关键词抽取、改写等生成类接口。
4. 需要展示文档清单时用 `ListDocs`（可用 `Statuses` 过滤未就绪文档）；清理时用 `DeleteDocs` 批量删除。

调试建议：在 OpenAPI Explorer 中直接运行接口（如 `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/UploadDoc`），可免签名并自动生成 SDK 示例代码。

## 限制与注意事项

- **异步语义**：上传接口返回成功仅代表任务已受理，文档解析未完成。未等待 `Status=1` 就调用生成类接口会失败。
- **状态判定**：文档描述 `Status` 取值为 0/1，`1` 表示获取文档成功、可进行后续操作。

> **注意**：GetDocInfo 的返回示例中 `Status` 为 `0` 但 `StatusMessage` 为「导入成功」，ListDocs 示例中 `Status=0` 对应「导入完成」，与「1 表示成功」的文字说明不一致。实现时请以接口文字定义（`Status==1`）为准，并结合 `StatusMessage` 做兜底判断，不要照抄示例值。

- **重复上传**：同一文档重复提交会进入 `ExistedIds` 而非 `DocIds`，需做幂等处理。
- **权限**：所有接口不支持资源级授权，RAM 策略中 `Resource` 需写 `*`；403 `NoPermission` 的首要排查点是 `WorkspaceId` 是否正确、子账号是否被授予对应 `aimiaobi:*` Action。
- **分页**：`Skip` 与 `NextToken` 两种分页方式并存，建议优先使用 `NextToken` 连续翻页，避免深翻页时 `Skip` 带来的性能与一致性问题。

> **注意**：ListDocs 文档中 `CreateTime` 声明为 `long`，但示例值给出的是字符串 `2024-01-04 11:46:07`，实际示例 JSON 又为 `0`；`DocId` 声明为 `string`，示例 JSON 中却是数字 `12345`。解析响应时请对这两个字段做宽松类型兼容（字符串/数字均可），不要强类型硬绑定。

- 更多错误码见错误中心：`https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`；接口变更见各接口的「变更历史」。

## 来源文档

- [GetDocInfo](../../raw/_short/api-aimiaobi-2023-08-01-getdocinfo-e63b147cceaff4cb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdocinfo)
- [妙读-基础操作类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ba-5d8a869c59e15d95.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-reading-basic-operation-class)
- [GetFileContentLength - 获取文件长度](../../raw/_short/api-aimiaobi-2023-08-01-getfilecontentlength-7895970d20b8a70d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getfilecontentlength)
- [UploadBook - 书籍上传](../../raw/_short/api-aimiaobi-2023-08-01-uploadbook-70a69960e8a10bde.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-uploadbook)
- [UploadDoc - 文档上传](../../raw/_short/api-aimiaobi-2023-08-01-uploaddoc-65330797e2012078.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-uploaddoc)
- [ListDocs - 获取文档列表](../../raw/_short/api-aimiaobi-2023-08-01-listdocs-726e0c28b9af37d5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listdocs)
- [DeleteDocs - 批量删除文档](../../raw/_short/api-aimiaobi-2023-08-01-deletedocs-cde7906f2c831321.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletedocs)


