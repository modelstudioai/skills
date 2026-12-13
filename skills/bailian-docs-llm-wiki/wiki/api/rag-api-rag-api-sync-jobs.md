# rag api rag api sync jobs

同步任务（Sync Jobs）用于向已创建的知识库追加导入数据中心中的文档，并跟踪导入任务的执行进度。整个流程由两个接口组成：先调用「提交导入任务」拿到 `ingestionId`，再用该 ID 轮询「查询任务状态」获取任务整体状态与每个文档的处理详情。本页汇总两个接口的参数、切片策略、状态字段与常见坑点，接口目录见 [同步任务](../../raw/application-api-reference/rag-api/rag-api-sync-jobs.md)。

## 接口一览

| 功能 | 方法与路径 | 关键返回 |
| --- | --- | --- |
| 提交导入任务 | `POST /api/v1/indices/rag/index/job/create` | `data.ingestionId`、`data.status`（`PENDING`） |
| 查询任务状态 | `GET /api/v1/indices/rag/index_job/status` | `data.ingestion_status`、`data.rows[]` |

## 前提与调用约定

- 已获取 API Key 与业务空间 ID，并完成鉴权配置（参见 RAG API 总览与鉴权说明）。
- `BASE_URL` 为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com`，`{workspace_id}` 为业务空间 ID。
- 请求头：`Authorization: Bearer $BAILIAN_API_KEY`；POST 请求需带 `Content-Type: application/json`。
- 两个接口的公共响应字段一致：`code`（成功为 `Success`）、`status_code`、`request_id`、`success`、`message`、`status`（`SUCCESS` / `FAILED`）、`data`。排查问题时请提供 `request_id`。

## 提交导入任务

详见 [提交导入任务](../../raw/application-api-reference/rag-api/rag-api-sync-jobs/rag-api-submit-sync-job.md)。

### 请求体参数

| 字段 | 必填 | 类型 | 说明 |
| --- | --- | --- | --- |
| `indexId` | 是 | string | 知识库 ID |
| `sourceType` | 否 | string | `DATA_CENTER_CATEGORY`（按类目导入，需 `categoryIds`）、`DATA_CENTER_FILE`（按文件导入，需 `docIds`）。**不传则导入整个数据中心的全部文件** |
| `categoryIds` | 否 | array\<string\> | 类目 ID 列表，`sourceType=DATA_CENTER_CATEGORY` 时必填 |
| `docIds` | 否 | array\<string\> | 文件 ID 列表，`sourceType=DATA_CENTER_FILE` 时必填 |
| `chunkMode` | 否 | string | 本次导入的切片模式，独立于知识库创建时的全局配置 |
| `chunkSize` | 否 | integer | 切片大小（字符数），1~6000 |
| `overlapSize` | 否 | integer | 切片重叠大小（字符数），0~1024 |
| `separator` | 否 | string | 切片分隔符，`chunkMode=regex` 时必填 |
| `enableHeaders` | 否 | boolean | 是否启用标题提取，默认 `false` |

### 切片模式与参数生效关系

| `chunkMode` | 含义 | `chunkSize` | `overlapSize` | `separator` |
| --- | --- | --- | --- | --- |
| `h1`~`h5` | 按一至五级标题切分 | 可选，未传默认 500 | 不生效 | 不生效 |
| `length` | 按固定长度切分 | **必填** | 生效 | 不生效 |
| `page` | 按页切分 | — | — | — |
| `regex` | 按自定义正则切分 | — | — | **必填** |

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

### 响应 data 字段

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `pipelineId` | string | 知识库 ID |
| `ingestionId` | string | 导入任务 ID，用于后续查询状态 |
| `status` | string | 任务状态，提交后为 `PENDING` |
| `created_at` / `updated_at` | integer | 毫秒级 Unix 时间戳 |

## 查询任务状态

详见 [查询任务状态](../../raw/application-api-reference/rag-api/rag-api-sync-jobs/rag-api-get-sync-job-status.md)。

### 请求参数（query string）

| 参数 | 必填 | 类型 | 说明 |
| --- | --- | --- | --- |
| `index_id` | 是 | string | 知识库 ID，对应创建知识库返回的 `data.pipelineId` |
| `job_id` | 是 | string | 导入任务 ID，即提交接口返回的 `ingestionId`，也可从文档列表的 `ingestion_id` 获取 |
| `page_number` | 否 | integer | 页码，从 1 开始，默认 1 |
| `page_size` | 否 | integer | 每页文档数，默认 10 |

`index_id` 与 `job_id` 必须同时传入，缺一返回 `Index.InvalidParameter`。

```bash
curl -G "$BASE_URL/api/v1/indices/rag/index_job/status" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -d "index_id=your-kb-id" \
  -d "job_id=your-job-id"
```

### data 主要字段

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `id` | string | 导入任务 ID |
| `ingestion_status` | string | 任务整体状态：`PENDING` / `RUNNING` / `COMPLETED` |
| `ingestion_message` | string | 状态描述，通常与 `ingestion_status` 一致 |
| `total_count` | integer | 任务涉及的文档总数，进行中时可能为 0 |
| `rows` | array | 每个文档的处理详情，结构同文档列表接口的 `rows` |
| `page_number` / `page_size` | integer | 分页信息 |
| `started_at` / `ended_at` | integer | 开始/结束时间（毫秒时间戳），进行中时 `ended_at` 为 `null` |
| `created_at` / `updated_at` | integer | 创建/最后更新时间（毫秒时间戳） |

### rows 元素常用字段

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `doc_id` / `doc_name` / `doc_type` | string | 文档 ID、名称、类型 |
| `code` | string | 细粒度状态码，如 `FINISH`、`PARSE_FAILED` |
| `status` / `message` | string | 粗粒度状态与描述 |
| `size` | integer | 文件大小（字节） |
| `ingestion_id` | string | 所属导入任务 ID |
| `connectorId` / `categoryId` / `categoryName` | string | 数据集 ID（未使用数据集时为空串）、类目 ID 与名称 |
| `tags` | string | 文件标签，逗号分隔 |
| `dataSync` / `canDelete` | boolean | 是否参与数据同步、是否可删除 |
| `source_id` | string | 文件来源标识 |
| `gmt_modified` | integer | 最后修改时间（毫秒时间戳） |
| `meta_extract_info` | array | 元数据抽取结果 |

判断任务是否结束：以 `ingestion_status == COMPLETED` 为准；单个文档是否成功以 `rows[].code == FINISH` 为准，`PARSE_FAILED` 等表示该文档解析失败，需检查 `message`。

## 典型调用流程

1. `POST /api/v1/indices/rag/index/job/create` 提交导入，记录 `data.ingestionId` 与 `data.pipelineId`。
2. 以固定间隔轮询 `GET /api/v1/indices/rag/index_job/status`（同时传 `index_id`、`job_id`）。
3. `ingestion_status` 变为 `COMPLETED` 后，遍历 `rows` 检查各文档 `code`；文档较多时用 `page_number` / `page_size` 分页拉取。

## 限制与注意事项

- **参数名易错**：按文件导入必须使用 `docIds`，写成 `documentIds` 或 `fileIds` 会被服务端忽略，并返回 `Index.InvalidParameter`（`Required parameter(dataSource.fileIds) missing`）。
- **省略 `sourceType` 风险高**：不传该参数会导入整个数据中心的全部文件，生产环境建议显式指定 `DATA_CENTER_CATEGORY` 或 `DATA_CENTER_FILE`。
- **切片参数校验**：`chunkMode=length` 未传 `chunkSize`、`chunkMode=regex` 未传 `separator`（`Separator can't be null`）均会返回 `Index.InvalidParameter`；`overlapSize` 在标题切分模式下不生效。
- **追加导入不做删除与替换**：按类目导入只导入类目中当前存在的文件，不会删除知识库中已从类目移除的文档；同名文件重新上传可能生成新的文件 ID，也不会自动替换旧文档。需要清理时，先通过 deleteFile 删除数据集文件，再删除知识库中的对应文档；若只删知识库而保留数据集文件，下次按类目追加导入会重新导入。
- **分页与计数**：任务进行中 `total_count` 可能为 0，`ended_at` 为 `null`，不要据此判定任务失败。

> **注意**：[查询任务状态](../../raw/application-api-reference/rag-api/rag-api-sync-jobs/rag-api-get-sync-job-status.md) 中说明「当知识库没有进行中的导入任务时，调用会失败」，但同文档的响应示例返回的是已完成任务（`ingestion_status: COMPLETED`）。实际实现中建议：任务提交后立即开始轮询，并对查询失败做重试与容错，不要仅依赖「无进行中任务即报错」这一描述来判断任务是否结束。

## 错误码

两个接口共用以下错误码：

| HTTP 状态码 | `code` | 说明 |
| --- | --- | --- |
| 400 | `Index.InvalidParameter` | 请求参数无效：`Required parameter missing or invalid.` |
| 401 | `InvalidApiKey` | API Key 无效或缺失：`Invalid API-key provided.` |

## 来源文档

- [提交导入任务](../../raw/application-api-reference/rag-api/rag-api-sync-jobs/rag-api-submit-sync-job.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-submit-sync-job)
- [查询任务状态](../../raw/application-api-reference/rag-api/rag-api-sync-jobs/rag-api-get-sync-job-status.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-get-sync-job-status)
- [同步任务](../../raw/application-api-reference/rag-api/rag-api-sync-jobs.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-sync-jobs)


