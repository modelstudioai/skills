# rag api rag api sync jobs

同步任务（Sync Jobs）用于向**已创建的知识库**追加导入数据中心（Data Center）中的文档，并跟踪导入进度。它由两个接口组成：提交导入任务返回 `ingestionId`，查询任务状态返回任务整体状态与逐文档处理详情。整体流程为「提交 → 轮询 → 完成」，切片策略可在提交时按本次导入单独覆盖。

## 功能与接口一览

[同步任务](../../raw/application-api-reference/rag-api/rag-api-sync-jobs.md) 目录下包含两个接口：

| 接口 | 方法与路径 | 作用 |
| --- | --- | --- |
| 提交导入任务 | `POST /api/v1/indices/rag/index/job/create` | 向知识库追加导入文档，返回 `ingestionId` |
| 查询任务状态 | `GET /api/v1/indices/rag/index_job/status` | 查询任务状态与文档处理详情（支持分页） |

两个接口共用同一 `BASE_URL`：`https://{workspace_id}.cn-beijing.maas.aliyuncs.com`，鉴权头为 `Authorization: Bearer $BAILIAN_API_KEY`。调用前需已获取 API Key 与业务空间 ID。

## 提交导入任务

详见 [提交导入任务](../../raw/application-api-reference/rag-api/rag-api-sync-jobs/rag-api-submit-sync-job.md)。

### 数据来源参数

| 字段 | 必填 | 类型 | 说明 |
| --- | --- | --- | --- |
| `indexId` | 是 | string | 知识库 ID |
| `sourceType` | 否 | string | `DATA_CENTER_CATEGORY`（按类目）/ `DATA_CENTER_FILE`（按文件） |
| `categoryIds` | 条件必填 | array\<string\> | `sourceType=DATA_CENTER_CATEGORY` 时必填 |
| `docIds` | 条件必填 | array\<string\> | `sourceType=DATA_CENTER_FILE` 时必填 |

> **注意**：`sourceType` 不传时，默认导入**整个数据中心的全部文件**，生产环境请显式指定，避免误导入。

> **注意**：参数名必须是 `docIds`，不是 `documentIds` 或 `fileIds`。传错名称时服务端会忽略该参数并返回 `Index.InvalidParameter`，但错误信息为 `Required parameter(dataSource.fileIds) missing`——报错文案中的 `fileIds` 与实际参数名不一致，以文档中的 `docIds` 为准。

### 切片参数（本次导入生效，独立于知识库全局配置）

| 字段 | 类型 | 取值 / 约束 |
| --- | --- | --- |
| `chunkMode` | string | `h1`~`h5`（按对应层级标题切分）、`length`（固定长度）、`page`（按页）、`regex`（正则） |
| `chunkSize` | integer | 1~6000 字符。`length` 时必填；`h1`~`h5` 时可选，未传默认 500 |
| `overlapSize` | integer | 0~1024 字符。**仅 `length` 生效**，按标题切分时不生效 |
| `separator` | string | 仅 `regex` 生效，且 `regex` 时必填，否则报 `Separator can't be null` |
| `enableHeaders` | boolean | 是否启用标题提取，默认 `false` |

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

成功返回 200，关键字段在 `data` 中：

- `pipelineId`：知识库 ID（后续查询的 `index_id`）
- `ingestionId`：导入任务 ID（后续查询的 `job_id`）
- `status`：提交后为 `PENDING`

## 查询任务状态

详见 [查询任务状态](../../raw/application-api-reference/rag-api/rag-api-sync-jobs/rag-api-get-sync-job-status.md)。参数通过 query string 传递：

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| `index_id` | 是 | 知识库 ID，即提交响应的 `data.pipelineId` |
| `job_id` | 是 | 导入任务 ID，即 `ingestionId`，也可从文档列表的 `ingestion_id` 获取 |
| `page_number` | 否 | 页码，从 1 开始，默认 1 |
| `page_size` | 否 | 每页文档数，默认 10 |

`index_id` 与 `job_id` **必须同时传入**。

```bash
curl -G "$BASE_URL/api/v1/indices/rag/index_job/status" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -d "index_id=your-kb-id" \
  -d "job_id=your-job-id"
```

### 响应要点

- `data.ingestion_status`：`PENDING` / `RUNNING` / `COMPLETED`
- `data.total_count`：任务涉及文档总数，**任务进行中时可能为 0**，不要据此判断任务为空
- `data.rows[]`：逐文档详情，结构与文档列表接口的 `rows` 一致；`code` 为细粒度状态（如 `FINISH`、`PARSE_FAILED`），`status` 为粗粒度状态，`message` 为描述
- `data.ended_at`：进行中时为 `null`；所有时间字段均为毫秒级 Unix 时间戳

轮询建议：以 `ingestion_status == COMPLETED` 作为终止条件，再遍历 `rows` 检查是否存在 `PARSE_FAILED` 等失败文档——任务整体完成不代表每个文档都成功。

## 使用方式（典型流程）

1. 调用创建知识库接口，记录 `pipelineId`。
2. 调用 `POST /index/job/create` 提交导入，记录 `ingestionId`。
3. 以固定间隔轮询 `GET /index_job/status`，直到 `ingestion_status` 为 `COMPLETED`。
4. 检查 `rows` 中各文档的 `code` / `message`，对失败文档单独处理；文档较多时用 `page_number` / `page_size` 分页拉取。

## 限制与注意事项

- **追加语义，非同步覆盖**：按类目导入只导入类目中**当前存在**的文件，不会删除知识库中已从类目移除的文档。同名文件重新上传可能生成新的文件 ID，也不会自动替换旧文档。
- **删除顺序**：需先通过 `deleteFile` 删除数据集文件，再删除知识库中的对应文档。若只删知识库而保留数据集文件，下次按类目追加导入会将其重新导入。
- **无进行中任务时查询会失败**：文档明确说明知识库没有进行中的导入任务时调用查询接口会失败，建议在提交导入任务后调用。

> **注意**：[查询任务状态](../../raw/application-api-reference/rag-api/rag-api-sync-jobs/rag-api-get-sync-job-status.md) 一方面声明「无进行中任务时调用失败」，另一方面响应示例给出的是 `COMPLETED` 状态。二者存在冲突，实际能否查询历史已完成任务请以线上行为为准；实现轮询时应对查询失败做容错，不要仅因单次查询报错就判定导入失败。

- **参数命名不一致**：提交接口用驼峰（`indexId`、`docIds`），查询接口用下划线（`index_id`、`job_id`），且 `indexId` ↔ `pipelineId` ↔ `index_id` 指向同一知识库 ID，注意区分。
- **切片参数条件依赖**：`length` 缺 `chunkSize`、`regex` 缺 `separator` 均会返回 `Index.InvalidParameter`；`overlapSize` 在标题切分模式下静默失效。

## 错误码

两个接口共用以下错误码：

| HTTP 状态码 | `code` | 说明 |
| --- | --- | --- |
| 400 | `Index.InvalidParameter` | 请求参数无效：`Required parameter missing or invalid.` |
| 401 | `InvalidApiKey` | API Key 无效或缺失：`Invalid API-key provided.` |

排查问题时请提供响应中的 `request_id`。

## 来源文档

- [同步任务](../../raw/application-api-reference/rag-api/rag-api-sync-jobs.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-sync-jobs)
- [提交导入任务](../../raw/application-api-reference/rag-api/rag-api-sync-jobs/rag-api-submit-sync-job.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-submit-sync-job)
- [查询任务状态](../../raw/application-api-reference/rag-api/rag-api-sync-jobs/rag-api-get-sync-job-status.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-get-sync-job-status)


