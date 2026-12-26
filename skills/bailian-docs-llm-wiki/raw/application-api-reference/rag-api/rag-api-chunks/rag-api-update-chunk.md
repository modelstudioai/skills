---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-update-chunk
---

# 更新切片

更新指定切片的内容。

<a id="请求"></a>

<a id="h-ragapi-update-chunk-endpoint"></a>

## 请求

POST`https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/chunk/update`

<a id="h-ragapi-update-chunk-prereq"></a>

用业务空间 ID 配置 [Knowledge API 地址](../rag-api-overview.md#h-ragapi-overview-endpoint)，并使用同一空间的[百炼 API Key 鉴权](../rag-api-authentication.md)。

> **说明**
>
> 切片内容长度需在 10-6000 字符之间。

[请求体](#h-ragapi-update-chunk-req) · [请求示例](#h-ragapi-update-chunk-eg) · [返回字段](#h-ragapi-update-chunk-dto) · [响应示例](#h-ragapi-update-chunk-resp) · [错误码](#h-ragapi-update-chunk-errors)

<a id="请求体"></a>

<a id="h-ragapi-update-chunk-req"></a>

### 请求体

<a id="kb-in-pipelineId"></a>

`pipelineId`string必填

示例值 `your_index_id`

知识库 ID，即 [createIndex](../rag-api-knowledge-base/rag-api-create-index.md) 接口返回的 `data.pipelineId`。

<a id="kb-in-chunkId"></a>

`chunkId`string必填

示例值 `chunk_abc123`

待修改的切片 ID，可通过 [listChunks](rag-api-list-chunks.md) 接口获取，取返回结果中 `data.nodes[].metadata._id` 字段。

<a id="kb-in-dataId"></a>

`dataId`string必填

示例值 `data_xyz789`

文件 ID，即 [addFile](../rag-api-data-import/rag-api-add-file.md) 接口返回的 `data.fileId`，也可通过 [listChunks](rag-api-list-chunks.md) 的 `data.nodes[].metadata.doc_id` 获取。

<a id="kb-in-content"></a>

`content`string必填

示例值 `更新后的切片内容，长度需在 10-6000 字符之间。`

切片内容，长度需在 10-6000 字符之间，且不能超过创建知识库时设定的最大分段长度。

<a id="kb-in-title"></a>

`title`string | null可选

示例值 `更新后的标题`

传入新标题可替换原标题。省略 `title` 或传入空字符串、纯空白字符串、`null` 均保留原标题。此接口不支持清空标题。标题超过长度上限时，返回 HTTP 400（`Index.InvalidParameter`）。

<a id="kb-in-isDisplayedChunkContent"></a>

`isDisplayedChunkContent`boolean必填

示例值 `true`

切片是否参与语义检索。将此标记更新为 `false` 后，[Search](../knowledge/knowledgesearch.md) 和 [Chat](../knowledge/knowledgechat.md) 的语义检索会自动排除该切片，无需调整服务配置。[单库检索](../knowledge/rag-api-retrieve.md#filters)仍可能命中标记为 `false` 的切片。要排除这些切片，请在 `search_filters` 中将 `is_displayed_chunk_content` 设为字符串 `"true"`。Chat 的翻页和章节精读也可能读取此类切片。

<a id="请求示例"></a>

<a id="h-ragapi-update-chunk-eg"></a>

### 请求示例

设置同一业务空间的 `WORKSPACE_ID` 和 `DASHSCOPE_API_KEY`。将 `YOUR_` 开头的值换成实际 ID。

<a id="fig-code-group"></a>

<a id="fig-code-group-请求命令-tab"></a>

请求命令

<a id="code-code-group-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/chunk/update" \
    --data '{
      "pipelineId": "YOUR_INDEX_ID",
      "chunkId": "YOUR_CHUNK_ID",
      "dataId": "YOUR_FILE_ID",
      "content": "更新后的切片内容，长度需在 10-6000 字符之间。",
      "title": "更新后的标题",
      "isDisplayedChunkContent": true
    }'
```

<a id="fig-code-group-请求体-tab"></a>

请求体

<a id="code-code-group-请求体"></a>

```json
{
  "pipelineId": "YOUR_INDEX_ID",
  "chunkId": "YOUR_CHUNK_ID",
  "dataId": "YOUR_FILE_ID",
  "content": "更新后的切片内容，长度需在 10-6000 字符之间。",
  "title": "更新后的标题",
  "isDisplayedChunkContent": true
}
```

<a id="返回字段"></a>

<a id="h-ragapi-update-chunk-dto"></a>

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

<a id="响应示例"></a>

<a id="h-ragapi-update-chunk-resp"></a>

### 响应示例

更新成功返回 200。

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

<a id="h-ragapi-update-chunk-errors"></a>

## 错误码

| HTTP 状态码 | 错误码 | 错误信息 | 说明 |
| --- | --- | --- | --- |
| 400 | `Index.InvalidParameter` | `Required parameter missing or invalid.` | 请求参数无效 |
| 401 | `InvalidApiKey` | `Invalid API-key provided.` | 鉴权失败，API Key 无效或缺失 |
