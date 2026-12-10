# rag api rag api sync jobs

同步任务（Sync Jobs）用于向已创建的知识库追加导入文档，并跟踪导入任务的执行进度。它由两个接口组成：提交导入任务返回任务 ID（`ingestionId`），查询任务状态返回任务整体状态与每个文档的处理详情。本页汇总两个接口的参数、调用方式与常见坑点，接口清单见 [同步任务](../../raw/application-api-reference/rag-api/rag-api-sync-jobs.md)。

## 功能概览

| 接口 | 方法与路径 | 作用 |
| --- | --- | --- |
| [提交导入任务](../../raw/application-api-reference/rag-api/rag-api-sync-jobs/rag-api-submit-sync-job.md) | `POST /api/v1/indices/rag/index/job/create` | 向已有知识库追加导入文档，返回 `ingestionId` |
| [查询任务状态](../../raw/application-api-reference/rag-api/rag-api-sync-jobs/rag-api-get-sync-job-status.md) | `GET /api/v1/indices/rag/index_job/status` | 查询任务整体状态与逐文档处理结果，支持分页 |

两个接口均不涉及模型选择，切片策略通过请求体参数控制。

## 前提与调用地址

- 已获取 API Key 与业务空间 ID，并完成鉴权配置（参见 API 总览与鉴权说明）。
- `BASE_URL`：`https://{workspace_id}.cn-beijing.maas.aliyuncs.com`，`{workspace_id}` 为业务空间 ID。
- 请求头：`Authorization: Bearer $BAILIAN_API_KEY`；POST 请求需带 `Content-Type: application/json`。

## 提交导入任务

### 关键参数（请求体）

| 字段 | 必填 | 类型 | 说明 |
| --- | --- | --- | --- |
| `indexId` | 是 | string | 知识库 ID |
| `sourceType` | 否 | string | `DATA_CENTER_CATEGORY`（按类目，需 `categoryIds`）、`DATA_CENTER_FILE`（按文件，需 `docIds`）；不传则导入数据中心全部文件 |
| `categoryIds` | 条件必填 | array\<string\> | `sourceType=DATA_CENTER_CATEGORY` 时必填 |
| `docIds` | 条件必填 | array\<string\> | `sourceType=DATA_CENTER_FILE` 时必填，参数名固定为 `docIds` |
| `chunkMode` | 否 | string | `h1`~`h5`（按标题层级）、`length`（定长）、`page`（按页）、`regex`（正则） |
| `chunkSize` | 条件必填 | integer | 1~6000 字符；`length` 时必填，`h1`~`h5` 时可选（默认 500） |
| `overlapSize` | 否 | integer | 0~1024 字符，仅 `length` 生效 |
| `separator` | 条件必填 | string | 仅 `regex` 生效且必填 |
| `enableHeaders` | 否 | boolean | 是否启用标题提取，默认 `false` |

`chunkMode` 等切片参数只作用于本次导入的文件，与知识库创建时的全局配置相互独立。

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

成功返回 HTTP 200，`code=Success`、`status=SUCCESS`。`data` 中：

- `ingestionId`：导入任务 ID，用于后续查询状态；
- `pipelineId`：知识库 ID，对应查询接口的 `index_id`；
- `status`：提交后为 `PENDING`；
- `created_at` / `updated_at`：毫秒级 Unix 时间戳。

排查问题时请提供顶层 `request_id`。

## 查询任务状态

### 请求参数（query string）

| 参数 | 必填 | 类型 | 说明 |
| --- | --- | --- | --- |
| `index_id` | 是 | string | 知识库 ID，即创建/提交接口返回的 `pipelineId` |
| `job_id` | 是 | string | 导入任务 ID，即 `ingestionId`，也可从文档列表的 `ingestion_id` 获取 |
| `page_number` | 否 | integer | 页码，从 1 开始，默认 1 |
| `page_size` | 否 | integer | 每页文档数，默认 10 |

`index_id` 与 `job_id` 必须同时传入。

```bash
curl -G "$BASE_URL/api/v1/indices/rag/index_job/status" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -d "index_id=your-kb-id" \
  -d "job_id=your-job-id"
```

### 响应要点

`data` 主要字段：

- `ingestion_status`：`PENDING` / `RUNNING` / `COMPLETED`；`ingestion_message` 通常与之一致；
- `total_count`：任务涉及文档总数，任务进行中时可能为 0；
- `rows`：逐文档处理详情，结构与查询文档列表接口的 `rows` 一致；
- `started_at` / `ended_at` / `created_at` / `updated_at`：毫秒时间戳，进行中时 `ended_at` 为 `null`；
- `page_number` / `page_size`：分页信息。

`rows` 元素中判断单文档结果主要看 `code`（如 `FINISH`、`PARSE_FAILED`）、`status`（粗粒度状态）与 `message`；另有 `doc_id`、`doc_name`、`doc_type`、`size`、`ingestion_id`、`categoryId`/`categoryName`、`tags`、`dataSync`、`canDelete`、`meta_extract_info`、`gmt_modified` 等字段。

> **注意**：[查询任务状态](../../raw/application-api-reference/rag-api/rag-api-sync-jobs/rag-api-get-sync-job-status.md) 一方面说明“知识库没有进行中的导入任务时调用会失败”，另一方面其响应示例与状态枚举包含 `COMPLETED`（已结束任务）。实际行为以线上为准：建议在提交任务后立即调用并轮询，任务完成后如需确认结果，改用文档列表接口按 `ingestion_id` 核对。

## 典型使用流程

1. 调用 `POST /api/v1/indices/rag/index/job/create` 提交导入，记录 `data.ingestionId` 与 `data.pipelineId`。
2. 以 `index_id=pipelineId`、`job_id=ingestionId` 轮询 `GET /api/v1/indices/rag/index_job/status`。
3. `ingestion_status` 为 `COMPLETED` 后，遍历 `rows` 检查各文档 `code`，对 `PARSE_FAILED` 等失败项单独处理；文档较多时通过 `page_number` / `page_size` 分页拉取。

## 限制与注意事项

- **默认全量导入**：`sourceType` 不传时会导入整个数据中心的全部文件，生产环境务必显式指定 `DATA_CENTER_CATEGORY` 或 `DATA_CENTER_FILE`。
- **参数名易错**：按文件导入必须用 `docIds`，写成 `documentIds` / `fileIds` 会被服务端忽略，并返回 `Index.InvalidParameter`（提示 `Required parameter(dataSource.fileIds) missing`，报错文案与实际参数名不一致，勿被误导）。
- **切片参数组合约束**：`length` 必须给 `chunkSize`；`regex` 必须给 `separator`，否则报 `Separator can't be null`；`overlapSize` 在 `h1`~`h5` 模式下不生效；标题切分最深支持 `h5`。
- **追加语义，不做同步删除**：按类目导入只导入类目中当前存在的文件，不会删除知识库中已从类目移除的文档；同名文件重新上传可能生成新的文件 ID，不会自动替换旧文档。
- **正确的删除顺序**：先通过 deleteFile 删除数据集文件，再删除知识库中的对应文档。若只删知识库文档而保留数据集文件，下次按类目追加导入会把它重新导入。
- **进行中统计不可靠**：任务运行期间 `total_count` 可能为 0，`ended_at` 为 `null`，不要据此判定任务失败。

## 错误码

两个接口共用以下常见错误：

| HTTP 状态码 | `code` | 说明 |
| --- | --- | --- |
| 400 | `Index.InvalidParameter` | 请求参数无效：`Required parameter missing or invalid.` |
| 401 | `InvalidApiKey` | API Key 无效或缺失：`Invalid API-key provided.` |

完整参数表与响应示例见 [提交导入任务](../../raw/application-api-reference/rag-api/rag-api-sync-jobs/rag-api-submit-sync-job.md) 与 [查询任务状态](../../raw/application-api-reference/rag-api/rag-api-sync-jobs/rag-api-get-sync-job-status.md)。

## 来源文档

- [同步任务](../../raw/application-api-reference/rag-api/rag-api-sync-jobs.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-sync-jobs)
- [提交导入任务](../../raw/application-api-reference/rag-api/rag-api-sync-jobs/rag-api-submit-sync-job.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-submit-sync-job)
- [查询任务状态](../../raw/application-api-reference/rag-api/rag-api-sync-jobs/rag-api-get-sync-job-status.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-get-sync-job-status)


