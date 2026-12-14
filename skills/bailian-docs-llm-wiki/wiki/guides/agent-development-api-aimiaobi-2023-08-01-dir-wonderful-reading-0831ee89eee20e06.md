# agent development api aimiaobi 2023 08 01 dir wonderful reading 0831ee89eee20e06

本文档汇总了阿里云百炼平台“妙读”（AiMiaoBi）Agent 开发中关于文档基础操作的核心 API。主要涵盖文档的上传、查询、删除以及元数据获取等功能，旨在帮助开发者构建基于私有知识库的智能问答或内容生成应用。所有接口均归属于 `aimiaobi` 命名空间，需配合有效的 Workspace ID 进行调用。

## 核心功能与接口概览

妙读的基础操作类 API 提供了对文档全生命周期的管理能力，具体包括以下六个核心接口：

| 接口名称 | 功能描述 | RAM Action |
| :--- | :--- | :--- |
| **UploadDoc** | 异步上传单个或批量文档至指定目录 | `aimiaobi:UploadDoc` |
| **UploadBook** | 上传书籍类文档（支持批量） | `aimiaobi:UploadBook` |
| **GetDocInfo** | 获取文档详细信息及处理状态 | `aimiaobi:GetDocInfo` |
| **ListDocs** | 分页获取文档列表，支持按状态/类型筛选 | `aimiaobi:ListDocs` |
| **DeleteDocs** | 批量删除指定 ID 的文档 | `aimiaobi:DeleteDocs` |
| **GetFileContentLength** | 获取文件字数统计 | `aimiaobi:GetFileContentLength` |

详细接口定义可参考 [妙读-基础操作类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ba-5d8a869c59e15d95.md)。

## 关键参数说明

### 通用必填参数
所有接口均需传入 `WorkspaceId`，这是阿里云百炼业务空间的唯一标识。若权限不足或 ID 错误，通常会返回 `403 NoPermission` 错误。

### UploadDoc / UploadBook 参数差异
*   **UploadDoc**: 用于常规文档上传。`DocName` 和 `FileUrl` 为**必填**项。该接口采用**异步调用**机制，上传后需轮询检查状态。
*   **UploadBook**: 用于书籍上传。`DocName` 和 `FileUrl` 为**非必填**项（但在实际使用中建议提供以确保正确解析）。同样支持批量操作，通过 `Docs` 数组传递多个文档对象。

> **注意**：根据 [UploadDoc - 文档上传](../../raw/_short/api-aimiaobi-2023-08-01-uploaddoc-65330797e2012078.md) 的接口说明，文档上传是异步过程。调用成功后，必须使用 `GetDocInfo` 接口循环检查文档状态。**只有当 `Status` 字段值为 `1` 时**，才表示文档导入成功，此时方可进行后续的摘要生成、脑图绘制或问答检索等操作。若状态为 `0` 或其他值，请继续等待或排查错误。

### ListDocs 分页参数
*   `Skip`: 跳过记录数（传统分页方式）。
*   `NextToken`: 下一页令牌（推荐的分页方式，性能更优）。
*   `MaxResults`: 单次返回最大结果数。
*   `Statuses`: 可按文档状态过滤列表。

## 典型使用流程

1.  **上传文档**：调用 `UploadDoc` 或 `UploadBook`，传入文件 URL 和名称。
2.  **轮询状态**：获取返回的 `DocIds`，调用 `GetDocInfo` 查询每个文档的状态。
    *   参考 [GetDocInfo](../../raw/_short/api-aimiaobi-2023-08-01-getdocinfo-e63b147cceaff4cb.md) 的返回结构，关注 `Data.Status` 字段。
3.  **执行后续任务**：确认状态为 `1` (Success) 后，即可调用其他高级 API（如生成摘要、问答等）使用该 `DocId`。
4.  **管理文档**：使用 `ListDocs` 查看现有文档，使用 `DeleteDocs` 清理不再需要的资源。

## 限制与注意事项

*   **权限配置**：确保 RAM 用户或角色已授予对应的 `aimiaobi:*` 权限。所有接口的授权级别均为“全部资源”，不支持资源级细粒度授权。
*   **文件来源**：`FileUrl` 必须是公网可访问的地址，或者符合阿里云内部存储规范的可访问链接。
*   **重复上传**：若文档已存在，`UploadDoc` 和 `UploadBook` 会在返回结果的 `ExistedIds` 字段中列出冲突的文档 ID，而不会覆盖原有文档。
*   **视频内容提取**：`GetDocInfo` 返回结构中可能包含 `VideoContents` 数组，表明系统支持从视频文件中提取语音文本，但这取决于上传文件的类型和处理能力。

> **注意**：不同文档间对于 `Status` 值的描述可能存在细微差异。在 [GetDocInfo](../../raw/_short/api-aimiaobi-2023-08-01-getdocinfo-e63b147cceaff4cb.md) 中明确说明“当状态为 1 时表示获取文档成功”，而在示例 JSON 中却展示了 `"Status": 0` 且 `StatusMessage` 为 "导入成功" 的情况。建议开发者以接口文档中的文字说明为准（即 Status=1 为就绪），并在实际调试中结合 `StatusMessage` 进行双重校验，以防因版本迭代导致的字段含义变更。

## 来源文档

- [妙读-基础操作类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ba-5d8a869c59e15d95.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-reading-basic-operation-class)
- [GetDocInfo](../../raw/_short/api-aimiaobi-2023-08-01-getdocinfo-e63b147cceaff4cb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdocinfo)
- [GetFileContentLength - 获取文件长度](../../raw/_short/api-aimiaobi-2023-08-01-getfilecontentlength-7895970d20b8a70d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getfilecontentlength)
- [UploadBook - 书籍上传](../../raw/_short/api-aimiaobi-2023-08-01-uploadbook-70a69960e8a10bde.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-uploadbook)
- [UploadDoc - 文档上传](../../raw/_short/api-aimiaobi-2023-08-01-uploaddoc-65330797e2012078.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-uploaddoc)
- [DeleteDocs - 批量删除文档](../../raw/_short/api-aimiaobi-2023-08-01-deletedocs-cde7906f2c831321.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletedocs)
- [ListDocs - 获取文档列表](../../raw/_short/api-aimiaobi-2023-08-01-listdocs-726e0c28b9af37d5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listdocs)


