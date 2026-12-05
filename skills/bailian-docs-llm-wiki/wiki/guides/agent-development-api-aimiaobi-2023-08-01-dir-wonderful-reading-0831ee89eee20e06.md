# agent development api aimiaobi 2023 08 01 dir wonderful reading 0831ee89eee20e06

妙读（Wonderful Reading）是百炼平台 AiMiaoBi 服务下的文档智能阅读能力，提供文档上传、信息查询、列表管理、字数统计和批量删除等基础操作 API。开发者可通过这些接口完成文档的全生命周期管理，为后续的摘要生成、脑图构建、问答总结等高级功能提供数据基础。所有接口均属于 `AiMiaoBi/2023-08-01` 版本，通过阿里云 OpenAPI 调用。

## API 总览

[妙读-基础操作类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ba-5d8a869c59e15d95.md) 包含以下 6 个接口：

| 接口 | 功能 | RAM Action | 访问级别 |
|------|------|-----------|---------|
| UploadDoc | 文档上传（异步） | `aimiaobi:UploadDoc` | create |
| UploadBook | 书籍上传 | `aimiaobi:UploadBook` | create |
| GetDocInfo | 获取单个文档详情及处理状态 | `aimiaobi:GetDocInfo` | get |
| GetFileContentLength | 获取文件字数 | `aimiaobi:GetFileContentLength` | get |
| ListDocs | 分页获取文档列表 | `aimiaobi:ListDocs` | list |
| DeleteDocs | 批量删除文档 | `aimiaobi:DeleteDocs` | delete |

所有接口的资源类型均为"全部资源"，不支持资源级授权，无条件关键字和关联操作。

## 公共参数与返回结构

### 必填公共参数

所有接口均需传入 `WorkspaceId`（string），即百炼业务空间唯一标识，格式如 `llm-2setzb9x4ewsd`。

### 统一返回结构

```json
{
  "RequestId": "xxx",
  "Code": "successful",
  "HttpStatusCode": 200,
  "Message": "success",
  "Success": true,
  "Data": { ... }
}
```

- `Success`：布尔值，标识调用是否成功
- `Code`：内部错误码，成功时为 `"successful"`
- `Data`：各接口特有的业务数据

### 公共错误码

| HTTP 状态码 | 错误码 | 说明 |
|------------|--------|------|
| 403 | NoPermission | WorkspaceId 无效或无权限 |

## 核心接口详解

### UploadDoc — 文档上传

[UploadDoc - 文档上传](../../raw/_short/api-aimiaobi-2023-08-01-uploaddoc-65330797e2012078.md) 采用**异步处理**机制。调用后需轮询 `GetDocInfo` 检查文档状态，当 `Status = 1` 时方可进行摘要、脑图、问答等后续操作。

**请求参数：**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| WorkspaceId | string | 是 | 业务空间 ID |
| Docs | array\<object\> | 是 | 文档数组 |
| Docs[].DocName | string | 是 | 文档名称，如 `文档1.pdf` |
| Docs[].FileUrl | string | 是 | 文件 URL |
| Docs[].CategoryId | string | 否 | 目录 ID，默认 `default` |

**返回 Data：**
- `DocIds`（array\<string\>）：上传成功的文档 ID
- `ExistedIds`（array\<string\>）：因已存在而跳过的文档 ID

### UploadBook — 书籍上传

[UploadBook - 书籍上传](../../raw/_short/api-aimiaobi-2023-08-01-uploadbook-70a69960e8a10bde.md) 用于上传书籍类文档，参数结构与 UploadDoc 类似，但 `DocName` 和 `FileUrl` 均为**非必填**。

> **注意**：UploadDoc 中 `DocName` 和 `FileUrl` 为必填，而 UploadBook 中这两个字段标记为非必填。实际使用时建议始终提供这两个字段以确保上传成功。两个接口的具体适用场景差异（普通文档 vs 书籍）在原始文档中未详细说明，建议根据业务需求选择。

### GetDocInfo — 获取文档信息

[GetDocInfo](../../raw/_short/api-aimiaobi-2023-08-01-getdocinfo-e63b147cceaff4cb.md) 用于查询单个文档的详细信息和处理状态，是异步上传流程中的关键轮询接口。

**请求参数：**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| WorkspaceId | string | 是 | 业务空间 ID |
| DocId | string | 是 | 文档 ID |
| CategoryId | string | 否 | 目录 ID |

**返回 Data 关键字段：**

| 字段 | 类型 | 说明 |
|------|------|------|
| DocName | string | 文档名称 |
| DocType | string | 文档类型（如 pdf） |
| FileUrl | string | 文件地址 |
| Status | integer | 处理状态：`1` = 就绪，可执行后续操作；`0` = 处理中 |
| StatusMessage | string | 状态描述 |
| VideoContents | array\<string\> | 视频语音转写文本（如有） |
| PageInfo.Width / Height | integer | 页面尺寸信息 |

> **注意**：GetDocInfo 的示例返回中 `Status` 值为 `0`，但 `StatusMessage` 为"导入成功"，与接口说明中"Status=1 表示成功"的描述存在不一致。开发时应以 `Status = 1` 作为文档就绪的判断条件。

### GetFileContentLength — 获取文件字数

[GetFileContentLength - 获取文件长度](../../raw/_short/api-aimiaobi-2023-08-01-getfilecontentlength-7895970d20b8a70d.md) 返回文档的字数统计。

**请求参数：**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| WorkspaceId | string | 是 | 业务空间 ID |
| DocName | string | 否 | 文档名称 |
| FileUrl | string | 否 | 文件地址 |

**返回 Data：**
- `WordNum`（long）：文件字数，如 `1024`

### ListDocs — 获取文档列表

[ListDocs - 获取文档列表](../../raw/_short/api-aimiaobi-2023-08-01-listdocs-726e0c28b9af37d5.md) 支持分页和多条件筛选。

**请求参数：**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| WorkspaceId | string | 是 | 业务空间 ID |
| DocName | string | 否 | 按名称筛选 |
| DocType | string | 否 | 按类型筛选（如 pdf） |
| Statuses | array\<integer\> | 否 | 按状态筛选 |
| CategoryId | string | 否 | 按目录筛选 |
| Skip | integer | 否 | 跳过记录数（偏移分页） |
| MaxResults | integer | 否 | 每页最大条数 |
| NextToken | string | 否 | Token 分页标记 |

**返回结构：**
- `Data`（array\<object\>）：文档列表，每项含 `DocId`、`DocName`、`DocType`、`Status`、`StatusMessage`、`CategoryId`、`CreateTime`
- `TotalCount`（integer）：总记录数
- `NextToken`（string）：下一页标记
- `MaxResults`（integer）：当前页大小

该接口同时支持 `Skip` 偏移分页和 `NextToken` 游标分页两种方式。

### DeleteDocs — 批量删除文档

[DeleteDocs - 批量删除文档](../../raw/_short/api-aimiaobi-2023-08-01-deletedocs-cde7906f2c831321.md) 接受文档 ID 数组进行批量删除。

**请求参数：**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| WorkspaceId | string | 是 | 业务空间 ID |
| DocIds | array\<string\> | 是 | 待删除的文档 ID 列表 |

返回无 `Data` 字段，仅通过 `Success` 判断操作结果。

## 典型使用流程

```
1. UploadDoc / UploadBook  →  获取 DocIds
2. 轮询 GetDocInfo(DocId)  →  等待 Status == 1
3. 调用高级功能（摘要/脑图/问答等）
4. 可选：GetFileContentLength 获取字数
5. 可选：ListDocs 查看文档列表
6. 不再需要时：DeleteDocs 清理
```

## 限制与注意事项

- **异步处理**：文档上传后不会立即就绪，必须轮询 `GetDocInfo` 确认 `Status = 1` 后才能调用下游功能。建议设置合理的轮询间隔和超时上限。
- **重复上传**：UploadDoc / UploadBook 对已存在的文档会返回 `ExistedIds`，不会覆盖，需注意去重逻辑。
- **权限配置**：所有接口需在 RAM 策略中授予对应的 `aimiaobi:*` Action，且 WorkspaceId 必须正确，否则返回 403。
- **调试工具**：所有接口均可通过 [OpenAPI Explorer](https://api.aliyun.com/api/AiMiaoBi/2023-08-01/) 在线调试并自动生成 SDK 代码。

## 来源文档

- [妙读-基础操作类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ba-5d8a869c59e15d95.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-reading-basic-operation-class)
- [GetFileContentLength - 获取文件长度](../../raw/_short/api-aimiaobi-2023-08-01-getfilecontentlength-7895970d20b8a70d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getfilecontentlength)
- [GetDocInfo](../../raw/_short/api-aimiaobi-2023-08-01-getdocinfo-e63b147cceaff4cb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdocinfo)
- [ListDocs - 获取文档列表](../../raw/_short/api-aimiaobi-2023-08-01-listdocs-726e0c28b9af37d5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listdocs)
- [UploadBook - 书籍上传](../../raw/_short/api-aimiaobi-2023-08-01-uploadbook-70a69960e8a10bde.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-uploadbook)
- [UploadDoc - 文档上传](../../raw/_short/api-aimiaobi-2023-08-01-uploaddoc-65330797e2012078.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-uploaddoc)
- [DeleteDocs - 批量删除文档](../../raw/_short/api-aimiaobi-2023-08-01-deletedocs-cde7906f2c831321.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletedocs)


