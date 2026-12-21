---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-delete-chunk
---

# 删除切片

批量删除切片，单次最多 10 个。

<a id="请求"></a>

<a id="h-ragapi-delete-chunk-endpoint"></a>

## 请求

POST`https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/chunk/delete`

<a id="h-ragapi-delete-chunk-prereq"></a>

用业务空间 ID 配置 [Knowledge API 地址](../rag-api-overview.md#h-ragapi-overview-endpoint)，并使用同一空间的[百炼 API Key 鉴权](../rag-api-authentication.md)。

> **警告**
>
> 此操作不可逆，删除后切片无法恢复。单次最多删除 10 个切片。

[请求体](#h-ragapi-delete-chunk-req) · [请求示例](#h-ragapi-delete-chunk-eg) · [返回字段](#h-ragapi-delete-chunk-dto) · [响应示例](#h-ragapi-delete-chunk-resp) · [错误码](#h-ragapi-delete-chunk-errors)

<a id="请求体"></a>

<a id="h-ragapi-delete-chunk-req"></a>

### 请求体

<a id="kb-in-pipelineId"></a>

`pipelineId`string必填

示例值 `your_index_id`

知识库 ID。

<a id="kb-in-chunkIds"></a>

`chunkIds`array<string>必填

先[查询切片](rag-api-list-chunks.md)，读取 `data.nodes[].metadata._id`。

示例值 `["chunk_abc123","chunk_def456"]`

要删除的切片 ID 列表，单次最多 10 个。

<a id="请求示例"></a>

<a id="h-ragapi-delete-chunk-eg"></a>

### 请求示例

设置同一业务空间的 `WORKSPACE_ID` 和 `DASHSCOPE_API_KEY`。将 `YOUR_` 开头的值换成实际 ID。

<a id="fig-code-group"></a>

<a id="fig-code-group-请求命令-tab"></a>

请求命令

<a id="code-code-group-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/chunk/delete" \
    --data '{
      "pipelineId": "YOUR_INDEX_ID",
      "chunkIds": [
        "YOUR_CHUNK_ID_1",
        "YOUR_CHUNK_ID_2"
      ]
    }'
```

<a id="fig-code-group-请求体-tab"></a>

请求体

<a id="code-code-group-请求体"></a>

```json
{
  "pipelineId": "YOUR_INDEX_ID",
  "chunkIds": [
    "YOUR_CHUNK_ID_1",
    "YOUR_CHUNK_ID_2"
  ]
}
```

<a id="返回字段"></a>

<a id="h-ragapi-delete-chunk-dto"></a>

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

成功时可能省略 `data`，也可能返回空对象。要确认删除结果，请[查询切片列表](rag-api-list-chunks.md)，逐页检查 `data.nodes[].metadata._id`。

<a id="响应示例"></a>

<a id="h-ragapi-delete-chunk-resp"></a>

### 响应示例

删除成功返回 200。

<a id="code-block"></a>

```json
{
  "code": "Success",
  "status_code": 200,
  "request_id": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "success": true,
  "message": "success",
  "status": "SUCCESS"
}
```

<a id="错误码"></a>

<a id="h-ragapi-delete-chunk-errors"></a>

## 错误码

| HTTP 状态码 | 错误码 | 错误信息 | 说明 |
| --- | --- | --- | --- |
| 400 | `Index.InvalidParameter` | `Required parameter missing or invalid.` | 请求参数无效 |
| 401 | `InvalidApiKey` | `Invalid API-key provided.` | 鉴权失败，API Key 无效或缺失 |
