# agent development api aimiaobi 2023 08 01 dir wonderful reading 0831ee89eee20e06

本文档汇总了阿里云百炼平台“妙读”（AiMiaoBi）Agent 开发中基础操作类的 API 接口，涵盖文档与书籍的上传、查询、删除及元数据获取等功能。开发者可通过这些接口管理业务空间内的知识库资源，为后续的摘要生成、脑图构建及问答检索提供数据基础。所有接口均基于 `aimiaobi` 命名空间，需配合有效的 `WorkspaceId` 进行调用。

## 核心功能概览

妙读基础操作类主要包含以下六个核心接口，支持对 PDF 等格式文档的全生命周期管理：

| 接口名称 | 功能描述 | RAM Action |
| :--- | :--- | :--- |
| **UploadDoc** | 异步上传单个或批量文档 | `aimiaobi:UploadDoc` |
| **UploadBook** | 上传书籍文件 | `aimiaobi:UploadBook` |
| **GetDocInfo** | 获取文档详细信息及处理状态 | `aimiaobi:GetDocInfo` |
| **ListDocs** | 分页获取文档列表 | `aimiaobi:ListDocs` |
| **DeleteDocs** | 批量删除指定 ID 的文档 | `aimiaobi:DeleteDocs` |
| **GetFileContentLength** | 获取文件字数/长度 | `aimiaobi:GetFileContentLength` |

详细接口定义可参考 [妙读-基础操作类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ba-5d8a869c59e15d95.md)。

## 关键参数说明

### 通用必填参数
*   **WorkspaceId** (string): 阿里云百炼业务空间的唯一标识。所有接口均需传入此参数以定位资源所属空间。若权限不足或 ID 错误，通常会返回 `403 NoPermission` 错误。

### 文档标识参数
*   **DocId** (string): 文档的唯一 ID，通常在上传成功后由系统返回，用于后续的状态查询或删除操作。
*   **CategoryId** (string): 文档所在的目录 ID，默认为 `default`。可用于分类管理文档。

### 文件内容参数
*   **FileUrl** (string): 文件的公网访问 URL。在上传接口中，需提供可被服务端访问的文件地址。
*   **DocName** (string): 文档名称，部分接口（如 `GetFileContentLength`）支持通过名称而非 ID 查询。

## 使用方式与工作流

### 1. 文档上传流程
文档上传采用**异步机制**。调用 [UploadDoc - 文档上传](../../raw/_short/api-aimiaobi-2023-08-01-uploaddoc-65330797e2012078.md) 后，接口会立即返回 `DocIds`，但此时文档尚未完成解析。

> **注意**：根据 [UploadDoc - 文档上传](../../raw/_short/api-aimiaobi-2023-08-01-uploaddoc-65330797e2012078.md) 的接口说明，上传后必须轮询检查文档状态。只有当状态变为成功（通常为 `Status=1` 或特定成功码）时，才能执行摘要生成、脑图绘制等高级操作。

### 2. 状态查询与轮询
使用 [GetDocInfo](../../raw/_short/api-aimiaobi-2023-08-01-getdocinfo-e63b147cceaff4cb.md) 接口传入 `DocId` 和 `WorkspaceId` 来获取文档当前状态。
*   **Status**: 整数类型。示例中显示 `1` 表示获取文档成功，可进行后续操作；`0` 或其他值可能表示处理中或失败。
*   **VideoContents**: 若上传的是视频文件，该字段将返回语音转文本的内容数组。

### 3. 列表管理与清理
*   **分页查询**: 调用 `ListDocs` 时，建议使用 `Skip` 和 `MaxResults` 或 `NextToken` 进行分页，避免一次性拉取过多数据导致超时。
*   **批量删除**: 确认不再需要的文档可通过 `DeleteDocs` 接口传入 `DocIds` 数组进行批量移除，释放存储空间。

## 限制与注意事项

1.  **权限配置**: 所有接口均需在 RAM 策略中授予对应的 `Action` 权限（如 `aimiaobi:GetDocInfo`）。若遇到 `403 Forbidden`，请优先检查 `WorkspaceId` 是否正确以及 RAM 用户是否具备相应权限。
2.  **文件格式**: 虽然文档未明确列出所有支持格式，但从示例看主要支持 PDF 及常见文档格式。视频文件会被自动提取音频文本。
3.  **URL 有效性**: 上传时提供的 `FileUrl` 必须是公网可访问且无鉴权限制的链接，否则服务端无法下载文件。
4.  **幂等性**: `UploadDoc` 和 `UploadBook` 接口若重复上传相同文件，可能会在返回结果的 `ExistedIds` 字段中提示已存在的文档 ID，具体行为取决于后端去重逻辑。

## 来源文档

- [GetDocInfo](../../raw/_short/api-aimiaobi-2023-08-01-getdocinfo-e63b147cceaff4cb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdocinfo)
- [妙读-基础操作类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ba-5d8a869c59e15d95.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-reading-basic-operation-class)
- [GetFileContentLength - 获取文件长度](../../raw/_short/api-aimiaobi-2023-08-01-getfilecontentlength-7895970d20b8a70d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getfilecontentlength)
- [UploadBook - 书籍上传](../../raw/_short/api-aimiaobi-2023-08-01-uploadbook-70a69960e8a10bde.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-uploadbook)
- [ListDocs - 获取文档列表](../../raw/_short/api-aimiaobi-2023-08-01-listdocs-726e0c28b9af37d5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listdocs)
- [UploadDoc - 文档上传](../../raw/_short/api-aimiaobi-2023-08-01-uploaddoc-65330797e2012078.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-uploaddoc)
- [DeleteDocs - 批量删除文档](../../raw/_short/api-aimiaobi-2023-08-01-deletedocs-cde7906f2c831321.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletedocs)


