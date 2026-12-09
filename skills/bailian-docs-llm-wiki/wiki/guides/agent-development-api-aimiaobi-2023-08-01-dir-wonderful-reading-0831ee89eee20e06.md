# agent development api aimiaobi 2023 08 01 dir wonderful reading 0831ee89eee20e06

妙读（AiMiaoBi）基础操作类 API 提供文档和书籍的上传、查询、删除等生命周期管理能力，属于百炼平台全妙解决方案产品的智能阅读模块。开发者通过这些接口完成文档导入后，可进一步调用摘要生成、脑图生成、问答总结、关键词抽取等高级功能。所有接口均基于阿里云 OpenAPI 体系，支持 RAM 授权和 SDK 调用。

## 接口总览

根据 [妙读-基础操作类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ba-5d8a869c59e15d95.md)，该目录包含以下 6 个接口：

| 接口 | 功能 | 访问级别 |
|------|------|----------|
| UploadDoc | 文档上传（异步） | create |
| UploadBook | 书籍上传 | create |
| GetDocInfo | 获取单个文档详情及处理状态 | get |
| GetFileContentLength | 获取文件字数 | get |
| ListDocs | 分页获取文档列表 | list |
| DeleteDocs | 批量删除文档 | delete |

## 核心工作流程

### 1. 上传文档

调用 [UploadDoc - 文档上传](../../raw/_short/api-aimiaobi-2023-08-01-uploaddoc-65330797e2012078.md) 提交文档。该接口为**异步调用**，返回成功后文档尚未就绪。

**请求参数：**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| WorkspaceId | string | 是 | 百炼业务空间 ID |
| Docs | array\<object\> | 是 | 文档数组 |
| Docs[].DocName | string | 是 | 文档名称，如 `文档1.pdf` |
| Docs[].FileUrl | string | 是 | 文件的可访问 URL |
| Docs[].CategoryId | string | 否 | 目录 ID，默认 `default` |

**返回关键字段：**
- `Data.DocIds`：上传成功的文档 ID 数组
- `Data.ExistedIds`：因已存在而跳过的文档 ID 数组

### 2. 轮询文档状态

上传后需循环调用 [GetDocInfo](../../raw/_short/api-aimiaobi-2023-08-01-getdocinfo-e63b147cceaff4cb.md) 检查 `Status` 字段：

- **Status = 1**：文档处理完成，可进行摘要、脑图等后续操作
- **Status = 0**：文档仍在处理中

> **注意**：GetDocInfo 文档描述中称"状态为 1 时表示获取文档成功"，但示例 JSON 中 Status 值为 0 且 StatusMessage 为"导入成功"，存在矛盾。建议以实际返回值为准，结合 StatusMessage 判断。

**GetDocInfo 请求参数：**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| WorkspaceId | string | 是 | 业务空间 ID |
| DocId | string | 是 | 文档 ID |
| CategoryId | string | 否 | 目录 ID |

**返回数据结构包含：** DocName、DocType、FileUrl、Status、StatusMessage、VideoContents（视频语音文本）、PageInfo（页面宽高）。

### 3. 获取文件字数

调用 [GetFileContentLength - 获取文件长度](../../raw/_short/api-aimiaobi-2023-08-01-getfilecontentlength-7895970d20b8a70d.md) 可在上传前预估文档规模。

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| WorkspaceId | string | 是 | 业务空间 ID |
| DocName | string | 否 | 文档名称 |
| FileUrl | string | 否 | 文件地址 |

返回 `Data.WordNum`（long 类型）表示文件字数。

### 4. 查询文档列表

[ListDocs - 获取文档列表](../../raw/_short/api-aimiaobi-2023-08-01-listdocs-726e0c28b9af37d5.md) 支持分页和条件过滤：

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| WorkspaceId | string | 是 | 业务空间 ID |
| DocName | string | 否 | 按名称过滤 |
| DocType | string | 否 | 按类型过滤（如 pdf） |
| Statuses | array\<integer\> | 否 | 按状态过滤 |
| CategoryId | string | 否 | 按目录过滤 |
| Skip | integer | 否 | 跳过记录数 |
| MaxResults | integer | 否 | 每页最大条数 |
| NextToken | string | 否 | 翻页 token |

返回包含 `TotalCount`、`NextToken` 用于分页遍历。

### 5. 批量删除

[DeleteDocs - 批量删除文档](../../raw/_short/api-aimiaobi-2023-08-01-deletedocs-cde7906f2c831321.md) 接受 `DocIds`（string 数组），一次删除多个文档。

## UploadDoc 与 UploadBook 的区别

| 对比项 | UploadDoc | UploadBook |
|--------|-----------|------------|
| DocName / FileUrl 必填性 | 均为必填 | 均为选填 |
| ExistedIds 含义 | 已存在无法上传的文档 | 错误文档 ID |
| 适用场景 | 普通文档（PDF 等） | 书籍类长文档 |

> **注意**：UploadBook 的 DocName 和 FileUrl 标记为非必填，但不传这两个字段时接口行为未明确说明，建议始终传入以确保正常上传。

## 公共约定

### 鉴权

所有接口的 RAM Action 格式为 `aimiaobi:<接口名>`，资源类型为全部资源（`*`），不支持资源级授权。典型权限策略示例：

```json
{
  "Effect": "Allow",
  "Action": "aimiaobi:*",
  "Resource": "*"
}
```

### 统一错误码

| HTTP 状态码 | 错误码 | 说明 |
|-------------|--------|------|
| 403 | NoPermission | WorkspaceId 无效或无权限 |

更多错误码参见 [错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)。

### 调试方式

所有接口均可在 [OpenAPI Explorer](https://api.aliyun.com/api/AiMiaoBi/2023-08-01/) 中在线调试，自动生成 SDK 代码示例，无需手动计算签名。

## 限制与注意事项

1. **异步处理**：UploadDoc 为异步接口，必须轮询 GetDocInfo 确认 Status=1 后才能调用下游能力（摘要、脑图、问答等）。
2. **WorkspaceId 必传**：所有接口均需有效的业务空间 ID，否则返回 403。
3. **重复上传**：相同文档重复上传时不会报错，而是通过 `ExistedIds` 返回已存在的文档 ID。
4. **分页机制**：ListDocs 同时支持 Skip/MaxResults 偏移分页和 NextToken 游标分页，建议优先使用 NextToken 方式以保证一致性。

## 来源文档

- [妙读-基础操作类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ba-5d8a869c59e15d95.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-reading-basic-operation-class)
- [GetFileContentLength - 获取文件长度](../../raw/_short/api-aimiaobi-2023-08-01-getfilecontentlength-7895970d20b8a70d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getfilecontentlength)
- [GetDocInfo](../../raw/_short/api-aimiaobi-2023-08-01-getdocinfo-e63b147cceaff4cb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdocinfo)
- [UploadDoc - 文档上传](../../raw/_short/api-aimiaobi-2023-08-01-uploaddoc-65330797e2012078.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-uploaddoc)
- [UploadBook - 书籍上传](../../raw/_short/api-aimiaobi-2023-08-01-uploadbook-70a69960e8a10bde.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-uploadbook)
- [ListDocs - 获取文档列表](../../raw/_short/api-aimiaobi-2023-08-01-listdocs-726e0c28b9af37d5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listdocs)
- [DeleteDocs - 批量删除文档](../../raw/_short/api-aimiaobi-2023-08-01-deletedocs-cde7906f2c831321.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletedocs)


