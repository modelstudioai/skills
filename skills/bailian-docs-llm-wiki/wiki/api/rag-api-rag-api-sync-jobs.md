# rag api rag api sync jobs

同步任务 API 用于向已创建的知识库追加导入文档，并跟踪导入任务的执行进度。整个流程分为两步：先通过[提交导入任务](../../raw/application-api-reference/rag-api/rag-api-sync-jobs/rag-api-submit-sync-job.md)接口发起导入并获取任务 ID（`ingestionId`），再通过[查询任务状态](../../raw/application-api-reference/rag-api/rag-api-sync-jobs/rag-api-get-sync-job-status.md)接口轮询任务状态与每个文档的处理详情。两个接口的入口目录见[同步任务](../../raw/application-api-reference/rag-api/rag-api-sync-jobs.md)。

## 功能概览

| 能力 | 接口 | 方法 |
| --- | --- | --- |
| 提交导入任务 | `/api/v1/indices/rag/index/job/create` | POST |
| 查询任务状态 | `/api/v1/indices/rag/index_job/status` | GET |

- **数据来源**：支持按类目导入（`DATA_CENTER_CATEGORY`）、按文件导入（`DATA_CENTER_FILE`），或不指定来源时导入数据中心全部文件。
- **切片策略**：可在单次导入中为文件单独指定分段模式（标题层级、固定长度、按页、正则），与知识库创建时的全局配置相互独立。
- **进度跟踪**：返回任务整体状态（`PENDING` / `RUNNING` / `COMPLETED`）及逐文档的细粒度处理状态，支持分页。

## 前提条件

已获取 API Key 和业务空间 ID，并完成鉴权配置。请求地址为：

```
https://{workspace_id}.cn-beijing.maas.aliyuncs.com
```

其中 `{workspace_id}` 为业务空间 ID，鉴权通过请求头 `Authorization: Bearer $BAILIAN_API_KEY` 传递。

## 提交导入任务

**POST** `/api/v1/indices/rag/index/job/create`

### 关键参数（请求体）

| 字段 | 必填 | 类型 | 说明 |
| --- | --- | --- | --- |
| `indexId` | 是 | string | 知识库 ID |
| `sourceType` | 否 | string | `DATA_CENTER_CATEGORY`（按类目，需传 `categoryIds`）或 `DATA_CENTER_FILE`（按文件，需传 `docIds`）。不传时默认导入数据中心全部文件，请谨慎使用 |
| `categoryIds` | 条件必填 | array\<string\> | 类目 ID 列表，`sourceType=DATA_CENTER_CATEGORY` 时必填 |
| `docIds` | 条件必填 | array\<string\> | 文件 ID 列表，`sourceType=DATA_CENTER_FILE` 时必填 |
| `chunkMode` | 否 | string | 切片模式：`h1`~`h5`（按标题层级）、`length`（固定长度）、`page`（按页）、`regex`（正则） |
| `chunkSize` | 条件必填 | integer | 切片大小（字符数），1~6000。`length` 模式必填；`h1`~`h5` 模式下未传时默认 500 |
| `overlapSize` | 否 | integer | 切片重叠（字符数），0~1024，仅 `length` 模式生效 |
| `separator` | 条件必填 | string | 分隔符，`regex` 模式必填且仅该模式生效 |
| `enableHeaders` | 否 | boolean | 是否启用标题提取，默认 false |

> **注意**：按文件导入的参数名必须是 `docIds`，不是 `documentIds` 或 `fileIds`。传错名称时服务端会忽略该参数并返回 `Index.InvalidParameter`（提示 `Required parameter(dataSource.fileIds) missing`），错误信息中的 `fileIds` 容易误导排查方向。

### 请求示例

```bash
curl -X POST "$BASE_URL/api/v1/indices/rag/index/job/create" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "indexId": "your-kb-id",
    "sourceType": "DATA_CENTER_CATEGORY",
    "categoryIds": ["your-category-id"]
  }'
```

### 响应要点

提交成功返回 HTTP 200，`data` 中包含：

- `ingestionId`：导入任务 ID，后续查询状态的入参。
- `pipelineId`：知识库 ID。
- `status`：提交后为 `PENDING`。

外层还包含 `code`（成功为 `Success`）、`request_id`（排查问题时提供）、`success`、`status`（`SUCCESS` / `FAILED`）等通用字段。

## 查询任务状态

**GET** `/api/v1/indices/rag/index_job/status`

### 关键参数（query string）

| 参数 | 必填 | 类型 | 说明 |
| --- | --- | --- | --- |
| `index_id` | 是 | string | 知识库 ID，对应创建知识库返回的 `data.pipelineId` |
| `job_id` | 是 | string | 导入任务 ID，即提交接口返回的 `ingestionId`，也可从文档列表的 `ingestion_id` 字段获取 |
| `page_number` | 否 | integer | 页码，从 1 开始，默认 1 |
| `page_size` | 否 | integer | 每页文档数量，默认 10 |

`index_id` 和 `job_id` 必须同时传入。

> **注意**：当知识库没有进行中的导入任务时，调用会失败。建议在提交导入任务后立即调用，不要将其作为通用的历史任务查询接口使用。

### 请求示例

```bash
curl -G "$BASE_URL/api/v1/indices/rag/index_job/status" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -d "index_id=your-kb-id" \
  -d "job_id=your-job-id"
```

### 响应要点

`data` 主要字段：

| 字段 | 说明 |
| --- | --- |
| `id` | 导入任务 ID |
| `ingestion_status` | 任务整体状态：`PENDING` / `RUNNING` / `COMPLETED` |
| `total_count` | 涉及文档总数，任务进行中时可能为 0 |
| `rows` | 逐文档处理详情，结构与查询文档列表接口的 `rows` 一致 |
| `started_at` / `ended_at` | 毫秒级 Unix 时间戳，进行中时 `ended_at` 为 `null` |
| `created_at` / `updated_at` | 任务创建 / 最后更新时间 |

`rows` 元素常用字段：`doc_id`、`doc_name`、`doc_type`、`size`（字节）、`code`（细粒度状态码，如 `FINISH`、`PARSE_FAILED`）、`status`（粗粒度状态）、`message`（状态描述）、`ingestion_id`、`categoryId` / `categoryName`、`tags`、`canDelete`、`meta_extract_info` 等。判断单个文档是否导入成功应以 `code` / `status` 为准，而非仅看任务整体的 `ingestion_status`。

## 典型使用流程

1. 调用提交导入任务接口，记录返回的 `ingestionId` 与 `pipelineId`。
2. 以 `index_id=pipelineId`、`job_id=ingestionId` 轮询查询任务状态接口。
3. `ingestion_status` 为 `COMPLETED` 后，遍历 `rows` 检查各文档的 `code`，对 `PARSE_FAILED` 等失败文档单独处理；文档较多时通过 `page_number` / `page_size` 分页拉取。

## 限制和注意事项

- **追加语义，非同步覆盖**：按类目追加导入只导入类目中当前存在的文件，不会删除知识库中已从类目移除的文档；同名文件重新上传可能生成新的文件 ID，也不会自动替换旧文档。
- **删除顺序**：需要彻底移除文档时，先通过 deleteFile 删除数据集文件，再删除知识库中的对应文档。若只删知识库而保留数据集文件，下次按类目追加导入会将其重新导入。
- **全量导入风险**：不传 `sourceType` 时会导入数据中心的全部文件，生产环境建议显式指定 `categoryIds` 或 `docIds`。
- **切片参数约束**：`overlapSize` 在标题切分（`h1`~`h5`）模式下不生效；`separator` 仅在 `regex` 模式下生效且必填，缺失时返回 `Index.InvalidParameter`（`Separator can't be null`）。
- **命名风格不一致**：提交接口请求体使用驼峰命名（`indexId`、`docIds`），查询接口 query 参数使用下划线命名（`index_id`、`job_id`），编码时注意区分。

> **注意**：查询任务状态文档的响应示例中 `rows` 元素未展示 `connectorId`、`categoryId`、`tags`、`source_id` 等字段，但字段表中均有定义。示例仅为部分字段的示意，实际解析时应以字段表为准，并对可选字段做空值兼容。

## 错误码

两个接口共用以下错误码：

| HTTP 状态码 | 错误码（`code`） | 说明 |
| --- | --- | --- |
| 400 | `Index.InvalidParameter` | 请求参数无效或缺失（`Required parameter missing or invalid.`） |
| 401 | `InvalidApiKey` | API Key 无效或缺失（`Invalid API-key provided.`） |

排查问题时请携带响应中的 `request_id`。

## 来源文档

- [同步任务](../../raw/application-api-reference/rag-api/rag-api-sync-jobs.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-sync-jobs)
- [提交导入任务](../../raw/application-api-reference/rag-api/rag-api-sync-jobs/rag-api-submit-sync-job.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-submit-sync-job)
- [查询任务状态](../../raw/application-api-reference/rag-api/rag-api-sync-jobs/rag-api-get-sync-job-status.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-get-sync-job-status)


