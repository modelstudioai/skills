# rag api rag api sync jobs

同步任务 API 用于向已创建的知识库追加导入文档，并跟踪导入任务的执行状态。整个流程分为两步：先通过提交接口发起导入任务获取 `ingestionId`，再通过查询接口轮询任务进度和每个文档的处理详情。本文汇总两个接口的参数、调用方式与常见注意事项，便于开发者快速集成。

## 功能概览

同步任务模块包含两个接口，详见 [同步任务](../../raw/application-api-reference/rag-api/rag-api-sync-jobs.md)：

| 接口 | 方法 | 路径 | 用途 |
| --- | --- | --- | --- |
| 提交导入任务 | POST | `/api/v1/indices/rag/index/job/create` | 向知识库追加导入文档，返回任务 ID |
| 查询任务状态 | GET | `/api/v1/indices/rag/index_job/status` | 查询任务整体状态及文档处理详情 |

典型调用顺序：提交导入任务 → 拿到 `ingestionId` → 轮询查询任务状态直到 `ingestion_status` 为 `COMPLETED`。

## 前提条件

- 已获取阿里云百炼 API Key 和业务空间 ID（workspace_id），并完成鉴权配置。
- 已创建知识库，持有其 `indexId`（即创建知识库时返回的 `data.pipelineId`）。
- 请求基址为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com`，鉴权头为 `Authorization: Bearer $BAILIAN_API_KEY`。

## 提交导入任务

向已创建的知识库追加导入文档，完整说明见 [提交导入任务](../../raw/application-api-reference/rag-api/rag-api-sync-jobs/rag-api-submit-sync-job.md)。

### 关键请求参数

| 字段 | 必填 | 类型 | 说明 |
| --- | --- | --- | --- |
| `indexId` | 是 | string | 知识库 ID |
| `sourceType` | 否 | string | `DATA_CENTER_CATEGORY`（按类目导入）或 `DATA_CENTER_FILE`（按文件导入）。**不传时默认导入整个数据中心的全部文件，请谨慎使用** |
| `categoryIds` | 条件必填 | array\<string\> | `sourceType=DATA_CENTER_CATEGORY` 时必填 |
| `docIds` | 条件必填 | array\<string\> | `sourceType=DATA_CENTER_FILE` 时必填。参数名必须是 `docIds`，不是 `documentIds` 或 `fileIds` |
| `chunkMode` | 否 | string | 本次导入的分段策略：`h1`~`h5`（按标题层级）、`length`（固定长度）、`page`（按页）、`regex`（正则） |
| `chunkSize` | 条件必填 | integer | 切片字符数，1~6000。`length` 模式必填；`h1`~`h5` 模式下未传时默认 500 |
| `overlapSize` | 否 | integer | 切片重叠字符数，0~1024，仅 `length` 模式生效 |
| `separator` | 条件必填 | string | 正则分隔符，`regex` 模式必填，否则报 `Separator can't be null` |
| `enableHeaders` | 否 | boolean | 是否启用标题提取，默认 false |

> **注意**：`chunkMode` 等切片参数只作用于本次导入的文件，与知识库创建时的全局配置相互独立，可用于对增量文档单独设定分段策略。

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

成功返回 200，`data` 中包含：

- `ingestionId`：导入任务 ID，后续查询任务状态时作为 `job_id` 传入。
- `pipelineId`：知识库 ID。
- `status`：提交后为 `PENDING`。

## 查询任务状态

查询指定导入任务的执行状态和文档处理详情，完整说明见 [查询任务状态](../../raw/application-api-reference/rag-api/rag-api-sync-jobs/rag-api-get-sync-job-status.md)。

### 关键请求参数（query string）

| 参数 | 必填 | 类型 | 说明 |
| --- | --- | --- | --- |
| `index_id` | 是 | string | 知识库 ID |
| `job_id` | 是 | string | 导入任务 ID，即提交接口返回的 `ingestionId`，也可从文档列表的 `ingestion_id` 字段获取 |
| `page_number` | 否 | integer | 页码，从 1 开始，默认 1 |
| `page_size` | 否 | integer | 每页文档数量，默认 10 |

`index_id` 和 `job_id` **必须同时传入**。当知识库没有进行中的导入任务时，调用会失败，建议在提交导入任务后再调用。

### 请求示例

```bash
curl -G "$BASE_URL/api/v1/indices/rag/index_job/status" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -d "index_id=your-kb-id" \
  -d "job_id=your-job-id"
```

### 响应要点

- `data.ingestion_status`：任务整体状态，取值 `PENDING`（等待中）、`RUNNING`（进行中）、`COMPLETED`（已完成）。可据此实现轮询终止条件。
- `data.total_count`：任务涉及的文档总数，任务进行中时可能为 0。
- `data.rows`：每个文档的处理详情，结构与文档列表接口的 `rows` 一致。关键字段包括 `doc_id`、`doc_name`、`code`（细粒度状态码，如 `FINISH`、`PARSE_FAILED`）、`status`、`message`、`ingestion_id`。
- `started_at` / `ended_at` / `created_at` / `updated_at`：均为毫秒级 Unix 时间戳，任务进行中时 `ended_at` 为 `null`。
- 文档较多时可通过 `page_number` / `page_size` 分页遍历 `rows`。

## 限制和注意事项

1. **默认全量导入风险**：提交接口不传 `sourceType` 时会导入整个数据中心的全部文件，生产环境建议显式指定 `DATA_CENTER_CATEGORY` 或 `DATA_CENTER_FILE`。
2. **参数命名易错点**：按文件导入的参数名为 `docIds`。传成 `documentIds` 或 `fileIds` 时服务端会忽略该参数并返回 `Index.InvalidParameter`（Required parameter(dataSource.fileIds) missing）。
3. **追加导入不做删除同步**：按类目追加导入只导入类目中当前存在的文件，不会删除知识库中已从类目移除的文档；同名文件重新上传可能生成新的文件 ID，也不会自动替换旧文档。需要删除时，先通过 deleteFile 删除数据集文件，再删除知识库中的对应文档；若只删知识库而保留数据集文件，下次按类目追加导入会将其重新导入。
4. **查询时机**：知识库没有进行中的导入任务时，查询任务状态接口会调用失败，应在提交任务后再查询。
5. **切片参数约束**：`overlapSize` 仅在 `length` 模式生效，按标题切分（`h1`~`h5`）时不生效；`regex` 模式必须提供 `separator`。

> **注意**：两个接口的参数命名风格不一致——提交接口请求体使用驼峰命名（`indexId`、`docIds`），查询接口 query string 使用下划线命名（`index_id`、`job_id`）；且同一任务 ID 在提交响应中叫 `ingestionId`，在查询请求中叫 `job_id`。集成时请勿混用。

## 错误码

两个接口共用以下错误码：

| HTTP 状态码 | 错误码（`code`） | 说明 |
| --- | --- | --- |
| 400 | `Index.InvalidParameter` | 请求参数无效：`Required parameter missing or invalid.` |
| 401 | `InvalidApiKey` | API Key 无效或缺失：`Invalid API-key provided.` |

排查问题时请提供响应中的 `request_id`。

## 来源文档

- [同步任务](../../raw/application-api-reference/rag-api/rag-api-sync-jobs.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-sync-jobs)
- [查询任务状态](../../raw/application-api-reference/rag-api/rag-api-sync-jobs/rag-api-get-sync-job-status.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-get-sync-job-status)
- [提交导入任务](../../raw/application-api-reference/rag-api/rag-api-sync-jobs/rag-api-submit-sync-job.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-submit-sync-job)


