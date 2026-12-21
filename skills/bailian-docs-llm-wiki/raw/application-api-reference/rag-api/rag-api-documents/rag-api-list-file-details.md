---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-list-file-details
---

# 查询库内文档详情

查询文档的详细信息，包括切片配置和解析状态，以及文档级 Wiki 生成状态与失败原因。

查询已入库文档的切片配置、标签和类目。尚未入库时，查[源文件详情](../rag-api-data-import/rag-api-describe-file.md)。只需查看导入状态时，查[文档列表](rag-api-list-documents.md)。

> **说明**
>
> 该接口使用 camelCase 参数命名（如 `pageNumber`、`pageSize`），与其他使用 snake\_case 的接口不同。

<a id="请求"></a>

<a id="h-ragapi-list-file-details-endpoint"></a>

## 请求

POST`https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/list/index/file/details`

<a id="h-ragapi-list-file-details-prereq"></a>

已完成 Endpoint 与鉴权配置，详见 [API 总览](../rag-api-overview.md)和[认证](../rag-api-authentication.md)。

[请求体](#h-ragapi-list-file-details-req) · [请求示例](#h-ragapi-list-file-details-eg) · [返回字段](#h-ragapi-list-file-details-dto) · [响应示例](#h-ragapi-list-file-details-resp) · [错误码](#h-ragapi-list-file-details-errors)

<a id="请求体"></a>

<a id="h-ragapi-list-file-details-req"></a>

### 请求体

按响应字段组查找

-   [`data`](#kb-out-data)
-   [`data.rows[]`](#kb-out-data--rows)

点按完整路径选中后即可复制。

<a id="kb-in-indexId"></a>

`indexId`string必填

示例值 `your_index_id`

知识库 ID。

<a id="kb-in-pageNumber"></a>

`pageNumber`integer可选

示例值 `1`

页码，从 1 开始，默认 1。注意使用 camelCase 命名。

<a id="kb-in-pageSize"></a>

`pageSize`integer可选

示例值 `10`

每页返回的文档数量，默认 10，最大 10。

<a id="请求示例"></a>

<a id="h-ragapi-list-file-details-eg"></a>

### 请求示例

设置同一业务空间的 `WORKSPACE_ID` 和 `DASHSCOPE_API_KEY`。 将 `YOUR_INDEX_ID` 换成[知识库 ID](../rag-api-knowledge-base/rag-api-list-indices.md)。

<a id="fig-code-group"></a>

<a id="fig-code-group-请求命令-tab"></a>

请求命令

<a id="code-code-group-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/list/index/file/details" \
    --data '{
      "indexId": "YOUR_INDEX_ID",
      "pageNumber": 1,
      "pageSize": 10
    }'
```

<a id="fig-code-group-请求体-tab"></a>

请求体

<a id="code-code-group-请求体"></a>

```json
{
  "indexId": "YOUR_INDEX_ID",
  "pageNumber": 1,
  "pageSize": 10
}
```

<a id="返回字段"></a>

<a id="h-ragapi-list-file-details-dto"></a>

## 返回字段

按 `data.rows[].doc_id` 找到文档，核对 `chunkMode`、`chunkSize`、`overlapSize` 和 `separator`。再用同一个文档 ID [查看切片原文](../rag-api-chunks/rag-api-list-chunks.md)。

<a id="kb-out-code"></a>

`code`string

响应码，成功时为 `Success`。

<a id="kb-out-status_code"></a>

`status_code`integer

HTTP 状态码。

<a id="kb-out-data"></a>

`data`object

当前页的文档详情和分页信息。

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

文件详情列表。

子字段（22）

<a id="kb-out-data--rows-array--chunkSize"></a>

`chunkSize`integer

data.rows\[\].chunkSize

切片大小。

<a id="kb-out-data--rows-array--connectorId"></a>

`connectorId`string

data.rows\[\].connectorId

所属数据集 ID。

<a id="kb-out-data--rows-array--overlapSize"></a>

`overlapSize`integer

data.rows\[\].overlapSize

切片重叠大小。

<a id="kb-out-data--rows-array--doc_type"></a>

`doc_type`string

data.rows\[\].doc\_type

文档类型，如 pdf、docx、txt。

<a id="kb-out-data--rows-array--gmt_modified"></a>

`gmt_modified`integer

data.rows\[\].gmt\_modified

最后修改时间，毫秒级 Unix 时间戳。

<a id="kb-out-data--rows-array--doc_id"></a>

`doc_id`string

data.rows\[\].doc\_id

文档唯一标识。

<a id="kb-out-data--rows-array--categoryName"></a>

`categoryName`string

data.rows\[\].categoryName

所属类目名称。

<a id="kb-out-data--rows-array--separator"></a>

`separator`string

data.rows\[\].separator

切片分隔符。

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

文件大小，单位为字节。此接口不返回单个文件的 Token 用量。

<a id="kb-out-data--rows-array--doc_name"></a>

`doc_name`string

data.rows\[\].doc\_name

文档名称。

<a id="kb-out-data--rows-array--chunkMode"></a>

`chunkMode`string

data.rows\[\].chunkMode

切片模式。

<a id="kb-out-data--rows-array--canDelete"></a>

`canDelete`boolean

data.rows\[\].canDelete

是否可删除。

<a id="kb-out-data--rows-array--source_id"></a>

`source_id`string

data.rows\[\].source\_id

数据源 ID。

<a id="kb-out-data--rows-array--categoryId"></a>

`categoryId`string

data.rows\[\].categoryId

所属类目 ID。

<a id="kb-out-data--rows-array--status"></a>

`status`string

data.rows\[\].status

文档处理状态。常见值包括 `INIT`（初始化）、`PARSING`（解析中）、`PARSE_SUCCESS`（解析成功）、`FINISH`（处理完成）和 `FAIL`（失败）。

<a id="kb-out-data--rows-array--wiki_status"></a>

`wiki_status`string

data.rows\[\].wiki\_status

文档级 Wiki 生成状态：`NONE` 无需 Wiki 处理、`PENDING` 待提交、`PROCESSING` 生成中、`CANCELLING` 取消中、`READY` 生成成功、`FAILED` 生成失败。知识库未开启 Wiki 时恒为 `NONE`。该字段恒返回。

<a id="kb-out-data--rows-array--wiki_status_updated_at"></a>

`wiki_status_updated_at`integer

data.rows\[\].wiki\_status\_updated\_at

Wiki 生成状态最后变更时间，毫秒级 Unix 时间戳。无值时不返回该字段。

<a id="kb-out-data--rows-array--meta_extract_info"></a>

`meta_extract_info`object

data.rows\[\].meta\_extract\_info

元数据抽取结果。键为 Meta 字段名，值为该字段抽取到的字符串数组。

<a id="kb-out-data--rows-array--dataSync"></a>

`dataSync`boolean

data.rows\[\].dataSync

该文件是否参与数据同步。

<a id="kb-out-data--rows-array--wiki_error_message"></a>

`wiki_error_message`string

data.rows\[\].wiki\_error\_message

Wiki 生成失败的原因文案。无文案时不返回该字段。

<a id="kb-out-data--page_size"></a>

`page_size`integer

data.page\_size

当前每页条数，与请求一致。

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

<a id="h-ragapi-list-file-details-resp"></a>

### 响应示例

查询成功时返回 HTTP 200。

<a id="code-block"></a>

```json
{
  "code": "Success",
  "status_code": 200,
  "data": {
    "page_number": 1,
    "total_count": 1,
    "rows": [
      {
        "chunkSize": 600,
        "connectorId": "conn_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx_xxxxxx",
        "overlapSize": 100,
        "doc_type": "md",
        "gmt_modified": 1782184640000,
        "doc_id": "file_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx_xxxxxx",
        "categoryName": "默认类目",
        "separator": " |,|，|。|？|！|\n|\\?|\\!",
        "tags": [],
        "ingestion_id": "xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx",
        "size": 21,
        "doc_name": "a",
        "chunkMode": "auto",
        "canDelete": true,
        "source_id": "cate_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx_xxxxxx",
        "categoryId": "cate_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx_xxxxxx",
        "status": "FINISH",
        "wiki_status": "READY",
        "wiki_status_updated_at": 1782184640000,
        "meta_extract_info": {
          "document_source": ["meta_test"],
          "source_file_name": ["meta-extraction-demo"]
        }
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

<a id="h-ragapi-list-file-details-errors"></a>

## 错误码

| HTTP 状态码 | 错误码 | 错误信息 | 说明 |
| --- | --- | --- | --- |
| 400 | `Index.InvalidParameter` | `Required parameter missing or invalid.` | 请求参数无效 |
| 401 | `InvalidApiKey` | `Invalid API-key provided.` | 鉴权失败，API Key 无效或缺失 |
