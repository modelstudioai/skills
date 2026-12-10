# rag api rag api documents

百炼 RAG API 的文档管理接口集合，用于对知识库内已导入的文档做查询、删除，以及提交文档级 Wiki 生成。共 5 个接口：查询文档列表、查询文件详情列表、删除文档、按文档状态提交 Wiki 生成、指定文档提交 Wiki 生成。接口目录见 [文档管理](../../raw/application-api-reference/rag-api/rag-api-documents.md)。

## 接口一览

| 功能 | 方法 | 路径 | 参数风格 |
| --- | --- | --- | --- |
| 查询文档列表 | GET | `/api/v1/indices/rag/index/files` | snake_case |
| 查询文件详情列表 | POST | `/api/v1/indices/rag/list/index/file/details` | camelCase |
| 删除文档 | POST | `/api/v1/indices/rag/index/delete_file` | snake_case |
| 按文档状态提交 Wiki 生成 | POST | `/api/v1/indices/wiki/submit` | snake_case |
| 指定文档提交 Wiki 生成 | POST | `/api/v1/indices/wiki/documents/submit` | snake_case |

## 通用约定

- **Base URL**：`https://{workspace_id}.cn-beijing.maas.aliyuncs.com`，`{workspace_id}` 为业务空间 ID。
- **鉴权**：请求头 `Authorization: Bearer $BAILIAN_API_KEY`（阿里云百炼 API Key）；POST 接口需带 `Content-Type: application/json`。
- **知识库 ID**：即创建知识库时返回的 `data.pipelineId`。
- **响应外层字段**：`code`（成功为 `Success`）、`status_code`、`success`、`message`、`status`、`request_id`、`data`。排查问题时提供 `request_id`。
- **通用错误码**：`400 Index.InvalidParameter`（参数无效）、`401 InvalidApiKey`（API Key 无效或缺失）。

> **注意**：查询类接口文档中 `status` 描述为 `SUCCESS` / `FAILED`，而两个 Wiki 提交接口文档中描述为 `SUCCESS` / `ERROR`。判定调用结果建议统一以布尔字段 `success` 为准；`status_code` 在 Wiki 提交接口中被明确说明为业务状态码，不代表传输层 HTTP 状态码。

## 查询文档列表

分页查询知识库中的文档清单与导入状态概览，含文档级 Wiki 生成状态与失败原因。详见 [查询文档列表](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-list-documents.md)。

**查询参数**

| 字段 | 必填 | 类型 | 说明 |
| --- | --- | --- | --- |
| `index_id` | 是 | string | 知识库 ID |
| `page_number` | 否 | integer | 页码，从 1 开始，默认 1 |
| `page_size` | 否 | integer | 每页条数，默认 10，最大 100 |

```bash
curl -G "$BASE_URL/api/v1/indices/rag/index/files" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -d "index_id=your_index_id" \
  -d "page_number=1" \
  -d "page_size=20"
```

**`data` 结构**：`page_number`、`page_size`、`total_count`、`rows`。`rows` 元素常用字段：

- 标识与归属：`doc_id`、`doc_name`、`doc_type`（如 `pdf`、`docx`、`txt`、`md`）、`categoryId` / `categoryName`、`connectorId`、`source_id`、`ingestion_id`、`tags`。
- 状态：`status`（粗粒度处理状态）、`code`（细粒度状态码，如 `FINISH`、`PARSE_FAILED`、`PIPELINE_JOB_RETRY_IMPORT_ERROR`）、`message`（状态描述，失败时为错误原因）。
- 其他：`size`（字节）、`gmt_modified`（毫秒级时间戳）、`dataSync`（是否增量同步）、`canDelete`、`meta_extract_info`。
- Wiki：`wiki_status`、`wiki_status_updated_at`、`wiki_error_message`（后两者无值时不返回）。

## 查询文件详情列表

在文档清单基础上额外返回切片配置与元数据抽取结果。详见 [查询文件详情列表](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-list-file-details.md)。

**请求体（camelCase）**

| 字段 | 必填 | 类型 | 说明 |
| --- | --- | --- | --- |
| `indexId` | 是 | string | 知识库 ID |
| `pageNumber` | 否 | integer | 页码，从 1 开始，默认 1 |
| `pageSize` | 否 | integer | 每页条数，默认 10，最大 10 |

```bash
curl -X POST "$BASE_URL/api/v1/indices/rag/list/index/file/details" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"indexId": "your_index_id", "pageNumber": 1, "pageSize": 10}'
```

相比查询文档列表，额外返回：`chunkSize`（切片大小）、`overlapSize`（重叠大小）、`chunkMode`（切片模式，如 `auto`）、`separator`（分隔符）、`meta_extract_info`（元数据抽取结果）。

> **注意**：两篇文档对同名字段的描述不一致，接入时请以实际返回为准：
> - `meta_extract_info`：查询文档列表中为 `array`（示例为 `[]`），查询文件详情列表中为 `object`（键为 Meta 字段名，值为字符串数组）。
> - `status` 枚举：查询文档列表示例/说明为 `FINISH`、`PARSE_FAILED`、`INSERT_ERROR` 等；查询文件详情列表说明为 `INIT`、`PARSING`、`PARSE_SUCCESS`、`FAIL`，但其示例值同样是 `FINISH`。建议对状态做宽松匹配，不要硬编码单一枚举集合。
> - 分页上限不同：查询文档列表 `page_size` 最大 100，查询文件详情列表 `pageSize` 最大 10。

## 删除文档

从知识库中删除文档及其所有关联切片，**操作不可逆**。详见 [删除文档](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-delete-document.md)。

| 字段 | 必填 | 类型 | 说明 |
| --- | --- | --- | --- |
| `index_id` | 是 | string | 知识库 ID |
| `doc_ids` | 是 | array&lt;string&gt; | 要删除的文档 ID 列表 |

```bash
curl -X POST "$BASE_URL/api/v1/indices/rag/index/delete_file" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"index_id": "your_index_id", "doc_ids": ["file_xxx"]}'
```

返回 `data.deleted`（array&lt;string&gt;，已删除的文档 ID 列表）。

> **注意**：该接口只接受 snake_case 的 `index_id`，传 `IndexId` 或 `indexId` 都会返回 `Index.InvalidParameter`。参数缺失时服务端报 `Required parameter(IndexId) missing or invalid`，其中 `IndexId` 是服务端内部字段名，**不是**请求参数名。

## 提交 Wiki 生成

两个提交接口均要求知识库**已开启 Wiki**（创建知识库时开启，存量知识库通过更新知识库开启）。提交为异步受理，生成进展需通过“查询 Wiki 生成进度”接口查看。

### 按文档状态整库提交

`POST /api/v1/indices/wiki/submit`，见 [按文档状态提交 Wiki 生成](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-wiki-submit.md)。

| 字段 | 必填 | 类型 | 说明 |
| --- | --- | --- | --- |
| `index_id` | 是 | string | 知识库 ID |
| `doc_status` | 否 | string | `PENDING` 只提交待提交文档；`ALL` 提交无需处理、待提交与生成失败的文档；`FAILED` 只重投失败文档 |

生成中（`PROCESSING`）与已生成成功（`READY`）的文档始终不在提交范围内。重复提交安全：同一篇文档不会被重复生成。返回 `data.accepted`（boolean，是否已受理）。

```bash
curl -X POST "$BASE_URL/api/v1/indices/wiki/submit" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"index_id": "x7k2m9q4zt", "doc_status": "FAILED"}'
```

### 指定文档提交

`POST /api/v1/indices/wiki/documents/submit`，见 [指定文档提交 Wiki 生成](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-wiki-submit-documents.md)。

| 字段 | 必填 | 类型 | 说明 |
| --- | --- | --- | --- |
| `index_id` | 是 | string | 知识库 ID |
| `doc_ids` | 是 | array&lt;string&gt; | 文档 ID 列表，不能为空数组；重复 ID 按出现次数计入 `requested`，但同一文档只生成一次 |

返回条数统计（不返回逐篇结果）：

| 字段 | 说明 |
| --- | --- |
| `requested` | 本次请求条数，等于 `submitted + skipped + failed` |
| `submitted` | 已提交生成的条数 |
| `skipped` | 未提交条数：导入未完成、已成功、生成中/取消中、或本库查不到的文档，不报错 |
| `failed` | 提交失败条数，这些文档已置为生成失败，可再次重投 |

```bash
curl -X POST "$BASE_URL/api/v1/indices/wiki/documents/submit" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"index_id": "x7k2m9q4zt", "doc_ids": ["file_abc_123", "file_def_456"]}'
```

> **注意**：`success: true` 只代表提交请求被受理。即使整批文档全部失败（`submitted: 0, failed: N`），HTTP 与 `success` 仍为成功。必须检查 `submitted` / `skipped` / `failed`，逐篇失败原因通过查询文档列表或查询文件详情列表的 `wiki_error_message` 获取。

### Wiki 相关错误码

| HTTP | 错误码 | 说明 |
| --- | --- | --- |
| 400 | `Index.InvalidParameter` | 参数缺失、非法、取值不在白名单，或 `doc_ids` 为空/条数越界 |
| 400 | `Index.IndexNotExist` | 知识库不存在或不在当前业务空间 |
| 400 | `Index.WikiPreconditionNotMet` | 知识库刚创建尚未就绪，稍后重试 |
| 400 | `Index.WikiNotEnabled` | 知识库未开启 Wiki |
| 409 | `Index.WikiCancelInProgress` | 取消尚未结束，等取消完成后再提交 |

## wiki_status 状态机

查询文档列表与查询文件详情列表均恒返回 `wiki_status`：

| 值 | 含义 |
| --- | --- |
| `NONE` | 无需 Wiki 处理；知识库未开启 Wiki 时恒为此值 |
| `PENDING` | 待提交 |
| `PROCESSING` | 生成中 |
| `CANCELLING` | 取消中 |
| `READY` | 生成成功 |
| `FAILED` | 生成失败，原因见 `wiki_error_message` |

配套字段：`wiki_status_updated_at`（毫秒级 Unix 时间戳，无值时不返回）、`wiki_error_message`（无文案时不返回）。

## 典型流程

1. 调用查询文档列表，按 `status` / `code` 确认导入完成（如 `FINISH`），拿到 `doc_id`。
2. 需要核对切片参数或元数据抽取结果时，调用查询文件详情列表（注意 camelCase 与 `pageSize` 上限 10）。
3. 整库生成用 `wiki/submit`（`doc_status=PENDING`）；只补几篇用 `wiki/documents/submit`。
4. 轮询 Wiki 生成进度接口；失败文档用 `doc_status=FAILED` 或指定 `doc_ids` 重投。
5. 清理无效文档时调用 `index/delete_file`，先校验 `canDelete`，删除不可恢复。

## 限制与注意事项

- 参数命名不统一：仅查询文件详情列表使用 camelCase（`indexId`、`pageNumber`、`pageSize`），其余接口使用 snake_case。混用会直接报 `Index.InvalidParameter`。
- 分页上限不一致：文档列表最大 100，文件详情列表最大 10；全量遍历需按各自上限循环翻页。
- Wiki 提交是异步受理，不要在提交返回后立即认为生成完成。
- 知识库未开启 Wiki 时提交会返回 `Index.WikiNotEnabled`，且 `wiki_status` 恒为 `NONE`。
- 取消进行中提交会返回 409 `Index.WikiCancelInProgress`，需等待取消结束。
- 删除文档会连带删除全部切片，且不可逆；建议先查询确认 `doc_id` 与 `canDelete`。

## 来源文档

- [文档管理](../../raw/application-api-reference/rag-api/rag-api-documents.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-documents)
- [查询文档列表](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-list-documents.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-list-documents)
- [查询文件详情列表](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-list-file-details.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-list-file-details)
- [删除文档](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-delete-document.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-delete-document)
- [按文档状态提交 Wiki 生成](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-wiki-submit.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-submit)
- [指定文档提交 Wiki 生成](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-wiki-submit-documents.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-submit-documents)


