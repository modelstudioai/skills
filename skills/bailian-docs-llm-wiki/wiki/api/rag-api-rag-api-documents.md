# rag api rag api documents

本页汇总百炼 RAG API 中「文档管理」相关接口，覆盖文档列表查询、文件详情查询、文档删除，以及两种 Wiki 生成提交方式。这些接口用于在知识库（index）创建并导入之后，对库内文档做状态巡检、切片配置核对、清理与 Wiki 生成的批量触发。全部接口共用同一 Endpoint 与 API Key 鉴权方式，详见 [文档管理](../../raw/application-api-reference/rag-api/rag-api-documents.md)。

## 接口一览

| 功能 | 方法 | 路径 | 参数命名 |
| --- | --- | --- | --- |
| 查询文档列表 | GET | `/api/v1/indices/rag/index/files` | snake_case |
| 查询文件详情列表 | POST | `/api/v1/indices/rag/list/index/file/details` | camelCase |
| 删除文档 | POST | `/api/v1/indices/rag/index/delete_file` | snake_case |
| 按文档状态提交 Wiki 生成 | POST | `/api/v1/indices/wiki/submit` | snake_case |
| 指定文档提交 Wiki 生成 | POST | `/api/v1/indices/wiki/documents/submit` | snake_case |

## 通用约定

- `BASE_URL`：`https://{workspace_id}.cn-beijing.maas.aliyuncs.com`，`{workspace_id}` 为业务空间 ID。
- 鉴权头：`Authorization: Bearer $BAILIAN_API_KEY`；POST 接口需带 `Content-Type: application/json`。
- `index_id` / `indexId` 均为知识库 ID，即创建知识库时返回的 `data.pipelineId`。
- 统一响应包封：`code`（成功为 `Success`）、`status_code`、`success`、`message`、`status`、`request_id`、`data`。判定调用结果以 `success` 为准；排查问题时提供 `request_id`。

> **注意**：`status_code` 在 Wiki 提交类接口中明确为「响应体中的业务状态码，不代表传输层 HTTP 状态码」，而文档查询/删除类接口将其描述为 HTTP 状态码。跨接口做统一错误处理时不要依赖该字段，请以 HTTP 状态码 + `success` 判定。

## 查询文档列表

分页返回文档的导入状态、大小、更新时间等基本信息，以及文档级 Wiki 状态。参数与响应字段见 [查询文档列表](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-list-documents.md)。

查询参数：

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

`data.rows[]` 关键字段：`doc_id`、`doc_name`、`doc_type`、`size`（字节）、`gmt_modified`（毫秒时间戳）、`status`（粗粒度状态）、`code`（细粒度状态码，如 `FINISH`、`PARSE_FAILED`、`PIPELINE_JOB_RETRY_IMPORT_ERROR`）、`message`（失败原因）、`categoryId` / `categoryName`、`connectorId`、`source_id`、`ingestion_id`、`tags`、`canDelete`、`dataSync`、`meta_extract_info`，以及 `wiki_status` / `wiki_status_updated_at` / `wiki_error_message`。分页信息为 `page_number`、`page_size`、`total_count`。

## 查询文件详情列表

在列表信息之外额外返回切片配置与元数据抽取结果，适合核对分段策略。完整说明见 [查询文件详情列表](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-list-file-details.md)。

请求体（**camelCase**）：

| 字段 | 必填 | 类型 | 说明 |
| --- | --- | --- | --- |
| `indexId` | 是 | string | 知识库 ID |
| `pageNumber` | 否 | integer | 页码，默认 1 |
| `pageSize` | 否 | integer | 每页条数，默认 10，最大 10 |

```bash
curl -X POST "$BASE_URL/api/v1/indices/rag/list/index/file/details" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"indexId":"your_index_id","pageNumber":1,"pageSize":10}'
```

新增字段：`chunkSize`（切片大小）、`overlapSize`（重叠大小）、`chunkMode`（分段模式，如 `auto`）、`separator`（分隔符）、`meta_extract_info`（Meta 字段名 → 抽取值字符串数组）。

> **注意**：两个查询接口存在不一致，接入时需分别处理：
> - 分页上限不同：文档列表 `page_size` 最大 100，文件详情 `pageSize` 最大 10。批量遍历建议用文档列表接口。
> - `status` 枚举描述不同：文档列表示例与说明为 `FINISH` / `PARSE_FAILED` / `INSERT_ERROR` 等；文件详情说明为 `INIT` / `PARSING` / `PARSE_SUCCESS` / `FAIL`。不要跨接口复用同一套状态映射，建议以文档列表的 `code` 作为失败归类的依据。
> - `meta_extract_info` 类型不同：文档列表中为 array（示例为 `[]`），文件详情中为 object。解析时做类型兼容。

## 删除文档

从知识库删除文档及其**所有关联切片**，操作不可逆。参数与警告见 [删除文档](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-delete-document.md)。

| 字段 | 必填 | 类型 | 说明 |
| --- | --- | --- | --- |
| `index_id` | 是 | string | 知识库 ID |
| `doc_ids` | 是 | array&lt;string&gt; | 待删除文档 ID 列表 |

```bash
curl -X POST "$BASE_URL/api/v1/indices/rag/index/delete_file" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"index_id":"your_index_id","doc_ids":["file_xxx"]}'
```

响应 `data.deleted` 为已删除的文档 ID 列表。

> **注意**：参数名必须是 `index_id`、`doc_ids`，传 `IndexId` 或 `indexId` 会返回 `Index.InvalidParameter`。参数缺失时报错文案中的 `Required parameter(IndexId) missing or invalid` 里的 `IndexId` 是服务端内部字段名，**不是**请求参数名。另外原文成功示例中 `deleted` 为空数组 `[]`，不要以该数组非空作为删除成功的唯一判据，应结合 `success` 与后续列表查询确认。

## 提交 Wiki 生成

两个接口均要求知识库**已开启 Wiki**（创建时开启，或对存量库通过更新知识库开启），返回仅代表受理，生成异步执行，进度用「查询 Wiki 生成进度」接口查看。

### 按文档状态整库提交

`POST /api/v1/indices/wiki/submit`，详见 [按文档状态提交 Wiki 生成](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-wiki-submit.md)。

| 字段 | 必填 | 类型 | 说明 |
| --- | --- | --- | --- |
| `index_id` | 是 | string | 知识库 ID |
| `doc_status` | 否 | string | `PENDING` 只提交待提交文档；`ALL` 提交无需处理 + 待提交 + 生成失败的文档；`FAILED` 只重投失败文档 |

生成中（`PROCESSING`）与已成功（`READY`）的文档始终不在提交范围内，因此重复提交是幂等安全的。响应 `data.accepted` 为 `true` 表示已受理。

```bash
curl -X POST "$BASE_URL/api/v1/indices/wiki/submit" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"index_id":"x7k2m9q4zt","doc_status":"FAILED"}'
```

### 指定文档提交

`POST /api/v1/indices/wiki/documents/submit`，详见 [指定文档提交 Wiki 生成](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-wiki-submit-documents.md)。

| 字段 | 必填 | 类型 | 说明 |
| --- | --- | --- | --- |
| `index_id` | 是 | string | 知识库 ID |
| `doc_ids` | 是 | array&lt;string&gt; | 文档 ID 列表，不能为空数组；重复 ID 按出现次数计入 `requested`，但同一文档只生成一次 |

响应 `data` 只返回条数统计，不返回逐篇结果：

- `requested` = `submitted` + `skipped` + `failed`
- `submitted`：已提交生成
- `skipped`：导入未完成、已成功、生成中/取消中、或本库下查不到的文档，不报错
- `failed`：提交失败并已置为生成失败，可再次重投；原因通过列表/详情接口的 `wiki_error_message` 查看

> **注意**：即使整批文档都提交失败（`submitted=0`、`failed=N`），HTTP 仍返回 200 且 `success=true`。必须检查 `data` 中的统计值，不能仅凭 `success` 认为生成已触发。

## Wiki 状态字段

`wiki_status` 在文档列表与文件详情中恒返回：

| 值 | 含义 |
| --- | --- |
| `NONE` | 无需 Wiki 处理（知识库未开启 Wiki 时恒为此值） |
| `PENDING` | 待提交 |
| `PROCESSING` | 生成中 |
| `CANCELLING` | 取消中 |
| `READY` | 生成成功 |
| `FAILED` | 生成失败 |

`wiki_status_updated_at`（毫秒时间戳）与 `wiki_error_message`（失败原因文案）在无值时**不返回该字段**，客户端需按可选字段处理。

## 错误码

文档查询与删除接口：

| HTTP | 错误码 | 说明 |
| --- | --- | --- |
| 400 | `Index.InvalidParameter` | 请求参数缺失或无效 |
| 401 | `InvalidApiKey` | API Key 无效或缺失 |

Wiki 提交接口额外可能返回：

| HTTP | 错误码 | 说明 |
| --- | --- | --- |
| 400 | `Index.InvalidParameter` | 参数缺失、非法、取值不在白名单，或 `doc_ids` 为空/条数越界 |
| 400 | `Index.IndexNotExist` | 知识库不存在或不在当前业务空间 |
| 400 | `Index.WikiPreconditionNotMet` | 知识库刚创建尚未就绪，稍后重试 |
| 400 | `Index.WikiNotEnabled` | 知识库未开启 Wiki |
| 409 | `Index.WikiCancelInProgress` | 取消尚未结束，等取消完成后再提交 |

> **注意**：顶层 `status` 字段取值在不同文档中不一致——查询/删除类文档写 `SUCCESS` 或 `FAILED`，Wiki 提交类文档写 `SUCCESS` 或 `ERROR`。失败分支判断请兼容两种取值，或直接使用 `success` 布尔值。

## 使用建议与限制

1. **典型流程**：查询文档列表拿到 `doc_id` 与 `status` → 对导入完成（`FINISH`）的文档提交 Wiki → 轮询 Wiki 进度 → 对 `wiki_status=FAILED` 的文档用 `doc_status=FAILED` 或指定 `doc_ids` 重投。
2. **遍历全库**优先用文档列表接口（`page_size` 上限 100）；仅在需要切片配置或元数据抽取结果时调用文件详情接口（上限 10，请求数会显著增加）。
3. **参数命名不可混用**：只有文件详情接口用 camelCase，其余均为 snake_case。
4. **删除不可逆**且会连带删除切片，建议先用列表接口确认 `canDelete` 与目标 `doc_id`。
5. Wiki 提交为异步受理语义，`accepted` / `submitted` 不代表生成完成；取消进行中（409）需等待后重试，不要立即循环重投。

## 来源文档

- [文档管理](../../raw/application-api-reference/rag-api/rag-api-documents.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-documents)
- [查询文档列表](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-list-documents.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-list-documents)
- [查询文件详情列表](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-list-file-details.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-list-file-details)
- [删除文档](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-delete-document.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-delete-document)
- [按文档状态提交 Wiki 生成](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-wiki-submit.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-submit)
- [指定文档提交 Wiki 生成](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-wiki-submit-documents.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-submit-documents)


