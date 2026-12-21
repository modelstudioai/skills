---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-sync-jobs
---

# 追加文档与查询导入进度

将文档追加到已有知识库，检查任务及文件处理状态，并复查检索。

[提交任务](rag-api-sync-jobs/rag-api-submit-sync-job.md) · [查询进度](rag-api-sync-jobs/rag-api-get-sync-job-status.md) · [核对文档](rag-api-documents/rag-api-list-documents.md)

已有知识库时，提交导入任务并保存任务 ID。任务提交成功后还需检查每份文档的处理结果。 将 `data.ingestionId` 作为 `job_id`，用 `data.pipelineId` 作为 `index_id`。

| 要完成的任务 | 从这里开始 |
| --- | --- |
| 查目标库和已解析的源文件 | [查询知识库列表](rag-api-knowledge-base/rag-api-list-indices.md) → [查询源文件和解析状态](rag-api-data-import/rag-api-describe-file.md) |
| 追加文档并查询进度 | [向已有知识库追加文档](rag-api-sync-jobs/rag-api-submit-sync-job.md) → [查询导入任务和文档状态](rag-api-sync-jobs/rag-api-get-sync-job-status.md) |
| 核对文档、切片与检索结果 | [查询库内文档详情](rag-api-documents/rag-api-list-file-details.md) → [查询切片列表](rag-api-chunks/rag-api-list-chunks.md) → [单库检索（Retrieve）](knowledge/rag-api-retrieve.md) |

需要定期从外部来源更新文件时，参见[设置定时同步并验证更新](../../application-user-guide/agent-context/knowledge-base/data-connection-overview/data-sync-guide.md)。
