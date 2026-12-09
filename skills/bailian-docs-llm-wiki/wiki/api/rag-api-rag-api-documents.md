# rag api rag api documents

文档管理 API 提供对知识库中文档的查询、删除及 Wiki 生成提交能力。开发者可通过这组接口获取文档列表与详情（含切片配置和 Wiki 状态）、批量删除文档，以及按状态或指定文档 ID 触发异步 Wiki 生成。所有接口共享统一的 Endpoint 与鉴权机制，基础地址为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com`。

## 接口总览

| 功能 | 方法 | 路径 | 参数风格 |
|------|------|------|----------|
| [查询文档列表](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-list-documents.md) | GET | `/api/v1/indices/rag/index/files` | snake_case |
| [查询文件详情列表](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-list-file-details.md) | POST | `/api/v1/indices/rag/list/index/file/details` | camelCase |
| [删除文档](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-delete-document.md) | POST | `/api/v1/indices/rag/index/delete_file` | snake_case |
| [按文档状态提交 Wiki 生成](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-wiki-submit.md) | POST | `/api/v1/indices/wiki/submit` | snake_case |
| [指定文档提交 Wiki 生成](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-wiki-submit-documents.md) | POST | `/api/v1/indices/wiki/documents/submit` | snake_case |

> **注意**：查询文件详情列表使用 camelCase 参数命名（`indexId`、`pageNumber`、`pageSize`），而其余接口均使用 snake_case（`index_id`、`page_number`）。混用会导致 `Index.InvalidParameter` 错误。

## 关键参数说明

### 查询文档列表

- `index_id`（必填）：知识库 ID，对应创建知识库时返回的 `pipelineId`。
- `page_number`：页码，从 1 开始，默认 1。
- `page_size`：每页条数，默认 10，最大 100。

返回字段包含 `doc_id`、`doc_name`、`status`（粗粒度处理状态）、`code`（细粒度状态码）、`wiki_status`（Wiki 生成状态）等。`wiki_status` 取值：`NONE`、`PENDING`、`PROCESSING`、`CANCELLING`、`READY`、`FAILED`。

### 查询文件详情列表

- `indexId`（必填）：知识库 ID。
- `pageNumber`：页码，默认 1。
- `pageSize`：每页条数，默认 10，**最大 10**。

额外返回切片配置：`chunkSize`、`overlapSize`、`separator`、`chunkMode`，以及 `meta_extract_info`（元数据抽取结果，类型为 object）。

> **注意**：查询文档列表的 `page_size` 最大为 100，而查询文件详情列表的 `pageSize` 最大仅为 10，两者上限不同。此外，`meta_extract_info` 在文档列表中为 array 类型，在文件详情中为 object 类型，解析时需区分处理。

### 删除文档

- `index_id`（必填）：知识库 ID。
- `doc_ids`（必填）：要删除的文档 ID 数组。

操作不可逆，会同时删除文档关联的所有切片。响应中 `data.deleted` 返回已删除的文档 ID 列表。

### Wiki 生成提交

**按状态提交**（整库）：
- `index_id`（必填）：知识库需已开启 Wiki。
- `doc_status`（可选）：`PENDING`（仅待提交）、`ALL`（含无需处理和失败的）、`FAILED`（仅重投失败）。生成中和已成功的文档自动跳过，重复提交安全。

**指定文档提交**：
- `index_id`（必填）。
- `doc_ids`（必填）：不能为空数组。

响应返回条数统计：`requested` = `submitted` + `skipped` + `failed`。即使全部文档提交失败，HTTP 仍返回 200 且 `success: true`——需检查 `data.failed` 判断实际结果。逐篇失败原因通过查询文档列表或文件详情的 `wiki_error_message` 字段获取。

## 使用方式

所有接口需在请求头携带 `Authorization: Bearer $BAILIAN_API_KEY`。典型调用流程：

1. 调用查询文档列表获取 `doc_id` 和处理状态。
2. 如需切片配置等详细信息，调用查询文件详情列表。
3. 对已完成导入的文档提交 Wiki 生成（按状态批量或指定 ID）。
4. 通过 Wiki 生成进度接口轮询异步结果。
5. 不再需要的文档通过删除接口清理。

```bash
# 示例：查询文档列表
curl -G "$BASE_URL/api/v1/indices/rag/index/files" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -d "index_id=your_index_id" \
  -d "page_number=1" \
  -d "page_size=20"
```

## 限制与注意事项

- **Wiki 前置条件**：知识库必须已开启 Wiki 功能，否则返回 `Index.WikiNotEnabled`。新建知识库可能尚未就绪，会返回 `Index.WikiPreconditionNotMet`，需稍后重试。
- **取消冲突**：若知识库正在执行 Wiki 取消操作，提交会返回 409 `Index.WikiCancelInProgress`，需等待取消完成。
- **删除不可逆**：删除文档会级联清除所有切片，无恢复手段。
- **异步语义**：Wiki 提交接口的 `success: true` 仅代表请求被受理，不代表生成完成。务必结合进度查询接口确认最终状态。
- **通用错误码**：所有接口共享 `400 Index.InvalidParameter`（参数无效）和 `401 InvalidApiKey`（鉴权失败）。完整错误码参见 Knowledge API 错误码文档。

## 来源文档

- [文档管理](../../raw/application-api-reference/rag-api/rag-api-documents.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-documents)
- [查询文档列表](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-list-documents.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-list-documents)
- [查询文件详情列表](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-list-file-details.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-list-file-details)
- [删除文档](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-delete-document.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-delete-document)
- [按文档状态提交 Wiki 生成](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-wiki-submit.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-submit)
- [指定文档提交 Wiki 生成](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-wiki-submit-documents.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-submit-documents)


