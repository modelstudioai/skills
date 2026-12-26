---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-delete-document
---

# 从知识库移除文档

从知识库中删除文档及其所有关联切片。

用[库内文档列表](rag-api-list-documents.md)确认目标后再移除。若还要删除数据集中的源文件，须另行核对引用并调用[删除数据集文件](../rag-api-data-import/rag-api-delete-file.md)。

<a id="请求"></a>

<a id="h-ragapi-delete-document-endpoint"></a>

## 请求

POST`https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/delete_file`

<a id="h-ragapi-delete-document-prereq"></a>

已完成 Endpoint 与鉴权配置，详见 [API 总览](../rag-api-overview.md)和[认证](../rag-api-authentication.md)。

> **警告**
>
> 此操作不可逆。此接口使用 snake\_case 参数名 `index_id`、`doc_ids`，与其他接口的 camelCase（`indexId`）不同。传 `IndexId` 或 `indexId` 都会返回 `Index.InvalidParameter`。
>
> 参数缺失时服务端返回的 `Required parameter(IndexId) missing or invalid` 中，`IndexId` 为错误提示中的校验字段名，**不是**请求参数名，调用时请仍按 `index_id` 传参。

[请求体](#h-ragapi-delete-document-req) · [请求示例](#h-ragapi-delete-document-eg) · [返回字段](#h-ragapi-delete-document-dto) · [响应示例](#h-ragapi-delete-document-resp) · [错误码](#h-ragapi-delete-document-errors)

<a id="请求体"></a>

<a id="h-ragapi-delete-document-req"></a>

### 请求体

按字段组查找

-   [`data`](#kb-out-data)

点按完整路径选中后即可复制。

<a id="kb-in-index_id"></a>

`index_id`string必填

示例值 `your_index_id`

知识库 ID。

<a id="kb-in-doc_ids"></a>

`doc_ids`array<string>必填

从文档列表的 `data.rows[].doc_id` 获取。

示例值 `["file_xxx"]`

要删除的文档 ID 列表。

<a id="请求示例"></a>

<a id="h-ragapi-delete-document-eg"></a>

### 请求示例

设置同一业务空间的 `WORKSPACE_ID` 和 `DASHSCOPE_API_KEY`。将 `YOUR_` 开头的值换成实际 ID。

<a id="fig-code-group"></a>

<a id="fig-code-group-请求命令-tab"></a>

请求命令

<a id="code-code-group-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/delete_file" \
    --data '{
      "index_id": "YOUR_INDEX_ID",
      "doc_ids": [
        "YOUR_FILE_ID_1"
      ]
    }'
```

<a id="fig-code-group-请求体-tab"></a>

请求体

<a id="code-code-group-请求体"></a>

```json
{
  "index_id": "YOUR_INDEX_ID",
  "doc_ids": [
    "YOUR_FILE_ID_1"
  ]
}
```

<a id="返回字段"></a>

<a id="h-ragapi-delete-document-dto"></a>

## 返回字段

<a id="kb-out-code"></a>

`code`string

响应码，成功时为 `Success`。

<a id="kb-out-status_code"></a>

`status_code`integer

HTTP 状态码。

<a id="kb-out-request_id"></a>

`request_id`string

请求唯一标识，排查问题时请提供此 ID。

<a id="kb-out-success"></a>

`success`boolean

操作是否成功。

<a id="kb-out-message"></a>

`message`string

响应消息，成功时为 `success`。

<a id="kb-out-status"></a>

`status`string

请求状态：`SUCCESS` 或 `FAILED`。

<a id="kb-out-data"></a>

`data`object

本次请求的返回数据。

子字段（1）

<a id="kb-out-data--deleted"></a>

`deleted`array<string>

data.deleted

已删除的文档 ID 列表。

<a id="响应示例"></a>

<a id="h-ragapi-delete-document-resp"></a>

### 响应示例

删除成功返回 200。

<a id="code-block"></a>

```json
{
  "code": "Success",
  "status_code": 200,
  "data": {
    "deleted": [
      "YOUR_FILE_ID_1"
    ]
  },
  "success": true,
  "message": "success",
  "request_id": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "status": "SUCCESS"
}
```

<a id="错误码"></a>

<a id="h-ragapi-delete-document-errors"></a>

## 错误码

| HTTP 状态码 | 错误码 | 错误信息 | 说明 |
| --- | --- | --- | --- |
| 400 | `Index.InvalidParameter` | `Required parameter missing or invalid.` | 请求参数无效 |
| 401 | `InvalidApiKey` | `Invalid API-key provided.` | 鉴权失败，API Key 无效或缺失 |
