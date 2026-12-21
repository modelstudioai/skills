---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-rate-limits
---

# 限流

RAG API 各接口的请求频率限制与超限处理建议。

[知识库管理](#h-ragapi-ratelimit-kb) · [数据导入](#h-ragapi-ratelimit-import) · [检索与问答](#h-ragapi-ratelimit-qa) · [超限处理](#h-ragapi-ratelimit-handling)

为保障服务稳定性，各接口设有请求频率限制。知识库管理和数据导入接口按 QPS（每秒请求数）限流；知识检索与问答接口按实例绑定的知识库并发能力限流。超出限制时返回 HTTP `429 Too Many Requests`。

<a id="知识库管理接口"></a>

<a id="h-ragapi-ratelimit-kb"></a>

## 知识库管理接口

下表使用相对于 `/api/v1/indices` 的路径。例如，查询切片使用 `POST /api/v1/indices/rag/index/chunklist`。

| 接口 | 端点 | QPS 上限 |
| --- | --- | --- |
| [单库检索（Retrieve）](knowledge/rag-api-retrieve.md) | `/rag/index/retrieve` | 2,000 |
| [查询任务状态](rag-api-sync-jobs/rag-api-get-sync-job-status.md) | `/rag/index_job/status` | 20 |
| [查询文档列表](rag-api-documents/rag-api-list-documents.md) | `/rag/index/files` | 15 |
| [查询文件详情](rag-api-documents/rag-api-list-file-details.md) | `/rag/list/index/file/details` | 10 |
| [创建知识库并导入](rag-api-knowledge-base/rag-api-create-index.md) | `/rag/index/create_v2` | 10 |
| [提交导入任务](rag-api-sync-jobs/rag-api-submit-sync-job.md) | `/rag/index/job/create` | 10 |
| [查询知识库列表](rag-api-knowledge-base/rag-api-list-indices.md) | `/rag/index/list` | 10 |
| [更新知识库](rag-api-knowledge-base/rag-api-update-index.md) | `/rag/index/update` | 10 |
| [删除知识库](rag-api-knowledge-base/rag-api-delete-index.md) | `/rag/index/delete` | 10 |
| [删除文档](rag-api-documents/rag-api-delete-document.md) | `/rag/index/delete_file` | 10 |
| [查询切片列表](rag-api-chunks/rag-api-list-chunks.md) | `/rag/index/chunklist` | 10 |
| [更新切片](rag-api-chunks/rag-api-update-chunk.md) | `/rag/index/chunk/update` | 10 |
| [删除切片](rag-api-chunks/rag-api-delete-chunk.md) | `/rag/index/chunk/delete` | 10 |
| [获取监控数据](rag-api-knowledge-base/rag-api-get-index-monitor.md) | `/rag/index/monitor` | 1 |

<a id="数据导入接口"></a>

<a id="h-ragapi-ratelimit-import"></a>

## 数据导入接口

| 接口 | 端点 | QPS 上限 |
| --- | --- | --- |
| [查询文件详情](rag-api-data-import/rag-api-describe-file.md) | `/describeFile` | 10 |
| [删除文件](rag-api-data-import/rag-api-delete-file.md) | `/deleteFile` | 10 |
| [申请上传租约](rag-api-data-import/rag-api-upload-lease.md) | `/applyFileUploadLease` | 10 |
| [注册文件](rag-api-data-import/rag-api-add-file.md) | `/addFile` | 10 |
| [查询类目列表](rag-api-data-import/rag-api-list-category.md) | `/listCategory` | 5 |
| [新增类目](rag-api-data-import/rag-api-add-category.md) | `/addCategory` | 5 |
| [删除类目](rag-api-data-import/rag-api-delete-category.md) | `/deleteCategory` | 5 |
| [查询文件列表](rag-api-data-import/rag-api-list-file.md) | `/listFile` | 5 |
| [查询数据集](rag-api-data-import/rag-api-get-connector.md) | `/getConnector` | 5 |
| [批量更新标签](rag-api-data-import/rag-api-batch-update-tag.md) | `/batchUpdateFileTag` | 5 |
| [新增数据集](rag-api-data-import/rag-api-add-connector.md) | `/addConnector` | 2 |
| [OSS 批量导入](rag-api-data-import/rag-api-oss-import.md) | `/addFilesFromAuthorizedOss` | 5 |

<a id="知识检索与问答"></a>

<a id="h-ragapi-ratelimit-qa"></a>

## 知识检索与问答

知识检索与问答接口按实例绑定的知识库（pipeline）维度限流。实例绑定多个知识库时，取绑定知识库中最低的并发能力。触发限流时返回 HTTP 429，错误码 `THROTTLING.pipelineQPSLimit`，报错信息会指向触发限流的知识库 ID。

除知识库维度的限流外，知识检索与问答接口还会按用户维度限流：同一业务空间内，发起请求的用户数量超过上限时同样返回 HTTP 429，错误码 `PreCheckError.RateLimitExceeded`，需要稍后重试。该限制用于避免单个业务空间内过多用户同时调用影响限流统计口径（社区版实例不适用此限制）。

| 接口 | 端点 | 限流规则 |
| --- | --- | --- |
| [知识检索](knowledge/knowledgesearch.md) | `/knowledge/search` | 按实例绑定知识库的最低并发能力限流 |
| [知识问答](knowledge/knowledgechat.md) | `/knowledge/chat` | 按实例绑定知识库的最低并发能力限流 |

知识库并发能力：

| 知识库规格 | 并发能力 | 说明 |
| --- | --- | --- |
| 标准版 | 1 QPS（固定值） | 接口表现为每 10 秒最多 10 次请求 |
| 旗舰版 | 1 RCU = 50 QPS | 按知识库配置的 RCU 计算，可配置 1–200 RCU |
| 企业版 | 1 RCU = 50 QPS | 按知识库配置的 RCU 计算，可配置 1–200 RCU |

示例：

-   实例仅绑定标准版知识库：每 10 秒最多 10 次请求。
-   实例同时绑定标准版和旗舰版或企业版知识库：按标准版限流，即每 10 秒最多 10 次请求。
-   实例绑定 1 RCU 的旗舰版知识库和 2 RCU 的企业版知识库：按 1 RCU 限流，即 50 QPS。

<a id="超限处理"></a>

<a id="h-ragapi-ratelimit-handling"></a>

## 超限处理

触发限流时，接口返回：

<a id="code-block"></a>

```json
{
  "code": "Throttling",
  "status_code": 429,
  "message": "Requests rate limit exceeded, please try again later.",
  "request_id": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"
}
```

**建议：**

-   收到 429 后，使用指数退避策略重试（如间隔 1s → 2s → 4s）
-   批量操作控制并发数，避免瞬时突发
-   监控数据等低 QPS 接口，建议客户端缓存结果，减少调用频率

> **重要**
>
> 如果当前限额无法满足业务需求，请通过工单申请提升配额。
