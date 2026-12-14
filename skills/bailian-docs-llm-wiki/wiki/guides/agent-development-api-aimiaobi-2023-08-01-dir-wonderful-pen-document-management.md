# agent development api aimiaobi 2023 08 01 dir wonderful pen document management

本文档汇总了阿里云百炼平台“妙笔”（AiMiaoBi）产品中关于文档管理的 API 接口。这些接口支持对 AI 生成的富文本或纯文本文档进行全生命周期管理，包括创建、查询、更新、删除以及导出为 Word 格式等操作。开发者可通过这些 API 将妙笔的创作能力集成到自有业务系统中，实现内容的持久化存储与分发。

## 核心功能概览

妙笔文档管理模块主要提供两类能力：一是针对生成内容（Generated Content）的 CRUD 操作，二是针对文档导出的异步任务处理。所有接口均基于 `POST` 请求方式调用，并需要传入业务空间唯一标识 `AgentKey`。

根据 [妙笔-文档管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-docume-9b9550c72af76955.md) 目录索引，具体包含以下接口：
*   **文档增删改查**：`CreateGeneratedContent`、`UpdateGeneratedContent`、`DeleteGeneratedContent`、`GetGeneratedContent`、`ListGeneratedContents`。
*   **文档导出**：`ExportGeneratedContent`（同步导出）、`GenerateExportWordTask`（异步生成任务）、`FetchExportWordTask`（获取异步任务结果）。

## 关键参数说明

### 通用必填参数
所有接口均需携带 `AgentKey`，用于标识具体的业务空间。若未正确配置 RAM 权限策略中的 `Action`（如 `aimiaobi:CreateGeneratedContent`），调用将失败。

### 文档内容相关参数
在保存或更新文档时，需注意区分富文本与纯文本字段：
*   `Content` (string): 正文内容，通常为 HTML 格式的富文本。
*   `ContentText` (string): 正文内容，纯文本格式。
*   `Title` (string): 文档标题。
*   `Prompt` (string): 最后一次生成该文档所使用的提示词，便于后续追溯。
*   `Keywords` (array/string): 关键词列表，部分接口返回中同时存在 `KeywordList` (array) 和 `Keywords` (string JSON)，建议优先使用结构化数组。

> **注意**：在 [CreateGeneratedContent - 保存文档](../../raw/_short/api-aimiaobi-2023-08-01-creategeneratedcontent-7d826fa65c957a57.md) 中，`TaskId` 为必填项，但描述指出“默认无需填写，系统将自动生成”。实际开发中建议显式传入以关联对话上下文，或在留空时依赖系统行为。此外，`ContentDomain` 枚举值在不同文档中略有差异，[ListGeneratedContents - 获取文档列表](../../raw/_short/api-aimiaobi-2023-08-01-listgeneratedcontents-88d7de02c6ba070f.md) 明确列出了 `media`, `government`, `office`, `market`, `custom`, `commentGenerate` 六种领域，请以列表接口的定义为准。

### 导出任务相关参数
导出 Word 文档采用异步模式，需分两步执行：
1.  调用 `GenerateExportWordTask`，传入 `GeneratedContentId`，获取 `TaskId`。
2.  轮询调用 `FetchExportWordTask`，传入 `TaskId`，直到状态变为 `SUCCESSED` 并获取 `FileUrl`。

## 使用方式与流程

### 1. 保存新生成的文档
当用户在妙笔界面完成创作后，前端应调用 `CreateGeneratedContent` 接口将内容持久化。
*   **输入**：`AgentKey`, `Title`, `Content` (富文本), `ContentText` (纯文本), `TaskId`。
*   **输出**：返回 `Data` 字段为新建文档的唯一 ID (`long` 类型)。

### 2. 查询与管理文档
*   **单条查询**：使用 `GetGeneratedContent`，传入文档 `Id`，可获取完整的元数据及内容。
*   **列表查询**：使用 `ListGeneratedContents`，支持按 `StartTime`、`EndTime`、`Title`、`Query`（模糊搜索）以及 `ContentDomain` 进行筛选。分页参数为 `Current` 和 `Size`。
*   **更新文档**：使用 `UpdateGeneratedContent`，必须传入 `Id`，其他字段可选。仅传入的字段会被更新。
*   **删除文档**：使用 `DeleteGeneratedContent`，传入 `Id` 即可永久删除记录。

### 3. 导出为 Word 文件
对于需要下载 `.docx` 文件的场景，推荐使用异步导出流程以避免超时：
1.  **发起任务**：调用 `GenerateExportWordTask`，参数为 `AgentKey` 和 `GeneratedContentId`。响应中包含 `TaskId`。
2.  **轮询结果**：调用 `FetchExportWordTask`，参数为 `AgentKey` 和上一步获得的 `TaskId`。
    *   检查返回的 `TaskStats` 字段。
    *   状态流转：`PENDING` -> `RUNNING` -> `SUCCESSED` / `FAILED`。
    *   成功时，从 `Data.FileUrl` 获取临时下载地址。

> **注意**：`FetchExportWordTask` 返回的 `FileUrl` 是临时链接，通常有过期时间（参考类似 OSS 签名 URL 机制，建议在获取后立即触发下载）。另外，虽然存在同步接口 `ExportGeneratedContent`，但其返回的 `Data` 仅为字符串且示例中未明确是否为直接下载链接，鉴于官方文档重点描述了异步任务流，建议生产环境优先使用 `GenerateExportWordTask` + `FetchExportWordTask` 组合以确保稳定性。

## 限制与注意事项

1.  **权限控制**：所有 API 调用前需在 RAM 控制台授予对应的 Action 权限。例如，调用 `DeleteGeneratedContent` 需要 `aimiaobi:DeleteGeneratedContent` 权限。
2.  **数据一致性**：`Content` 和 `ContentText` 应保持逻辑一致。若仅更新其中一个，另一个可能不会自动同步，建议在更新时同时传入两者。
3.  **错误码处理**：常见错误码包括 `NoData`（无数据）、`DataNotExists`（数据不存在，如删除不存在的 ID）、`success`（成功）。务必检查 HTTP 状态码和响应体中的 `Success` 布尔值双重确认。
4.  **富文本安全**：由于 `Content` 字段接受 HTML 格式，后端存储和前端渲染时需做好 XSS 过滤，防止恶意脚本注入。
5.  **API 版本**：当前文档基于 `2023-08-01` 版本 API。若遇到接口变更，请参考阿里云 OpenAPI Explorer 的最新调试信息。

## 来源文档

- [妙笔-文档管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-docume-9b9550c72af76955.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-document-management)
- [GenerateExportWordTask](../../raw/_short/api-aimiaobi-2023-08-01-generateexportwordtask-4ded5df79af1a93e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-generateexportwordtask)
- [CreateGeneratedContent - 保存文档](../../raw/_short/api-aimiaobi-2023-08-01-creategeneratedcontent-7d826fa65c957a57.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-creategeneratedcontent)
- [FetchExportWordTask - 获取导出文档任务结果](../../raw/_short/api-aimiaobi-2023-08-01-fetchexportwordtask-07e6992c68761aec.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-fetchexportwordtask)
- [DeleteGeneratedContent - 删除文档](../../raw/_short/api-aimiaobi-2023-08-01-deletegeneratedcontent-34f0916fae2b2468.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletegeneratedcontent)
- [UpdateGeneratedContent - 更新文档](../../raw/_short/api-aimiaobi-2023-08-01-updategeneratedcontent-408a790e4f35aba5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-updategeneratedcontent)
- [GetGeneratedContent - 获取文档](../../raw/_short/api-aimiaobi-2023-08-01-getgeneratedcontent-2b1bcf044ca9bcc2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getgeneratedcontent)
- [ListGeneratedContents - 获取文档列表](../../raw/_short/api-aimiaobi-2023-08-01-listgeneratedcontents-88d7de02c6ba070f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listgeneratedcontents)
- [ExportGeneratedContent - 导出文档](../../raw/_short/api-aimiaobi-2023-08-01-exportgeneratedcontent-4f19c9aa87904422.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-exportgeneratedcontent)


