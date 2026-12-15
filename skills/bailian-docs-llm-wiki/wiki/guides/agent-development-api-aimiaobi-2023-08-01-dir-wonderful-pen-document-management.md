# agent development api aimiaobi 2023 08 01 dir wonderful pen document management

妙笔（AiMiaoBi）文档管理 API 提供了一套完整的接口，用于对 AI 生成的富文本或纯文本文档进行全生命周期管理。开发者可以通过这些接口实现文档的创建、查询、更新、删除以及异步导出为 Word 等格式的功能。该模块主要服务于需要持久化存储和二次处理 AI 创作内容的业务场景。

## 核心功能与接口概览

根据 [妙笔-文档管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-docume-9b9550c72af76955.md) 的定义，文档管理模块包含以下关键操作：

*   **CreateGeneratedContent**：保存新生成的文档内容，支持富文本和纯文本。
*   **GetGeneratedContent**：获取单个文档的详细信息及历史版本。
*   **ListGeneratedContents**：分页查询文档列表，支持按时间、标题、领域等多维度筛选。
*   **UpdateGeneratedContent**：更新已有文档的内容或元数据。
*   **DeleteGeneratedContent**：删除指定的文档记录。
*   **ExportGeneratedContent**：同步导出文档（具体行为视配置而定）。
*   **GenerateExportWordTask / FetchExportWordTask**：异步生成并获取 Word 格式导出任务的结果。

## 关键参数说明

所有接口均要求传入 `AgentKey`，这是业务空间的唯一标识，用于隔离不同租户的数据。以下是各接口的核心请求参数详解：

### 1. 文档创建与更新 (Create/Update)

在调用 [CreateGeneratedContent - 保存文档](../../raw/_short/api-aimiaobi-2023-08-01-creategeneratedcontent-7d826fa65c957a57.md) 时，必须提供 `Title`（标题）和 `Content`（富文本正文）。可选参数包括 `ContentText`（纯文本）、`Prompt`（最后一次生成的提示词）以及 `Keywords`（关键词数组）。

> **注意**：`TaskId` 在创建时通常无需填写，系统会自动生成。若需将多个文档关联到同一组对话上下文，可手动指定相同的 `TaskId`。更新文档时，通过 `Id` 定位目标文档，仅需传递需要修改的字段。

### 2. 文档查询与列表 (Get/List)

*   **单条查询**：[GetGeneratedContent - 获取文档](../../raw/_short/api-aimiaobi-2023-08-01-getgeneratedcontent-2b1bcf044ca9bcc2.md) 接口通过 `Id` 返回文档的完整信息，包括 `CreateTime`、`UpdateTime`、`Uuid`（溯源标识）以及审核忽略词 `IgnoreContentAuditWords`。
*   **列表查询**：[ListGeneratedContents - 获取文档列表](../../raw/_short/api-aimiaobi-2023-08-01-listgeneratedcontents-88d7de02c6ba070f.md) 支持丰富的过滤条件：
    *   `ContentDomain`：限定内容领域，如 `media`（传媒）、`government`（政务）、`office`（办公）、`market`（营销）等。
    *   `DataType`：筛选数据类型，支持 `plainText`、`richText`、`word`、`pdf` 等。
    *   `Query`：支持对标题和正文进行模糊搜索。
    *   分页参数：`Current`（页码）和 `Size`（每页条数，默认 10）。

### 3. 文档导出 (Export)

导出功能分为同步和异步两种模式：

*   **同步导出**：`ExportGeneratedContent` 接口直接返回导出结果（通常为文件 URL 或 Base64 数据，具体取决于后端配置），适用于小文件或即时下载场景。
*   **异步导出**：对于大文件或耗时较长的转换，推荐使用两步法：
    1.  调用 `GenerateExportWordTask` 提交任务，获取 `TaskId`。
    2.  轮询调用 `FetchExportWordTask` 获取任务状态和最终文件 URL。

## 使用方式与最佳实践

1.  **权限配置**：确保 RAM 用户或角色拥有对应的 Action 权限，例如 `aimiaobi:CreateGeneratedContent`、`aimiaobi:GetGeneratedContent` 等。所有接口均支持“全部资源”级别的授权。
2.  **富文本处理**：`Content` 字段建议存储 HTML 格式的富文本，以便在前端编辑器中还原样式；同时保留 `ContentText` 用于全文检索或纯文本展示。
3.  **异步任务轮询**：在使用 `FetchExportWordTask` 时，需检查返回的 `TaskStats` 字段。只有当状态为 `SUCCESSED` 时，`FileUrl` 才有效。常见状态包括 `PENDING`（待执行）、`RUNNING`（执行中）、`FAILED`（失败）等。
4.  **错误处理**：所有接口返回统一的 JSON 结构，包含 `Success`（布尔值）、`Code`（状态码字符串）和 `Message`（错误描述）。建议在客户端统一拦截非 `200` HTTP 状态码或 `Success=false` 的情况。

## 限制与注意事项

*   **文件链接时效性**：在 `ListGeneratedContents` 返回的 `FileAttr` 对象中，视频或临时文件的 `TmpUrl` 通常有有效期限制（如示例中提到的 1 小时过期），请勿长期缓存此类 URL。
*   **数据一致性**：更新文档时，若未传递 `Content` 字段，原内容保持不变。请确保在并发编辑场景下做好乐观锁或冲突检测机制。
*   **API 版本**：当前文档基于 `2023-08-01` 版本的 AiMiaoBi API。若发现接口行为与最新控制台不一致，请参考阿里云 OpenAPI Explorer 中的实时调试工具。

## 来源文档

- [妙笔-文档管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-docume-9b9550c72af76955.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-document-management)
- [GenerateExportWordTask](../../raw/_short/api-aimiaobi-2023-08-01-generateexportwordtask-4ded5df79af1a93e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-generateexportwordtask)
- [FetchExportWordTask - 获取导出文档任务结果](../../raw/_short/api-aimiaobi-2023-08-01-fetchexportwordtask-07e6992c68761aec.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-fetchexportwordtask)
- [CreateGeneratedContent - 保存文档](../../raw/_short/api-aimiaobi-2023-08-01-creategeneratedcontent-7d826fa65c957a57.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-creategeneratedcontent)
- [DeleteGeneratedContent - 删除文档](../../raw/_short/api-aimiaobi-2023-08-01-deletegeneratedcontent-34f0916fae2b2468.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletegeneratedcontent)
- [UpdateGeneratedContent - 更新文档](../../raw/_short/api-aimiaobi-2023-08-01-updategeneratedcontent-408a790e4f35aba5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-updategeneratedcontent)
- [GetGeneratedContent - 获取文档](../../raw/_short/api-aimiaobi-2023-08-01-getgeneratedcontent-2b1bcf044ca9bcc2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getgeneratedcontent)
- [ListGeneratedContents - 获取文档列表](../../raw/_short/api-aimiaobi-2023-08-01-listgeneratedcontents-88d7de02c6ba070f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listgeneratedcontents)
- [ExportGeneratedContent - 导出文档](../../raw/_short/api-aimiaobi-2023-08-01-exportgeneratedcontent-4f19c9aa87904422.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-exportgeneratedcontent)


