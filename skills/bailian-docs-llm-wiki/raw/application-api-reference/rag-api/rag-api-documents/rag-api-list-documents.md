---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-list-documents
---

# 查询文档列表

查询指定知识库中的文档列表，含文档级 Wiki 生成状态与失败原因。

分页查询库内文档的导入状态、文件大小和更新时间。

从列表获取文档 ID 后，可[检查库内详情](rag-api-list-file-details.md)或[为这些文档生成 Wiki](../rag-api-wiki-generation/rag-api-wiki-submit-documents.md)。查询数据集中的源文件用[查询文件列表](../rag-api-data-import/rag-api-list-file.md)。

<a id="请求"></a>

<a id="h-ragapi-list-documents-endpoint"></a>

## 请求

GET`https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/files`

<a id="h-ragapi-list-documents-prereq"></a>

已完成 Endpoint 与鉴权配置，详见 [API 总览](../rag-api-overview.md)和[认证](../rag-api-authentication.md)。

[查询参数](#h-ragapi-list-documents-params) · [请求示例](#h-ragapi-list-documents-eg) · [返回字段](#h-ragapi-list-documents-dto) · [响应示例](#h-ragapi-list-documents-resp) · [错误码](#h-ragapi-list-documents-errors)

<a id="查询参数"></a>

<a id="h-ragapi-list-documents-params"></a>

### 查询参数

按响应字段组查找

-   [`data`](#kb-out-data)
-   [`data.rows[]`](#kb-out-data--rows)

点按完整路径选中后即可复制。

<a id="kb-in-index_id"></a>

`index_id`string必填

示例值 `your_index_id`

知识库 ID，对应[创建知识库](../rag-api-knowledge-base/rag-api-create-index.md)时返回的 `pipelineId`。

<a id="kb-in-page_number"></a>

`page_number`integer可选

示例值 `1`

页码，从 1 开始，默认 1。

<a id="kb-in-page_size"></a>

`page_size`integer可选

示例值 `20`

每页返回的文档数量，默认 10，最大 100。

<a id="请求示例"></a>

<a id="h-ragapi-list-documents-eg"></a>

### 请求示例

设置同一业务空间的 `WORKSPACE_ID` 和 `DASHSCOPE_API_KEY`。 将 `YOUR_INDEX_ID` 换成[知识库 ID](../rag-api-knowledge-base/rag-api-list-indices.md)。

<a id="code-block"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- --get \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/files" \
    -d "index_id=YOUR_INDEX_ID" \
    -d "page_number=1" \
    -d "page_size=20"
```

<a id="返回字段"></a>

<a id="h-ragapi-list-documents-dto"></a>

## 返回字段

在 `data.rows` 中按 `doc_name` 找到文档。用 `doc_id` 作为[查询切片](../rag-api-chunks/rag-api-list-chunks.md)的 `docId`，用 `ingestion_id` 作为[查询导入任务](../rag-api-sync-jobs/rag-api-get-sync-job-status.md)的 `job_id`。

<a id="kb-out-code"></a>

`code`string

响应码，成功时为 `Success`。

<a id="kb-out-status_code"></a>

`status_code`integer

HTTP 状态码。

<a id="kb-out-data"></a>

`data`object

当前页的文档和分页信息。

子字段（4）

<a id="kb-out-data--page_number"></a>

`page_number`integer

data.page\_number

当前页码。

<a id="kb-out-data--total_count"></a>

`total_count`integer

data.total\_count

文档总数。

<a id="kb-out-data--rows"></a>

`rows`array<object>

data.rows

文档列表。

子字段（20）

<a id="kb-out-data--rows-array--code"></a>

`code`string

data.rows\[\].code

细粒度处理状态码，如 `FINISH`、`PARSE_FAILED`、`PIPELINE_JOB_RETRY_IMPORT_ERROR` 等。

<a id="kb-out-data--rows-array--connectorId"></a>

`connectorId`string

data.rows\[\].connectorId

所属数据集 ID。

<a id="kb-out-data--rows-array--dataSync"></a>

`dataSync`boolean

data.rows\[\].dataSync

是否为增量同步数据。

<a id="kb-out-data--rows-array--doc_type"></a>

`doc_type`string

data.rows\[\].doc\_type

文档类型，如 `pdf`、`docx`、`txt`。

<a id="kb-out-data--rows-array--gmt_modified"></a>

`gmt_modified`integer

data.rows\[\].gmt\_modified

最后修改时间，毫秒级 Unix 时间戳。

<a id="kb-out-data--rows-array--message"></a>

`message`string

data.rows\[\].message

处理状态描述，失败时为错误原因。

<a id="kb-out-data--rows-array--doc_id"></a>

`doc_id`string

data.rows\[\].doc\_id

文档唯一标识。

<a id="kb-out-data--rows-array--categoryName"></a>

`categoryName`string

data.rows\[\].categoryName

所属类目名称。

<a id="kb-out-data--rows-array--tags"></a>

`tags`array<string>

data.rows\[\].tags

文档标签列表。

<a id="kb-out-data--rows-array--ingestion_id"></a>

`ingestion_id`string

data.rows\[\].ingestion\_id

导入任务 ID。

<a id="kb-out-data--rows-array--size"></a>

`size`integer

data.rows\[\].size

文件大小，单位字节。

<a id="kb-out-data--rows-array--doc_name"></a>

`doc_name`string

data.rows\[\].doc\_name

文档名称。

<a id="kb-out-data--rows-array--canDelete"></a>

`canDelete`boolean

data.rows\[\].canDelete

是否可删除。

<a id="kb-out-data--rows-array--source_id"></a>

`source_id`string

data.rows\[\].source\_id

数据源 ID。

<a id="kb-out-data--rows-array--meta_extract_info"></a>

`meta_extract_info`array

data.rows\[\].meta\_extract\_info

元数据抽取信息。

<a id="kb-out-data--rows-array--categoryId"></a>

`categoryId`string

data.rows\[\].categoryId

所属类目 ID。

<a id="kb-out-data--rows-array--status"></a>

`status`string

data.rows\[\].status

粗粒度处理状态，如 `FINISH`、`PARSE_FAILED`、`INSERT_ERROR` 等，与 `code` 多数情况下一致，`code` 提供更细的错误归类。

<a id="kb-out-data--rows-array--wiki_status"></a>

`wiki_status`string

data.rows\[\].wiki\_status

文档级 Wiki 生成状态：`NONE` 无需 Wiki 处理、`PENDING` 待提交、`PROCESSING` 生成中、`CANCELLING` 取消中、`READY` 生成成功、`FAILED` 生成失败。知识库未开启 Wiki 时恒为 `NONE`。该字段恒返回。

<a id="kb-out-data--rows-array--wiki_status_updated_at"></a>

`wiki_status_updated_at`integer

data.rows\[\].wiki\_status\_updated\_at

Wiki 生成状态最后变更时间，毫秒级 Unix 时间戳。无值时不返回该字段。

<a id="kb-out-data--rows-array--wiki_error_message"></a>

`wiki_error_message`string

data.rows\[\].wiki\_error\_message

Wiki 生成失败的原因文案。无文案时不返回该字段。

<a id="kb-out-data--page_size"></a>

`page_size`integer

data.page\_size

本次响应的分页大小。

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

<a id="h-ragapi-list-documents-resp"></a>

### 响应示例

查询成功时返回 HTTP 200。

<a id="code-block-2"></a>

```json
{
  "code": "Success",
  "status_code": 200,
  "data": {
    "page_number": 1,
    "total_count": 1,
    "rows": [
      {
        "code": "FINISH",
        "connectorId": "conn_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx_xxxxxx",
        "dataSync": false,
        "doc_type": "md",
        "gmt_modified": 1782184640000,
        "message": "索引构建成功",
        "doc_id": "file_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx_xxxxxx",
        "categoryName": "默认类目",
        "tags": [],
        "ingestion_id": "xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx",
        "size": 21,
        "doc_name": "a",
        "canDelete": true,
        "source_id": "cate_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx_xxxxxx",
        "meta_extract_info": [],
        "categoryId": "cate_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx_xxxxxx",
        "status": "FINISH",
        "wiki_status": "READY",
        "wiki_status_updated_at": 1782184640000
      }
    ],
    "page_size": 1
  },
  "success": true,
  "message": "success",
  "request_id": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "status": "SUCCESS"
}
```

<a id="错误码"></a>

<a id="h-ragapi-list-documents-errors"></a>

## 错误码

| HTTP 状态码 | 错误码 | 错误信息 | 说明 |
| --- | --- | --- | --- |
| 400 | `Index.InvalidParameter` | `Required parameter missing or invalid.` | 请求参数无效 |
| 401 | `InvalidApiKey` | `Invalid API-key provided.` | 鉴权失败，API Key 无效或缺失 |
