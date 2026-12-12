# rag api rag api documents

百炼知识库（RAG）文档管理 API 提供文档清单查询、文件详情查询、文档删除，以及文档级 Wiki 生成的提交能力。所有接口均以业务空间专属 Endpoint 为基址，通过 API Key 鉴权，返回统一的 `code` / `success` / `data` 响应结构。本页汇总各接口的路径、参数命名差异、分页限制与常见坑点，便于集成时快速对照。

## 接口一览

| 功能 | 方法与路径 | 参数命名 | 说明 |
| --- | --- | --- | --- |
| 查询文档列表 | `GET /api/v1/indices/rag/index/files` | snake_case（Query） | 分页返回导入状态、大小、更新时间及 Wiki 状态 |
| 查询文件详情列表 | `POST /api/v1/indices/rag/list/index/file/details` | camelCase（Body） | 额外返回切片配置、标签、类目 |
| 删除文档 | `POST /api/v1/indices/rag/index/delete_file` | snake_case（Body） | 删除文档及其全部关联切片，不可逆 |
| 按状态提交 Wiki 生成 | `POST /api/v1/indices/wiki/submit` | snake_case（Body） | 按 `doc_status` 整库批量提交 |
| 指定文档提交 Wiki 生成 | `POST /api/v1/indices/wiki/documents/submit` | snake_case（Body） | 按 `doc_ids` 提交，返回条数统计 |

入口索引见 [文档管理](../../raw/application-api-reference/rag-api/rag-api-documents.md)。

## 前提与调用方式

- Endpoint：`BASE_URL = https://{workspace_id}.cn-beijing.maas.aliyuncs.com`，`{workspace_id}` 为业务空间 ID。
- 鉴权：请求头 `Authorization: Bearer $BAILIAN_API_KEY`；POST 接口需 `Content-Type: application/json`。
- 知识库 ID：即创建知识库返回的 `data.pipelineId`，各接口分别以 `index_id` 或 `indexId` 传入。
- Wiki 相关接口要求知识库已开启 Wiki（创建时开启，或对存量知识库调用更新知识库接口开启）。

查询文档清单（注意是 GET + Query 参数）：

```bash
curl -G "$BASE_URL/api/v1/indices/rag/index/files" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -d "index_id=your_index_id" \
  -d "page_number=1" \
  -d "page_size=20"
```

查询切片配置等详情（camelCase）：

```bash
curl -X POST "$BASE_URL/api/v1/indices/rag/list/index/file/details" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"indexId":"your_index_id","pageNumber":1,"pageSize":10}'
```

删除文档（snake_case，传 `indexId` 会报参数错误）：

```bash
curl -X POST "$BASE_URL/api/v1/indices/rag/index/delete_file" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"index_id":"your_index_id","doc_ids":["file_xxx"]}'
```

## 关键参数

### 查询类

| 接口 | 参数 | 必填 | 默认 / 约束 |
| --- | --- | --- | --- |
| 查询文档列表 | `index_id` | 是 | 知识库 ID |
| | `page_number` | 否 | 从 1 开始，默认 1 |
| | `page_size` | 否 | 默认 10，最大 100 |
| 查询文件详情列表 | `indexId` | 是 | 知识库 ID |
| | `pageNumber` | 否 | 从 1 开始，默认 1 |
| | `pageSize` | 否 | 默认 10，最大 10 |

详情接口比列表接口多返回 `chunkSize`、`overlapSize`、`separator`、`chunkMode` 等切片配置；列表接口多返回 `code`（细粒度状态码）与 `message`（状态描述/错误原因）。两者都返回 `doc_id`、`doc_name`、`doc_type`、`size`、`gmt_modified`（毫秒时间戳）、`categoryId` / `categoryName`、`connectorId`、`source_id`、`ingestion_id`、`tags`、`canDelete`、`dataSync`、`meta_extract_info`，以及 `wiki_status`、`wiki_status_updated_at`、`wiki_error_message`。字段定义参见 [查询文档列表](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-list-documents.md) 与 [查询文件详情列表](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-list-file-details.md)。

### 删除类

`index_id`（string，必填）+ `doc_ids`（array\<string\>，必填）。响应 `data.deleted` 为已删除的文档 ID 列表。详见 [删除文档](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-delete-document.md)。

### Wiki 提交类

- 按状态提交：`index_id` 必填；`doc_status` 可选，取值 `PENDING`（仅待提交）、`ALL`（无需处理 + 待提交 + 生成失败）、`FAILED`（仅重投失败）。生成中与已成功的文档始终不在范围内。响应仅 `data.accepted`（boolean）。
- 指定文档提交：`index_id` + `doc_ids`（不可为空数组）。响应 `data` 为 `requested` / `submitted` / `skipped` / `failed` 四个计数，且 `requested = submitted + skipped + failed`；重复 ID 按出现次数计入 `requested`，但同一文档只生成一次。

两个接口都是**异步受理**：返回成功不代表生成完成，进度需调用查询 Wiki 生成进度接口。重复提交安全，生成中或已成功的文档会被跳过。细节见 [按文档状态提交 Wiki 生成](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-wiki-submit.md) 与 [指定文档提交 Wiki 生成](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-wiki-submit-documents.md)。

## 状态字段

文档处理状态：`status`（粗粒度）与 `code`（细粒度，仅列表接口返回，如 `FINISH`、`PARSE_FAILED`、`PIPELINE_JOB_RETRY_IMPORT_ERROR`）。

文档级 Wiki 状态 `wiki_status`（恒返回）：

| 取值 | 含义 |
| --- | --- |
| `NONE` | 无需 Wiki 处理；知识库未开启 Wiki 时恒为该值 |
| `PENDING` | 待提交 |
| `PROCESSING` | 生成中 |
| `CANCELLING` | 取消中 |
| `READY` | 生成成功 |
| `FAILED` | 生成失败，原因见 `wiki_error_message` |

`wiki_status_updated_at` 与 `wiki_error_message` 无值时不返回，客户端需做空值兜底。

## 错误码

查询与删除接口：

| HTTP | 错误码 | 说明 |
| --- | --- | --- |
| 400 | `Index.InvalidParameter` | 请求参数无效 |
| 401 | `InvalidApiKey` | API Key 无效或缺失 |

Wiki 提交接口额外可能返回：

| HTTP | 错误码 | 说明 |
| --- | --- | --- |
| 400 | `Index.InvalidParameter` | 参数缺失、`doc_ids` 为空或条数越界、取值不在白名单 |
| 400 | `Index.IndexNotExist` | 知识库不存在或不在当前业务空间 |
| 400 | `Index.WikiPreconditionNotMet` | 知识库刚创建尚未就绪，稍后重试 |
| 400 | `Index.WikiNotEnabled` | 知识库未开启 Wiki |
| 409 | `Index.WikiCancelInProgress` | 取消尚未结束，等取消完成后再提交 |

## 限制与注意事项

- **命名风格不统一**：详情接口用 camelCase（`indexId` / `pageNumber` / `pageSize`），列表与删除、Wiki 提交接口用 snake_case。删除接口传 `IndexId` 或 `indexId` 均返回 `Index.InvalidParameter`。
- **错误信息中的字段名可能是内部名**：删除接口参数缺失时返回 `Required parameter(IndexId) missing or invalid`，其中 `IndexId` 是服务端内部字段名，请求仍须用 `index_id`。
- **分页上限不同**：列表接口 `page_size` 最大 100，详情接口 `pageSize` 最大 10。批量拉取全量详情需按 10 条/页循环。
- **删除不可逆**：文档及其所有切片一并删除，建议先用 `canDelete` 判断。
- **Wiki 提交成功 ≠ 生成成功**：指定文档提交接口即使整批文档都失败（`failed = requested`），HTTP 与 `success` 仍为成功，必须检查计数字段。判据不符的文档只计入 `skipped`（导入未完成、已成功、生成中/取消中、本库查不到），不会让请求失败。
- **异步与幂等**：重复提交不会重复生成；取消进行中提交会返回 409，需等待取消结束。
- 排查问题时保留 `request_id` 提供给支持人员。

> **注意**：文档处理状态枚举在不同文档中不一致。[查询文件详情列表](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-list-file-details.md) 的字段说明列出 `INIT` / `PARSING` / `PARSE_SUCCESS` / `FAIL`，但其响应示例与 [查询文档列表](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-list-documents.md) 实际返回的是 `FINISH` / `PARSE_FAILED` / `INSERT_ERROR` 等值。建议以列表接口的 `code` + `message` 为准，并对未知状态值做兜底处理，不要硬编码枚举。

> **注意**：响应外层 `status` 的失败取值描述不一致：查询/删除类文档写 `SUCCESS` 或 `FAILED`，Wiki 提交类文档写 `SUCCESS` 或 `ERROR`。判定调用结果请统一以 `success`（boolean）为准。

> **注意**：`status_code` 的语义描述不一致：查询/删除类文档标注为「HTTP 状态码」，Wiki 提交类文档明确其为「响应体中的业务状态码，不代表传输层 HTTP 状态码」。请以实际 HTTP 响应状态判断传输层结果。

> **注意**：`meta_extract_info` 的类型在两个查询接口中不同——详情接口为 object（键为 Meta 字段名，值为字符串数组），列表接口为 array（示例中为 `[]`）。反序列化时需按接口分别建模。

## 来源文档

- [文档管理](../../raw/application-api-reference/rag-api/rag-api-documents.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-documents)
- [查询文件详情列表](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-list-file-details.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-list-file-details)
- [删除文档](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-delete-document.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-delete-document)
- [按文档状态提交 Wiki 生成](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-wiki-submit.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-submit)
- [指定文档提交 Wiki 生成](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-wiki-submit-documents.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-submit-documents)
- [查询文档列表](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-list-documents.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-list-documents)


