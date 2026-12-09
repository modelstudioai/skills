# rag api rag api sync jobs

同步任务（Sync Jobs）是百炼 RAG API 中用于向已创建知识库追加导入文档、并跟踪导入进度的接口组。它包含两个接口：[提交导入任务](../../raw/application-api-reference/rag-api/rag-api-sync-jobs/rag-api-submit-sync-job.md)负责发起导入并返回任务 ID，[查询任务状态](../../raw/application-api-reference/rag-api/rag-api-sync-jobs/rag-api-get-sync-job-status.md)负责轮询任务整体状态与每个文档的处理详情。典型用法是"提交 → 拿到 `ingestionId` → 轮询直到 `COMPLETED`"。

## 功能概览

| 接口 | 方法与路径 | 作用 |
| --- | --- | --- |
| 提交导入任务 | `POST /api/v1/indices/rag/index/job/create` | 向指定知识库追加导入数据中心中的文件/类目，返回 `ingestionId` |
| 查询任务状态 | `GET /api/v1/indices/rag/index_job/status` | 查询任务整体状态及逐文档处理结果，支持分页 |

两个接口的目录索引见 [同步任务](../../raw/application-api-reference/rag-api/rag-api-sync-jobs.md)。

**前提条件**：已获取 API Key 与业务空间 ID 并完成鉴权配置。请求基址为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com`，鉴权头为 `Authorization: Bearer $BAILIAN_API_KEY`。

## 提交导入任务

### 关键参数

| 字段 | 必填 | 类型 | 说明 |
| --- | --- | --- | --- |
| `indexId` | 是 | string | 知识库 ID（创建知识库时返回的 `data.pipelineId`） |
| `sourceType` | 否 | string | `DATA_CENTER_CATEGORY`（按类目）或 `DATA_CENTER_FILE`（按文件）。**不传则默认导入整个数据中心的全部文件** |
| `categoryIds` | 条件必填 | array\<string\> | `sourceType=DATA_CENTER_CATEGORY` 时必填 |
| `docIds` | 条件必填 | array\<string\> | `sourceType=DATA_CENTER_FILE` 时必填，参数名严格为 `docIds` |
| `chunkMode` | 否 | string | 本次导入的分段策略：`h1`~`h5`（按标题层级）、`length`（定长）、`page`（按页）、`regex`（正则） |
| `chunkSize` | 条件必填 | integer | 1~6000 字符。`length` 模式必填；`h1`~`h5` 模式可选，未传默认 500 |
| `overlapSize` | 否 | integer | 0~1024 字符，仅 `length` 模式生效 |
| `separator` | 条件必填 | string | 仅 `regex` 模式生效且必填 |
| `enableHeaders` | 否 | boolean | 是否启用标题提取，默认 `false` |

`chunkMode` 等切片参数只作用于本次导入的文件，与知识库创建时的全局配置相互独立。

### 请求示例

```bash
curl -X POST "$BASE_URL/api/v1/indices/rag/index/job/create" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "indexId": "your-kb-id",
    "sourceType": "DATA_CENTER_FILE",
    "docIds": ["file_xxx"],
    "chunkMode": "length",
    "chunkSize": 500,
    "overlapSize": 50
  }'
```

### 响应要点

`data` 中返回 `pipelineId`（知识库 ID）、`ingestionId`（导入任务 ID）、`status`（提交后为 `PENDING`）。`ingestionId` 即后续查询接口所需的 `job_id`。

## 查询任务状态

### 关键参数（query string）

| 参数 | 必填 | 类型 | 说明 |
| --- | --- | --- | --- |
| `index_id` | 是 | string | 知识库 ID |
| `job_id` | 是 | string | 导入任务 ID，来自提交接口的 `ingestionId`，也可从文档列表的 `ingestion_id` 获取 |
| `page_number` | 否 | integer | 页码，从 1 开始，默认 1 |
| `page_size` | 否 | integer | 每页文档数，默认 10 |

`index_id` 与 `job_id` **必须同时传入**。

### 请求示例

```bash
curl -G "$BASE_URL/api/v1/indices/rag/index_job/status" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -d "index_id=your-kb-id" \
  -d "job_id=your-job-id"
```

### 响应结构

- `data.ingestion_status`：任务整体状态，`PENDING` / `RUNNING` / `COMPLETED`。
- `data.total_count`：任务涉及文档总数，**任务进行中时可能为 0**，不要据此判断任务为空。
- `data.rows[]`：逐文档详情，结构与文档列表接口的 `rows` 一致。关键字段：`doc_id`、`doc_name`、`doc_type`、`size`、`code`（细粒度状态码，如 `FINISH`、`PARSE_FAILED`）、`status`、`message`、`ingestion_id`、`categoryId` / `categoryName`、`tags`、`meta_extract_info`、`gmt_modified`。
- `started_at` / `ended_at` / `created_at` / `updated_at`：毫秒级 Unix 时间戳，`ended_at` 在任务进行中为 `null`。

轮询建议：以 `ingestion_status == COMPLETED` 作为终止条件，再逐条检查 `rows[].code` 是否为 `FINISH`，识别 `PARSE_FAILED` 等失败文档。

## 错误码

两个接口共用以下错误码：

| HTTP | code | 说明 |
| --- | --- | --- |
| 400 | `Index.InvalidParameter` | 参数缺失或无效（`Required parameter missing or invalid.`） |
| 401 | `InvalidApiKey` | API Key 无效或缺失 |

常见触发场景：
- `docIds` 写成 `documentIds` / `fileIds` → 服务端忽略该参数并报 `Required parameter(dataSource.fileIds) missing`。
- `chunkMode=regex` 未传 `separator` → `Separator can't be null`。
- 查询接口缺少 `index_id` 或 `job_id`。

## 限制与注意事项

- **默认全量导入风险**：提交接口不传 `sourceType` 时会导入整个数据中心的全部文件，生产环境务必显式指定 `sourceType` 与对应的 ID 列表。
- **追加语义，不做同步删除**：按类目追加只导入类目中当前存在的文件，不会删除知识库里已从类目移除的文档；同名文件重新上传会生成新的文件 ID，也不会自动替换旧文档。需要清理时先调用 deleteFile 删除数据集文件，再调用删除文档接口删除知识库文档；只删知识库而保留数据集文件，下次按类目追加会被重新导入。
- **无进行中任务时查询会失败**：建议在提交导入任务之后再调用查询接口。
- **命名风格不一致**：提交接口请求体使用 camelCase（`indexId`、`docIds`），查询接口 query string 使用 snake_case（`index_id`、`job_id`），且提交返回的 `ingestionId` 对应查询入参的 `job_id`，对接时注意映射。

> **注意**：[提交导入任务](../../raw/application-api-reference/rag-api/rag-api-sync-jobs/rag-api-submit-sync-job.md) 中 `docIds` 的参数说明提到错误信息为 `Required parameter(dataSource.fileIds) missing`，与服务端历史字段名 `fileIds` 有关；当前对外契约以 `docIds` 为准，请勿按错误提示改用 `fileIds`。

> **注意**：[查询任务状态](../../raw/application-api-reference/rag-api/rag-api-sync-jobs/rag-api-get-sync-job-status.md) 的响应示例中 `rows` 元素仅展示了部分字段（如未出现 `connectorId`、`categoryId`、`tags`、`source_id`），但字段表中均有定义。解析时应按字段表做兼容处理，缺失字段视为空值而非报错。

## 来源文档

- [同步任务](../../raw/application-api-reference/rag-api/rag-api-sync-jobs.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-sync-jobs)
- [查询任务状态](../../raw/application-api-reference/rag-api/rag-api-sync-jobs/rag-api-get-sync-job-status.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-get-sync-job-status)
- [提交导入任务](../../raw/application-api-reference/rag-api/rag-api-sync-jobs/rag-api-submit-sync-job.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-submit-sync-job)


