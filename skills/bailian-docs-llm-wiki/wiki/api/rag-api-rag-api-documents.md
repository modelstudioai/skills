# rag api rag api documents

文档管理 API 提供对知识库中文档的查询、删除及 Wiki 生成提交能力。开发者可通过这组接口获取文档列表与详情（含切片配置和 Wiki 状态）、批量删除文档，以及按状态或指定文档 ID 触发 Wiki 异步生成。所有接口共享统一的 Endpoint 与鉴权机制。

## 接口总览

| 功能 | 方法 | 路径 | 参数风格 |
|------|------|------|----------|
| [查询文档列表](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-list-documents.md) | GET | `/api/v1/indices/rag/index/files` | snake_case |
| [查询文件详情列表](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-list-file-details.md) | POST | `/api/v1/indices/rag/list/index/file/details` | camelCase |
| [删除文档](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-delete-document.md) | POST | `/api/v1/indices/rag/index/delete_file` | snake_case |
| [按文档状态提交 Wiki 生成](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-wiki-submit.md) | POST | `/api/v1/indices/wiki/submit` | snake_case |
| [指定文档提交 Wiki 生成](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-wiki-submit-documents.md) | POST | `/api/v1/indices/wiki/documents/submit` | snake_case |

> **注意**：各接口的参数命名风格不统一。查询文件详情使用 camelCase（`indexId`、`pageNumber`），其余接口使用 snake_case（`index_id`、`page_number`）。混用会导致 `Index.InvalidParameter` 错误。

## 前提条件

- 已完成 Endpoint 与鉴权配置（API Key + Bearer Token）。
- `BASE_URL` 格式为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com`。
- Wiki 相关接口要求知识库已开启 Wiki 功能（创建时开启或通过更新知识库接口开启）。

## 关键参数说明

### 查询文档列表

| 参数 | 必填 | 类型 | 说明 |
|------|------|------|------|
| `index_id` | 是 | string | 知识库 ID（即创建知识库返回的 `pipelineId`） |
| `page_number` | 否 | integer | 页码，从 1 开始，默认 1 |
| `page_size` | 否 | integer | 每页条数，默认 10，最大 100 |

响应中每篇文档包含 `doc_id`、`doc_name`、`status`（粗粒度处理状态）、`code`（细粒度状态码）、`wiki_status`（Wiki 生成状态）等字段。

### 查询文件详情列表

| 参数 | 必填 | 类型 | 说明 |
|------|------|------|------|
| `indexId` | 是 | string | 知识库 ID |
| `pageNumber` | 否 | integer | 页码，默认 1 |
| `pageSize` | 否 | integer | 每页条数，默认 10，最大 10 |

额外返回切片配置：`chunkSize`、`overlapSize`、`separator`、`chunkMode`，以及 `meta_extract_info`（元数据抽取结果）。

### 删除文档

| 参数 | 必填 | 类型 | 说明 |
|------|------|------|------|
| `index_id` | 是 | string | 知识库 ID |
| `doc_ids` | 是 | array\<string\> | 要删除的文档 ID 列表 |

操作不可逆，会同时删除文档关联的所有切片。

### 按文档状态提交 Wiki 生成

| 参数 | 必填 | 类型 | 说明 |
|------|------|------|------|
| `index_id` | 是 | string | 知识库 ID |
| `doc_status` | 否 | string | 筛选范围：`PENDING`（待提交）、`FAILED`（重投失败）、`ALL`（全部可提交） |

重复提交安全——已在生成中或已成功的文档会被跳过。返回 `data.accepted: true` 仅表示受理，生成异步进行。

### 指定文档提交 Wiki 生成

| 参数 | 必填 | 类型 | 说明 |
|------|------|------|------|
| `index_id` | 是 | string | 知识库 ID |
| `doc_ids` | 是 | array\<string\> | 文档 ID 列表，不能为空数组 |

响应返回条数统计：`requested`（请求总数）、`submitted`（已提交）、`skipped`（跳过）、`failed`（失败）。即使全部文档提交失败，HTTP 层仍返回成功，需检查 `data.failed` 判断实际结果。

## Wiki 生成状态枚举

`wiki_status` 字段在查询文档列表和查询文件详情中均会返回：

| 值 | 含义 |
|----|------|
| `NONE` | 无需 Wiki 处理（知识库未开启 Wiki 时恒为此值） |
| `PENDING` | 待提交 |
| `PROCESSING` | 生成中 |
| `CANCELLING` | 取消中 |
| `READY` | 生成成功 |
| `FAILED` | 生成失败（原因见 `wiki_error_message`） |

## 使用示例

```bash
# 查询文档列表
curl -G "$BASE_URL/api/v1/indices/rag/index/files" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -d "index_id=your_index_id" \
  -d "page_number=1" \
  -d "page_size=20"

# 删除文档
curl -X POST "$BASE_URL/api/v1/indices/rag/index/delete_file" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"index_id": "your_index_id", "doc_ids": ["file_xxx"]}'

# 按失败状态重投 Wiki 生成
curl -X POST "$BASE_URL/api/v1/indices/wiki/submit" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"index_id": "your_index_id", "doc_status": "FAILED"}'
```

## 限制与注意事项

1. **分页上限差异**：查询文档列表 `page_size` 最大 100；查询文件详情 `pageSize` 最大 10。
2. **删除不可逆**：删除文档会级联清除所有切片，无法恢复。
3. **Wiki 前置条件**：知识库必须已开启 Wiki 且处于就绪状态，否则返回 `Index.WikiNotEnabled` 或 `Index.WikiPreconditionNotMet`。
4. **取消冲突**：若知识库正在执行 Wiki 取消操作，提交请求会返回 409 `Index.WikiCancelInProgress`，需等待取消完成。
5. **异步语义**：Wiki 提交接口返回成功仅代表受理，实际生成进度需通过查询 Wiki 生成进度接口轮询。
6. **错误排查**：所有响应均包含 `request_id`，联系支持时请提供此 ID。

> **注意**：删除文档接口的错误信息中可能出现 `Required parameter(IndexId) missing or invalid`，其中 `IndexId` 是服务端内部字段名，实际请求参数应使用 `index_id`（snake_case）。

## 来源文档

- [文档管理](../../raw/application-api-reference/rag-api/rag-api-documents.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-documents)
- [查询文档列表](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-list-documents.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-list-documents)
- [查询文件详情列表](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-list-file-details.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-list-file-details)
- [删除文档](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-delete-document.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-delete-document)
- [按文档状态提交 Wiki 生成](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-wiki-submit.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-submit)
- [指定文档提交 Wiki 生成](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-wiki-submit-documents.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-submit-documents)


