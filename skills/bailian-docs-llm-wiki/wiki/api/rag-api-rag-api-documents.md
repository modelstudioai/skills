# rag api rag api documents

百炼平台 RAG API 的文档管理模块提供了一套完整的接口，用于查询知识库中的文档列表与详情、删除指定文档，以及触发文档级 Wiki 生成任务。开发者可通过这些接口监控文档导入状态、配置切片参数，并异步提交 Wiki 构建请求以增强知识检索能力。

## 核心功能与接口概览

文档管理主要包含以下四类操作：
1. **查询文档列表**：获取文档的基本元数据及导入状态。
2. **查询文件详情**：获取更详细的切片配置（如大小、重叠度）及解析状态。
3. **删除文档**：从知识库中移除文档及其关联切片。
4. **提交 Wiki 生成**：支持按状态批量提交或指定特定文档提交 Wiki 构建任务。

所有接口均需完成 Endpoint 与鉴权配置，具体参见 [API 总览](../../raw/application-api-reference/rag-api/rag-api-overview.md) 和 [认证](../../raw/application-api-reference/rag-api/rag-api-authentication.md)。

## 关键参数与使用方式

### 1. 查询文档列表
该接口返回每篇文档的导入状态、文件大小及 Wiki 生成状态。

*   **Endpoint**: `GET /api/v1/indices/rag/index/files`
*   **关键参数**:
    *   `index_id` (必填): 知识库 ID。
    *   `page_number` / `page_size`: 分页参数，默认每页 10 条，最大 100 条。
*   **响应重点**: `wiki_status` 字段标识文档级 Wiki 生成状态（`NONE`, `PENDING`, `PROCESSING`, `READY`, `FAILED`）。若未开启 Wiki，恒为 `NONE`。详见 [查询文档列表](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-list-documents.md)。

### 2. 查询文件详情列表
相比列表接口，此接口提供更细粒度的切片配置信息。

*   **Endpoint**: `POST /api/v1/indices/rag/list/index/file/details`
*   **关键参数**:
    *   `indexId` (必填): 注意此处使用 camelCase 命名。
    *   `pageNumber` / `pageSize`: 分页参数，默认每页 10 条，最大 10 条。
*   **响应重点**: 包含 `chunkSize`（切片大小）、`overlapSize`（重叠大小）、`separator`（分隔符）等详细配置。详见 [查询文件详情列表](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-list-file-details.md)。

> **注意**：不同接口的参数命名风格不一致。**查询文件详情**和**删除文档**接口混用了 snake_case 和 camelCase。例如，查询详情使用 `indexId`，而删除文档使用 `index_id`。调用时请务必严格遵循各接口文档定义的参数名，否则可能报 `Index.InvalidParameter` 错误。

### 3. 删除文档
从知识库中永久删除文档及其所有切片。

*   **Endpoint**: `POST /api/v1/indices/rag/index/delete_file`
*   **关键参数**:
    *   `index_id` (必填): 知识库 ID。
    *   `doc_ids` (必填): 待删除文档 ID 数组。
*   **警告**: 此操作不可逆。详见 [删除文档](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-delete-document.md)。

### 4. 提交 Wiki 生成
Wiki 生成为异步任务，支持两种提交模式：

#### A. 按文档状态批量提交
适用于整库刷新或重试失败任务。
*   **Endpoint**: `POST /api/v1/indices/wiki/submit`
*   **关键参数**:
    *   `index_id` (必填): 知识库 ID。
    *   `doc_status` (可选): `PENDING`（仅待提交）、`ALL`（含无需处理、待提交、失败）、`FAILED`（仅重投失败）。
*   **特性**: 重复提交安全，已在生成中或成功的文档会被跳过。详见 [按文档状态提交 Wiki 生成](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-wiki-submit.md)。

#### B. 指定文档提交
适用于对特定文档进行精细化控制。
*   **Endpoint**: `POST /api/v1/indices/wiki/documents/submit`
*   **关键参数**:
    *   `index_id` (必填): 知识库 ID。
    *   `doc_ids` (必填): 文档 ID 数组，不能为空。
*   **响应统计**: 返回 `requested`（请求总数）、`submitted`（已提交）、`skipped`（跳过，如状态不符）、`failed`（提交失败）。即使部分文档失败，只要请求格式正确，HTTP 状态码仍为 200，需通过 `data` 字段判断实际结果。详见 [指定文档提交 Wiki 生成](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-wiki-submit-documents.md)。

## 限制与注意事项

1.  **Wiki 前置条件**：提交 Wiki 生成前，必须确保知识库已开启 Wiki 功能。若未开启，接口将返回 `Index.WikiNotEnabled` 错误。
2.  **并发与取消冲突**：若知识库正在执行 Wiki 取消操作，新的提交请求会返回 `Index.WikiCancelInProgress` (409)，需等待取消完成后重试。
3.  **状态一致性**：在查询接口中，`code` 字段提供细粒度状态（如 `PARSE_FAILED`），而 `status` 字段提供粗粒度状态。排查问题时建议优先参考 `code` 和 `message` 字段。
4.  **时间戳格式**：所有时间相关字段（如 `gmt_modified`, `wiki_status_updated_at`）均为毫秒级 Unix 时间戳。

## 来源文档

- [查询文档列表](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-list-documents.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-list-documents)
- [文档管理](../../raw/application-api-reference/rag-api/rag-api-documents.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-documents)
- [按文档状态提交 Wiki 生成](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-wiki-submit.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-submit)
- [查询文件详情列表](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-list-file-details.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-list-file-details)
- [删除文档](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-delete-document.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-delete-document)
- [指定文档提交 Wiki 生成](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-wiki-submit-documents.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-submit-documents)


