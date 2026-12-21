---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-get-sync-job-status
---

# 查询导入任务和文档状态

查询指定导入任务的执行状态和文档处理详情。index\_id 和 job\_id 必须同时传入。

任务 ID 来自[建库导入](../rag-api-knowledge-base/rag-api-create-index.md)或[追加文档](rag-api-submit-sync-job.md)。检查任务状态后，再核对每条记录和[库内文档详情](../rag-api-documents/rag-api-list-file-details.md)。

请在[提交导入任务](rag-api-submit-sync-job.md)后，用返回的任务 ID 查询。没有可查询的导入任务时，请求会失败。

<a id="请求"></a>

<a id="h-ragapi-get-sync-job-status-endpoint"></a>

## 请求

GET`https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index_job/status`

<a id="h-ragapi-get-sync-job-status-prereq"></a>

已获取 API Key 和业务空间 ID，并完成鉴权配置，详见[API 总览](../rag-api-overview.md)与[鉴权说明](../rag-api-authentication.md)。

[查询参数](#h-ragapi-get-sync-job-status-req) · [请求示例](#h-ragapi-get-sync-job-status-eg) · [返回字段](#h-ragapi-get-sync-job-status-dto) · [响应示例](#h-ragapi-get-sync-job-status-resp) · [错误码](#h-ragapi-get-sync-job-status-err)

<a id="查询参数"></a>

<a id="h-ragapi-get-sync-job-status-req"></a>

### 查询参数

按响应字段组查找

-   [`data`](#kb-out-data)
-   [`data.rows[]`](#kb-out-data--rows)

点按完整路径选中后即可复制。

<a id="kb-in-index_id"></a>

`index_id`string必填

示例值 `your-kb-id`

知识库 ID，对应创建知识库时返回的 `data.pipelineId`。

<a id="kb-in-job_id"></a>

`job_id`string必填

示例值 `your-job-id`

导入任务 ID。

[提交导入任务](rag-api-submit-sync-job.md)接口的返回字段 `ingestionId`，也可在[文档列表](../rag-api-documents/rag-api-list-documents.md)的 `ingestion_id` 字段中找到。

`index_id` 和 `job_id` 必须同时传入。

<a id="kb-in-page_number"></a>

`page_number`integer可选

页码，从 1 开始，默认 1。任务含较多文档时可分页查询。

<a id="kb-in-page_size"></a>

`page_size`integer可选

每页返回的文档数量，默认 10。

<a id="请求示例"></a>

<a id="h-ragapi-get-sync-job-status-eg"></a>

### 请求示例

设置同一业务空间的 `WORKSPACE_ID` 和 `DASHSCOPE_API_KEY`。 将 `YOUR_INDEX_ID` 换成[知识库 ID](../rag-api-knowledge-base/rag-api-list-indices.md)。 将 `YOUR_JOB_ID` 换成提交导入时返回的 `data.ingestionId`。

<a id="code-block"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- --get \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index_job/status" \
    -d "index_id=YOUR_INDEX_ID" \
    -d "job_id=YOUR_JOB_ID"
```

<a id="返回字段"></a>

<a id="h-ragapi-get-sync-job-status-dto"></a>

## 返回字段

先查看 `data.ingestion_status`。任务为 `COMPLETED` 时，逐页检查 `data.rows` 中每篇文档的 `code` 和 `message`。例如，`PARSE_FAILED` 表示该文档解析失败。

<a id="kb-out-code"></a>

`code`string

响应码，成功时为 `Success`。

<a id="kb-out-status_code"></a>

`status_code`integer

HTTP 状态码。

<a id="kb-out-data"></a>

<a id="h-ragapi-get-sync-job-status-data"></a>

`data`object

任务进度和各文档的处理结果。

子字段（11）

<a id="kb-out-data--id"></a>

`id`string

data.id

导入任务 ID。

<a id="kb-out-data--ingestion_status"></a>

`ingestion_status`string

data.ingestion\_status

任务整体状态：`PENDING`（等待中）、`RUNNING`（进行中）、`COMPLETED`（已完成）。

<a id="kb-out-data--ingestion_message"></a>

`ingestion_message`string

data.ingestion\_message

任务状态描述，通常与 `ingestion_status` 一致。

<a id="kb-out-data--total_count"></a>

`total_count`integer

data.total\_count

任务涉及的文档总数。任务进行中时可能为 0。

<a id="kb-out-data--rows"></a>

<a id="h-ragapi-get-sync-job-status-rows"></a>

`rows`array<object>

data.rows

本次任务中每篇文档的处理结果。可按 `doc_id` 与[文档列表](../rag-api-documents/rag-api-list-documents.md)中的记录核对。

子字段（17）

<a id="kb-out-data--rows-array--code"></a>

`code`string

data.rows\[\].code

细粒度处理状态码，如 `FINISH`、`PARSE_FAILED`。

<a id="kb-out-data--rows-array--doc_id"></a>

`doc_id`string

data.rows\[\].doc\_id

文档 ID。

<a id="kb-out-data--rows-array--doc_name"></a>

`doc_name`string

data.rows\[\].doc\_name

文档名称。

<a id="kb-out-data--rows-array--doc_type"></a>

`doc_type`string

data.rows\[\].doc\_type

文档类型。

<a id="kb-out-data--rows-array--size"></a>

`size`integer

data.rows\[\].size

文件大小（字节）。

<a id="kb-out-data--rows-array--status"></a>

`status`string

data.rows\[\].status

粗粒度处理状态。

<a id="kb-out-data--rows-array--message"></a>

`message`string

data.rows\[\].message

处理状态描述。

<a id="kb-out-data--rows-array--ingestion_id"></a>

`ingestion_id`string

data.rows\[\].ingestion\_id

所属导入任务 ID。

<a id="kb-out-data--rows-array--dataSync"></a>

`dataSync`boolean

data.rows\[\].dataSync

该文件是否参与数据同步。

<a id="kb-out-data--rows-array--canDelete"></a>

`canDelete`boolean

data.rows\[\].canDelete

该文件是否可删除。

<a id="kb-out-data--rows-array--meta_extract_info"></a>

`meta_extract_info`array

data.rows\[\].meta\_extract\_info

元数据抽取结果。

<a id="kb-out-data--rows-array--gmt_modified"></a>

`gmt_modified`integer

data.rows\[\].gmt\_modified

最后修改时间，Unix 毫秒时间戳。

<a id="kb-out-data--rows-array--connectorId"></a>

`connectorId`string

data.rows\[\].connectorId

关联的连接器 ID。使用文件数据集时，对应[数据集 ID](../rag-api-data-import/rag-api-get-connector.md)。未使用连接器时为空字符串。

<a id="kb-out-data--rows-array--categoryId"></a>

`categoryId`string

data.rows\[\].categoryId

文件所属类目 ID。

<a id="kb-out-data--rows-array--categoryName"></a>

`categoryName`string

data.rows\[\].categoryName

文件所属类目名称。

<a id="kb-out-data--rows-array--tags"></a>

`tags`string

data.rows\[\].tags

文件标签，多个标签以逗号分隔。

<a id="kb-out-data--rows-array--source_id"></a>

`source_id`string

data.rows\[\].source\_id

文件来源标识。

<a id="kb-out-data--page_number"></a>

`page_number`integer

data.page\_number

当前页码。

<a id="kb-out-data--page_size"></a>

`page_size`integer

data.page\_size

每页数量。

<a id="kb-out-data--started_at"></a>

`started_at`integer

data.started\_at

任务开始时间（毫秒级 Unix 时间戳）。

<a id="kb-out-data--ended_at"></a>

`ended_at`integer

data.ended\_at

任务结束时间（毫秒级 Unix 时间戳）。进行中时为 `null`。

<a id="kb-out-data--created_at"></a>

`created_at`integer

data.created\_at

任务创建时间（毫秒级 Unix 时间戳）。

<a id="kb-out-data--updated_at"></a>

`updated_at`integer

data.updated\_at

任务最后更新时间（毫秒级 Unix 时间戳）。

<a id="kb-out-success"></a>

`success`boolean

请求是否成功。

<a id="kb-out-message"></a>

`message`string

提示信息，成功时为 `success`。

<a id="kb-out-request_id"></a>

`request_id`string

请求唯一标识，排查问题时请提供此 ID。

<a id="kb-out-status"></a>

`status`string

请求状态：`SUCCESS` 或 `FAILED`。

<a id="响应示例"></a>

<a id="h-ragapi-get-sync-job-status-resp"></a>

### 响应示例

查询成功时返回 HTTP 200。

<a id="code-block-2"></a>

```json
{
  "code": "Success",
  "status_code": 200,
  "data": {
    "id": "your-job-id",
    "ingestion_status": "COMPLETED",
    "ingestion_message": "COMPLETED",
    "total_count": 4,
    "rows": [
      {
        "code": "FINISH",
        "doc_id": "file_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx_xxxxxx",
        "doc_name": "sample_document",
        "doc_type": "pdf",
        "size": 191166,
        "status": "FINISH",
        "message": "索引构建成功",
        "ingestion_id": "your-job-id",
        "dataSync": false,
        "canDelete": true,
        "meta_extract_info": [],
        "gmt_modified": 1782209511000
      }
    ],
    "page_number": 1,
    "page_size": 10,
    "started_at": 1782209506000,
    "ended_at": 1782209512000,
    "created_at": 1782209506000,
    "updated_at": 1782209512000
  },
  "success": true,
  "message": "success",
  "request_id": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "status": "SUCCESS"
}
```

<a id="错误码"></a>

<a id="h-ragapi-get-sync-job-status-err"></a>

## 错误码

| HTTP 状态码 | 错误码（`code`） | 说明 |
| --- | --- | --- |
| 400 | `Index.InvalidParameter` | 请求参数无效：`Required parameter missing or invalid.` |
| 401 | `InvalidApiKey` | API Key 无效或缺失：`Invalid API-key provided.` |
