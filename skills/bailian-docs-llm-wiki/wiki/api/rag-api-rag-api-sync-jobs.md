# rag api rag api sync jobs

百炼 RAG API 提供同步任务接口，用于向已创建的知识库追加导入文档并跟踪处理进度。该功能包含提交导入任务和查询任务状态两个核心步骤，支持按类目或文件粒度进行数据同步，并允许自定义切片策略。开发者需先获取 `ingestionId`，再通过轮询查询接口确认文档索引构建是否完成。

## 核心功能与流程

同步任务主要解决知识库增量更新的需求，其标准工作流如下：

1.  **提交导入任务**：调用 [提交导入任务](../../raw/application-api-reference/rag-api/rag-api-sync-jobs/rag-api-submit-sync-job.md) 接口，指定知识库 ID 和数据源（类目或文件），系统返回唯一的 `ingestionId`。
2.  **查询任务状态**：使用上一步获得的 `ingestionId` 和知识库 `index_id`，调用 [查询任务状态](../../raw/application-api-reference/rag-api/rag-api-sync-jobs/rag-api-get-sync-job-status.md) 接口，轮询直至任务状态变为 `COMPLETED`。

> **注意**：[同步任务](../../raw/application-api-reference/rag-api/rag-api-sync-jobs.md) 仅负责“追加”导入。若需删除旧文档或替换同名文件，必须显式调用删除接口，否则新导入不会自动覆盖旧数据。

## 关键参数说明

### 提交导入任务 (POST `/api/v1/indices/rag/index/job/create`)

| 参数 | 必填 | 类型 | 说明 |
| :--- | :--- | :--- | :--- |
| `indexId` | 是 | string | 目标知识库 ID。 |
| `sourceType` | 否 | string | 数据来源类型。<br>`DATA_CENTER_CATEGORY`: 按类目导入（需传 `categoryIds`）。<br>`DATA_CENTER_FILE`: 按文件导入（需传 `docIds`）。<br>**默认行为**：若不传此参数，将导入整个数据中心的全部文件，请谨慎使用。 |
| `categoryIds` | 条件必填 | array | 当 `sourceType` 为 `DATA_CENTER_CATEGORY` 时必填。 |
| `docIds` | 条件必填 | array | 当 `sourceType` 为 `DATA_CENTER_FILE` 时必填。<br>**易错点**：参数名必须是 `docIds` 或 `fileIds`，传错名称（如 `documentIds`）会导致服务端忽略该参数并报错。 |
| `chunkMode` | 否 | string | 本次导入文件的独立切片模式，覆盖知识库全局配置。<br>可选值：`h1`~`h5`（按标题层级）、`length`（固定长度）、`page`（按页）、`regex`（正则）。 |
| `chunkSize` | 条件必填 | integer | 切片大小（字符数，1~6000）。<br>当 `chunkMode` 为 `length` 时必填；为 `h1`~`h5` 时可选（默认 500）。 |
| `overlapSize` | 否 | integer | 切片重叠大小（0~1024）。仅当 `chunkMode` 为 `length` 时生效。 |
| `separator` | 条件必填 | string | 切片分隔符。仅当 `chunkMode` 为 `regex` 时必填。 |

### 查询任务状态 (GET `/api/v1/indices/rag/index_job/status`)

| 参数 | 必填 | 类型 | 说明 |
| :--- | :--- | :--- | :--- |
| `index_id` | 是 | string | 知识库 ID。 |
| `job_id` | 是 | string | 导入任务 ID（即提交接口返回的 `ingestionId`）。<br>**约束**：`index_id` 和 `job_id` 必须同时传入。 |
| `page_number` | 否 | integer | 分页页码，默认 1。 |
| `page_size` | 否 | integer | 每页文档数量，默认 10。 |

## 使用方式示例

### 1. 提交按类目导入的任务

```bash
curl -X POST "$BASE_URL/api/v1/indices/rag/index/job/create" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "indexId": "your-kb-id",
    "sourceType": "DATA_CENTER_CATEGORY",
    "categoryIds": ["your-category-id"],
    "chunkMode": "h2",
    "chunkSize": 800
  }'
```

*   `$BASE_URL` 格式为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com`。
*   成功响应中 `data.ingestionId` 即为后续查询所需的任务 ID。

### 2. 查询任务执行进度

```bash
curl -G "$BASE_URL/api/v1/indices/rag/index_job/status" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -d "index_id=your-kb-id" \
  -d "job_id=your-ingestion-id"
```

*   检查响应中的 `data.ingestion_status` 字段。
*   状态流转通常为：`PENDING` -> `RUNNING` -> `COMPLETED`。
*   `data.rows` 数组包含每个文档的详细处理结果（如 `FINISH`, `PARSE_FAILED`）。

## 限制与注意事项

1.  **非幂等性与删除逻辑**：
    *   按类目追加导入只导入当前存在的文件，**不会**删除知识库中已从类目移除的文档。
    *   同名文件重新上传会生成新的文件 ID，**不会**自动替换知识库中的旧文档。
    *   若需彻底清理，必须先通过 `deleteFile` 删除数据集源文件，再通过 `deleteDocument` 删除知识库索引，否则下次按类目导入时会再次引入这些文件。

2.  **查询时机**：
    *   当知识库没有进行中的导入任务时，调用查询状态接口可能会失败。建议在成功提交任务后立即开始轮询。

3.  **参数命名陷阱**：
    *   在提交任务时，文件 ID 列表的参数名严格区分大小写且不支持别名混淆。务必使用 `docIds` 或 `fileIds`，避免使用 `documentIds`，否则将触发 `Index.InvalidParameter` 错误。

4.  **切片配置独立性**：
    *   提交任务时指定的 `chunkMode`、`chunkSize` 等参数仅对本次导入的文件生效，不影响知识库中已有的其他文档，也不改变知识库的全局默认配置。

## 来源文档

- [同步任务](../../raw/application-api-reference/rag-api/rag-api-sync-jobs.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-sync-jobs)
- [提交导入任务](../../raw/application-api-reference/rag-api/rag-api-sync-jobs/rag-api-submit-sync-job.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-submit-sync-job)
- [查询任务状态](../../raw/application-api-reference/rag-api/rag-api-sync-jobs/rag-api-get-sync-job-status.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-get-sync-job-status)


