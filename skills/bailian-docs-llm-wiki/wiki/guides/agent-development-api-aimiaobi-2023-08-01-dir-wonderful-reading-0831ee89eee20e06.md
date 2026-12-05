# agent development api aimiaobi 2023 08 01 dir wonderful reading 0831ee89eee20e06

本页汇总 AiMiaoBi（妙笔）`2023-08-01` 版本中「妙读 - 基础操作类」目录下的全部 API，覆盖文档/书籍的上传、查询、字数统计与批量删除。这些接口是妙读能力（摘要、全文脑图、问答总结、关键词抽取、改写等）的前置依赖：先把文件导入业务空间并等待解析完成，再调用上层生成类接口。完整目录见 [妙读-基础操作类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ba-5d8a869c59e15d95.md)。

## 接口一览

| 接口 | 用途 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| UploadDoc | 上传文档（异步解析） | `aimiaobi:UploadDoc` | create |
| UploadBook | 上传书籍（批量） | `aimiaobi:UploadBook` | create |
| GetDocInfo | 查询单个文档信息与解析状态 | `aimiaobi:GetDocInfo` | get |
| ListDocs | 分页获取文档列表 | `aimiaobi:ListDocs` | list |
| GetFileContentLength | 获取文件字数 | `aimiaobi:GetFileContentLength` | get |
| DeleteDocs | 批量删除文档 | `aimiaobi:DeleteDocs` | delete |

所有接口的资源类型均为「全部资源」（`*`），不支持资源级授权，无条件关键字与关联操作。

## 公共约定

- **WorkspaceId**：所有接口必填，取值为百炼业务空间 ID（形如 `llm-2setzb9x4ewsd`）。取值错误会直接返回 `403 NoPermission`。
- **CategoryId**：文档所在目录，不传时默认为 `default`。
- **统一响应结构**：`RequestId`、`Code`（成功为 `successful`）、`HttpStatusCode`、`Message`、`Success`，业务数据放在 `Data` 中。判断成功建议同时校验 `Success == true` 与 `Code == "successful"`。
- **调试**：可在 OpenAPI Explorer 直接运行并生成 SDK 示例，例如 `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/UploadDoc`。

## 关键参数

### UploadDoc / UploadBook

两者请求体结构一致：`WorkspaceId` + `Docs`（`array<object>`，元素含 `DocName`、`FileUrl`、`CategoryId`）。

返回 `Data.DocIds`（成功导入的文档 ID 数组）与 `Data.ExistedIds`（因已存在而未导入的文档 ID 数组）。**注意 `ExistedIds` 不是失败重试列表**，重复文件会被去重，需要按业务逻辑决定是否复用已有 DocId。

> **注意**：[UploadDoc - 文档上传](../../raw/_short/api-aimiaobi-2023-08-01-uploaddoc-65330797e2012078.md) 中 `DocName`、`FileUrl` 标注为**必填**，而 [UploadBook - 书籍上传](../../raw/_short/api-aimiaobi-2023-08-01-uploadbook-70a69960e8a10bde.md) 中标注为**非必填**。实际调用请始终传入这两个字段，避免服务端校验差异导致失败。

### GetDocInfo

请求：`WorkspaceId`（必填）、`DocId`（必填）、`CategoryId`（可选）。

返回 `Data` 主要字段：

| 字段 | 说明 |
| --- | --- |
| `DocName` / `DocType` / `FileUrl` | 文档名称、类型（如 `pdf`）、文件地址 |
| `Status` | 解析状态，`1` 表示就绪，可进行摘要/脑图等后续操作 |
| `StatusMessage` | 状态描述，如「导入成功」 |
| `VideoContents` | 视频类文件的语音转写文本数组 |
| `PageInfo.Width` / `Height` | 页面尺寸信息 |
| `CategoryId` | 所属目录 |

> **注意**：GetDocInfo 的参数表说明「状态为 1 时表示获取文档成功」，但同页 JSON 示例给出的是 `"Status": 0` 且 `StatusMessage` 为「导入成功」；ListDocs 示例同样使用 `Status: 0` / 「导入完成」。示例与文字描述不一致，请以 `Status == 1` 作为就绪判据，并在轮询中兼容其他状态值。

### ListDocs

支持按 `DocName`、`DocType`、`CategoryId`、`Statuses`（`array<integer>`）过滤。分页有两套参数：`Skip` + `MaxResults`（偏移分页）与 `NextToken`（游标分页）。响应返回 `Data`（文档数组）、`TotalCount`、`MaxResults`、`NextToken`。推荐优先使用 `NextToken` 翻页，直到返回的 `NextToken` 为空。

> **注意**：ListDocs 返回表中 `CreateTime` 类型为 `long`，但示例值写成 `2024-01-04 11:46:07`（字符串日期），JSON 示例中又是 `0`；`DocId` 声明为 `string`，示例中却是数字 `12345`。解析响应时请对这两个字段做宽松处理（时间戳/字符串、数字/字符串均兼容）。

### GetFileContentLength

请求：`WorkspaceId`（必填）、`DocName`（可选）、`FileUrl`（可选）。返回 `Data.WordNum`（`long`，文件字数）。该接口面向尚未入库的文件，可用于上传前的容量预估。

### DeleteDocs

请求：`WorkspaceId` + `DocIds`（`array<string>`，必填）。响应不含 `Data`，仅返回通用状态字段。

## 典型使用流程

```text
1. （可选）GetFileContentLength(FileUrl) → 预估字数
2. UploadDoc / UploadBook(WorkspaceId, Docs[]) → 拿到 DocIds
3. 轮询 GetDocInfo(WorkspaceId, DocId)，直到 Status == 1
4. 调用妙读上层能力：摘要 / 全文脑图 / 问答总结 / 关键词抽取 / 改写
5. 管理侧：ListDocs 分页巡检，DeleteDocs 批量清理
```

第 3 步不可省略。[UploadDoc - 文档上传](../../raw/_short/api-aimiaobi-2023-08-01-uploaddoc-65330797e2012078.md) 明确说明上传为异步实现，必须循环调用 `GetDocInfo` 检查状态后才能进行后续生成操作。建议采用指数退避轮询并设置超时上限，避免高频空转。

## 限制与注意事项

- **权限**：需在 RAM 策略的 `Action` 中授予对应 `aimiaobi:*` 权限；由于不支持资源级授权，`Resource` 只能写 `*`。
- **错误码**：各接口共同列出 `403 / NoPermission / You are not authorized to perform this action.`，排查方向为 WorkspaceId 赋值与 RAM 授权。其余错误码参见 [错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)。
- **幂等性**：上传接口通过 `ExistedIds` 表达去重结果，重复提交同一文件不会产生新 DocId。
- **文件来源**：`FileUrl` 需为服务端可访问的地址（示例为 `http(s)://.../xxx.pdf`），本地文件需先上传至可公网/内网访问的存储。
- **目录隔离**：`GetDocInfo`、`ListDocs` 均可按 `CategoryId` 过滤，跨目录查询时请显式传参，不要依赖默认 `default`。
- **文档一致性**：部分接口（如 GetDocInfo）在原始页面未给出 OpenAPI Explorer 调试链接，但同样可在 Explorer 中按 `AiMiaoBi/2023-08-01/<接口名>` 路径访问；字段类型与示例的出入以上文「注意」块为准。

## 来源文档

- [妙读-基础操作类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ba-5d8a869c59e15d95.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-reading-basic-operation-class)
- [GetFileContentLength - 获取文件长度](../../raw/_short/api-aimiaobi-2023-08-01-getfilecontentlength-7895970d20b8a70d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getfilecontentlength)
- [GetDocInfo](../../raw/_short/api-aimiaobi-2023-08-01-getdocinfo-e63b147cceaff4cb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdocinfo)
- [ListDocs - 获取文档列表](../../raw/_short/api-aimiaobi-2023-08-01-listdocs-726e0c28b9af37d5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listdocs)
- [UploadBook - 书籍上传](../../raw/_short/api-aimiaobi-2023-08-01-uploadbook-70a69960e8a10bde.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-uploadbook)
- [UploadDoc - 文档上传](../../raw/_short/api-aimiaobi-2023-08-01-uploaddoc-65330797e2012078.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-uploaddoc)
- [DeleteDocs - 批量删除文档](../../raw/_short/api-aimiaobi-2023-08-01-deletedocs-cde7906f2c831321.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletedocs)


