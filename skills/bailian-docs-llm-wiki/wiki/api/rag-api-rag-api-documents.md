# rag api rag api documents

本文档汇总了百炼平台 RAG API 中文档管理相关的核心接口，涵盖文档列表查询、文件详情获取、文档删除以及 Wiki 生成任务的提交。开发者可通过这些接口对知识库中的非结构化数据进行全生命周期管理，包括状态监控、元数据查看及异步任务触发。

## 1. 功能概览与使用场景

RAG 文档管理模块主要提供以下能力：
*   **状态监控**：查询文档的导入状态、解析进度及 Wiki 生成状态。
*   **配置查看**：获取文档的切片策略（大小、重叠度、分隔符）及元数据抽取结果。
*   **资源清理**：从知识库中永久删除指定文档及其关联切片。
*   **任务触发**：批量或按指定 ID 提交文档进行 Wiki 知识图谱生成。

所有接口均需完成 Endpoint 配置与鉴权，具体参见 [API 总览](../../raw/application-api-reference/rag-api/rag-api-overview.md) 和 [认证](../../raw/application-api-reference/rag-api/rag-api-authentication.md)。

## 2. 关键接口详解

### 2.1 查询文档列表
用于获取知识库中所有文档的基础信息，适合用于列表展示和状态轮询。

*   **接口地址**：`GET /api/v1/indices/rag/index/files`
*   **参考文档**：[查询文档列表](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-list-documents.md)
*   **核心参数**：
    *   `index_id` (必填): 知识库 ID。
    *   `page_number`, `page_size`: 分页参数，默认每页 10 条，最大 100 条。
*   **响应重点字段**：
    *   `status`: 粗粒度处理状态（如 `FINISH`, `PARSE_FAILED`）。
    *   `code`: 细粒度状态码，提供更具体的错误归类。
    *   `wiki_status`: 文档级 Wiki 生成状态（`NONE`, `PENDING`, `PROCESSING`, `READY`, `FAILED` 等）。

### 2.2 查询文件详情列表
用于获取文档的深层配置信息，特别是切片参数和元数据，适合调试检索效果或检查解析配置。

*   **接口地址**：`POST /api/v1/indices/rag/list/index/file/details`
*   **参考文档**：[查询文件详情列表](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-list-file-details.md)
*   **核心参数**：
    *   `indexId` (必填): 注意此处使用 camelCase 命名。
    *   `pageNumber`, `pageSize`: 分页参数，默认每页 10 条，**最大仅支持 10 条**。
*   **响应重点字段**：
    *   `chunkSize`, `overlapSize`, `separator`: 切片配置详情。
    *   `meta_extract_info`: 元数据抽取结果对象。
    *   `wiki_error_message`: 若 Wiki 生成失败，此处返回具体原因文案。

> **注意**：不同接口的参数命名风格不一致。“查询文件详情”和“删除文档”接口混用了 snake_case 和 camelCase，调用时务必严格参照各接口文档中的示例，避免因参数名错误导致 `Index.InvalidParameter`。

### 2.3 删除文档
从知识库中移除文档及其所有切片。**此操作不可逆**。

*   **接口地址**：`POST /api/v1/indices/rag/index/delete_file`
*   **参考文档**：[删除文档](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-delete-document.md)
*   **核心参数**：
    *   `index_id` (必填): 知识库 ID。
    *   `doc_ids` (必填): 待删除文档 ID 数组。
*   **常见陷阱**：服务端内部可能提示 `Required parameter(IndexId) missing`，但请求体中必须使用 `index_id`（snake_case），传 `indexId` 会报错。

### 2.4 提交 Wiki 生成
Wiki 生成为异步任务，支持两种提交模式：

#### A. 按状态批量提交
适用于整库刷新或重试失败任务。
*   **接口地址**：`POST /api/v1/indices/wiki/submit`
*   **参考文档**：[按文档状态提交 Wiki 生成](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-wiki-submit.md)
*   **核心参数**：
    *   `index_id`: 知识库 ID。
    *   `doc_status`: 筛选条件。`PENDING`（仅待提交）、`ALL`（含无需处理、待提交、失败）、`FAILED`（仅重投失败）。
*   **特性**：重复提交安全，已在生成中或成功的文档会被自动跳过。

#### B. 指定文档提交
适用于精准控制特定文档的生成。
*   **接口地址**：`POST /api/v1/indices/wiki/documents/submit`
*   **参考文档**：[指定文档提交 Wiki 生成](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-wiki-submit-documents.md)
*   **核心参数**：
    *   `index_id`: 知识库 ID。
    *   `doc_ids`: 文档 ID 数组，不能为空。
*   **响应统计**：返回 `requested`（请求总数）、`submitted`（已受理）、`skipped`（因状态不符被跳过）、`failed`（提交失败）。即使部分文档失败，HTTP 状态码仍为 200，需通过 `data` 字段判断实际结果。

## 3. 限制与注意事项

1.  **Wiki 前置条件**：调用任何 Wiki 提交接口前，必须确保知识库已开启 Wiki 功能。若未开启，将返回 `Index.WikiNotEnabled` 错误。
2.  **并发与取消冲突**：若知识库正在执行 Wiki 取消操作，新的提交请求将返回 `Index.WikiCancelInProgress` (409)，需等待取消完成后重试。
3.  **分页限制差异**：
    *   “查询文档列表”最大 `page_size` 为 100。
    *   “查询文件详情列表”最大 `page_size` 仅为 10。
4.  **状态同步延迟**：Wiki 生成是异步过程，提交接口返回 `accepted: true` 仅代表任务入队，不代表生成完成。请通过轮询“查询文档列表”中的 `wiki_status` 字段来跟踪进度。
5.  **错误排查**：遇到 `InvalidApiKey` 请检查 API Key 有效性；遇到 `Index.InvalidParameter` 请仔细核对参数命名风格（snake_case vs camelCase）及必填项。

## 来源文档

- [文档管理](../../raw/application-api-reference/rag-api/rag-api-documents.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-documents)
- [查询文档列表](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-list-documents.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-list-documents)
- [查询文件详情列表](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-list-file-details.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-list-file-details)
- [删除文档](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-delete-document.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-delete-document)
- [按文档状态提交 Wiki 生成](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-wiki-submit.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-submit)
- [指定文档提交 Wiki 生成](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-wiki-submit-documents.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-submit-documents)


