# rag api rag api sync jobs

RAG API 同步任务接口用于向已创建的知识库追加导入文档，并跟踪导入任务的执行进度。该功能包含提交导入任务和查询任务状态两个核心步骤，支持按类目或文件粒度进行数据同步，允许开发者灵活控制切片策略以优化检索效果。

## 核心功能与流程

同步任务的工作流分为两步：首先调用 [提交导入任务](../../raw/application-api-reference/rag-api/rag-api-sync-jobs/rag-api-submit-sync-job.md) 接口发起数据导入请求，获取 `ingestionId`；随后通过 [查询任务状态](../../raw/application-api-reference/rag-api/rag-api-sync-jobs/rag-api-get-sync-job-status.md) 接口轮询任务执行情况，直至状态变为 `COMPLETED`。

### 1. 提交导入任务

**接口地址**：`POST /api/v1/indices/rag/index/job/create`

此接口用于触发知识库的数据更新。关键参数包括：
*   **indexId**（必填）：目标知识库 ID。
*   **sourceType**：数据来源类型。
    *   `DATA_CENTER_CATEGORY`：按类目导入，需配合 `categoryIds`。
    *   `DATA_CENTER_FILE`：按文件导入，需配合 `docIds`。
    *   *注意*：若不传此参数，默认导入整个数据中心的全部文件，请谨慎使用。
*   **chunkMode**：切片模式，支持 `h1`~`h5`（按标题层级）、`length`（固定长度）、`page`（按页）、`regex`（正则）。此配置独立于知识库全局设置，仅对本次导入生效。
*   **chunkSize** & **overlapSize**：当 `chunkMode` 为 `length` 时，需指定切片大小（1~6000字符）和重叠大小（0~1024字符）。

> **注意**：在按文件导入时，参数名必须严格使用 `docIds`。若错误使用 `documentIds` 或 `fileIds`，服务端将忽略该参数并返回 `Index.InvalidParameter` 错误。此外，同名文件重新上传会生成新的文件 ID，不会自动替换旧文档，如需替换请先删除原数据集文件和知识库文档。

### 2. 查询任务状态

**接口地址**：`GET /api/v1/indices/rag/index_job/status`

此接口用于监控导入进度。必须同时传入 `index_id` 和 `job_id`（即提交任务返回的 `ingestionId`）。

响应中的关键字段包括：
*   **ingestion_status**：任务整体状态，枚举值为 `PENDING`（等待中）、`RUNNING`（进行中）、`COMPLETED`（已完成）。
*   **rows**：包含每个文档的处理详情，如 `doc_id`、`status`（如 `FINISH`、`PARSE_FAILED`）及 `message`。
*   **total_count**：任务涉及的文档总数。

> **注意**：当知识库没有进行中的导入任务时，调用查询接口可能会失败。建议在成功提交导入任务后立即开始轮询查询状态。

## 限制与注意事项

1.  **鉴权要求**：所有接口均需携带有效的 API Key 和业务空间 ID，具体配置参见 [API 总览](../../raw/application-api-reference/rag-api/rag-api-overview.md)。
2.  **数据一致性**：按类目追加导入仅处理当前存在的文件，不会自动删除已从类目移除但仍在知识库中的文档。
3.  **分页查询**：若单次导入文档数量较多，查询状态接口支持通过 `page_number` 和 `page_size` 进行分页获取详细结果。
4.  **错误排查**：遇到 `400 Index.InvalidParameter` 或 `401 InvalidApiKey` 错误时，请检查参数名称拼写、必填项是否缺失以及 API Key 的有效性。

## 来源文档

- [同步任务](../../raw/application-api-reference/rag-api/rag-api-sync-jobs.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-sync-jobs)
- [提交导入任务](../../raw/application-api-reference/rag-api/rag-api-sync-jobs/rag-api-submit-sync-job.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-submit-sync-job)
- [查询任务状态](../../raw/application-api-reference/rag-api/rag-api-sync-jobs/rag-api-get-sync-job-status.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-get-sync-job-status)


