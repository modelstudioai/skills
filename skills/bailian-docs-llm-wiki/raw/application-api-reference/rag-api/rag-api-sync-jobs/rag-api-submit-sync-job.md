---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-submit-sync-job
---

# 向已有知识库追加文档

向已创建的知识库追加导入文档，返回导入任务 ID（ingestionId），可通过查询任务状态接口跟踪执行进度。

仅向已有库追加文档。记录任务 ID 并[逐文档核对结果](rag-api-get-sync-job-status.md)。替换旧版本时，先验证新内容，再[移除旧文档](../rag-api-documents/rag-api-delete-document.md)。见[完整示例](../../../application-user-guide/agent-context/knowledge-base/integration/rag-knowledge-base-api-guide.md)。

按类目或文件导入时必须指定 `sourceType`。仅传入类目 ID 无法限定导入范围。

<a id="请求"></a>

<a id="h-ragapi-submit-sync-job-endpoint"></a>

## 请求

POST`https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/job/create`

<a id="h-ragapi-submit-sync-job-prereq"></a>

已获取 API Key 和业务空间 ID，并完成鉴权配置，详见[API 总览](../rag-api-overview.md)与[鉴权说明](../rag-api-authentication.md)。

[请求体](#h-ragapi-submit-sync-job-req) · [请求示例](#h-ragapi-submit-sync-job-eg) · [返回字段](#h-ragapi-submit-sync-job-dto) · [响应示例](#h-ragapi-submit-sync-job-resp) · [错误码](#h-ragapi-submit-sync-job-err)

<a id="请求体"></a>

<a id="h-ragapi-submit-sync-job-req"></a>

### 请求体

按响应字段组查找

-   [`data`](#kb-out-data)

点按完整路径选中后即可复制。

<a id="kb-in-indexId"></a>

`indexId`string必填

示例值 `your-kb-id`

知识库 ID。

<a id="kb-in-sourceType"></a>

`sourceType`string条件必填

示例值 `DATA_CENTER_CATEGORY`

按类目导入时，设为 `DATA_CENTER_CATEGORY` 并传入 `categoryIds`。按文件导入时，设为 `DATA_CENTER_FILE` 并传入 `docIds`。

省略 `sourceType` 时，系统会忽略 `categoryIds`，按建库时的数据源配置重新导入。如果创建的是空库，调用会返回 HTTP 400（`Index.InvalidParameter`）。

<a id="kb-in-categoryIds"></a>

`categoryIds`array<string>条件必填

示例值 `["your-category-id"]`

类目 ID 列表。当 `sourceType` 为 `DATA_CENTER_CATEGORY` 时必填。

<a id="kb-in-docIds"></a>

`docIds`array<string>条件必填

文件 ID 列表。`sourceType` 为 `DATA_CENTER_FILE` 时，必须通过 `docIds` 传入。误用 `fileIds` 或 `documentIds` 会返回 HTTP 400（`Index.InvalidParameter`）。

<a id="kb-in-chunkMode"></a>

`chunkMode`string可选

切片模式，用于对本次导入的文件单独设定分段策略（与知识库创建时的全局配置独立）。

`h1` 至 `h5` 按对应层级的标题切分（`h1` 为一级标题，依此类推，最深支持到 `h5` 五级标题），`length` 按固定长度切分，`page` 按页切分，`regex` 按自定义正则切分。

<a id="kb-in-chunkSize"></a>

`chunkSize`integer条件必填

切片大小（字符数），取值范围 1–6000。

`chunkMode` 为 `length` 时必填。

`chunkMode` 为 `h1` 至 `h5` 时若指定则一并考虑（未传入时使用默认值 500）。

<a id="kb-in-overlapSize"></a>

`overlapSize`integer可选

切片重叠大小（字符数），取值范围 0–1024。仅 `chunkMode` 为 `length` 时生效，按标题切分（`h1` 至 `h5`）时不生效。

<a id="kb-in-separator"></a>

`separator`string条件必填

切片分隔符，仅 `chunkMode` 为 `regex` 时生效。

当 `chunkMode` 为 `regex` 时必填，否则返回 `Index.InvalidParameter`（Separator can't be null）。

<a id="kb-in-enableHeaders"></a>

`enableHeaders`boolean可选

是否启用标题提取，默认 false。

<a id="请求示例"></a>

<a id="h-ragapi-submit-sync-job-eg"></a>

### 请求示例

设置同一业务空间的 `WORKSPACE_ID` 和 `DASHSCOPE_API_KEY`。 将 `YOUR_INDEX_ID` 换成[知识库 ID](../rag-api-knowledge-base/rag-api-list-indices.md)。

<a id="sec-tabs"></a>

<a id="按文件追加"></a>

<a id="按文件追加-h4"></a>

#### 按文件追加

将 `YOUR_FILE_ID` 换成[源文件 ID](../rag-api-data-import/rag-api-list-file.md)。

<a id="fig-code-group"></a>

<a id="fig-code-group-请求命令-tab"></a>

请求命令

<a id="code-code-group-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/job/create" \
    --data '{
      "indexId": "YOUR_INDEX_ID",
      "sourceType": "DATA_CENTER_FILE",
      "docIds": [
        "YOUR_FILE_ID"
      ]
    }'
```

<a id="fig-code-group-请求体-tab"></a>

请求体

<a id="code-code-group-请求体"></a>

```json
{
  "indexId": "YOUR_INDEX_ID",
  "sourceType": "DATA_CENTER_FILE",
  "docIds": [
    "YOUR_FILE_ID"
  ]
}
```

<a id="按类目追加"></a>

<a id="按类目追加-h4"></a>

#### 按类目追加

将 `YOUR_CATEGORY_ID` 换成同一业务空间内的文件类目 ID。

<a id="fig-code-group-2"></a>

<a id="fig-code-group-2-请求命令-tab"></a>

请求命令

<a id="code-code-group-2-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/job/create" \
    --data '{
      "indexId": "YOUR_INDEX_ID",
      "sourceType": "DATA_CENTER_CATEGORY",
      "categoryIds": [
        "YOUR_CATEGORY_ID"
      ]
    }'
```

<a id="fig-code-group-2-请求体-tab"></a>

请求体

<a id="code-code-group-2-请求体"></a>

```json
{
  "indexId": "YOUR_INDEX_ID",
  "sourceType": "DATA_CENTER_CATEGORY",
  "categoryIds": [
    "YOUR_CATEGORY_ID"
  ]
}
```

<a id="按类目追加文档"></a>

## 按类目追加文档

已有文件类目时，先[查询类目 ID](../rag-api-data-import/rag-api-list-category.md)。向现有知识库导入该类目中的文件，设置 `sourceType` 为 `DATA_CENTER_CATEGORY`，并在 `categoryIds` 中传入类目 ID。此操作提交一次导入任务。后续新增的文件需再次导入或单独配置同步。

> **说明**
>
> 按类目追加导入不会清理库内旧文档。同名文件重新上传后可能生成新的文件 ID，旧文档不会自动替换。
>
> -   只需从当前知识库移除文档时，调用[删除文档](../rag-api-documents/rag-api-delete-document.md)。保留在类目中的源文件可能在下次按类目导入时重新入库。
> -   如需同时删除源文件，先确认没有其他使用方依赖它，再调用 [deleteFile](../rag-api-data-import/rag-api-delete-file.md) 删除数据集文件，并从知识库中移除对应文档。

<a id="返回字段"></a>

<a id="h-ragapi-submit-sync-job-dto"></a>

## 返回字段

提交成功后，保存 `data.pipelineId` 和 `data.ingestionId`，分别作为[查询任务状态](rag-api-get-sync-job-status.md)的 `index_id` 和 `job_id`。`PENDING` 表示任务还在等待处理。

<a id="kb-out-code"></a>

`code`string

响应码，成功时为 `Success`。

<a id="kb-out-status_code"></a>

`status_code`integer

HTTP 状态码。

<a id="kb-out-data"></a>

`data`object

本次导入的任务 ID 和初始状态。

子字段（5）

<a id="kb-out-data--updated_at"></a>

`updated_at`integer

data.updated\_at

导入任务的最近更新时间，Unix 时间戳，单位为毫秒。

<a id="kb-out-data--created_at"></a>

`created_at`integer

data.created\_at

导入任务的创建时间，Unix 时间戳，单位为毫秒。

<a id="kb-out-data--ingestionId"></a>

`ingestionId`string

data.ingestionId

导入任务 ID。

<a id="kb-out-data--pipelineId"></a>

`pipelineId`string

data.pipelineId

知识库 ID。

<a id="kb-out-data--status"></a>

`status`string

data.status

任务状态，提交后为 `PENDING`。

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

<a id="h-ragapi-submit-sync-job-resp"></a>

### 响应示例

提交成功时返回 HTTP 200。

<a id="code-block"></a>

```json
{
  "code": "Success",
  "status_code": 200,
  "data": {
    "updated_at": 1782191904527,
    "created_at": 1782191904527,
    "ingestionId": "your-ingestion-id",
    "pipelineId": "your-kb-id",
    "status": "PENDING"
  },
  "success": true,
  "message": "success",
  "request_id": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "status": "SUCCESS"
}
```

<a id="错误码"></a>

<a id="h-ragapi-submit-sync-job-err"></a>

## 错误码

| HTTP 状态码 | 错误码（`code`） | 说明 |
| --- | --- | --- |
| 400 | `Index.InvalidParameter` | 请求参数无效：`Required parameter missing or invalid.` |
| 401 | `InvalidApiKey` | API Key 无效或缺失：`Invalid API-key provided.` |
