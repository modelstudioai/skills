---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-wiki-progress
---

# 查询生成进度

按文档级 Wiki 生成状态统计知识库内的文档数量

<a id="请求"></a>

<a id="h-ragapi-wiki-progress-endpoint"></a>

## 请求

POST`https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/indices/wiki/progress`

<a id="h-ragapi-wiki-progress-prereq"></a>

用业务空间 ID 配置 [Knowledge API 地址](../rag-api-overview.md#h-ragapi-overview-endpoint)，并使用同一空间的[百炼 API Key 鉴权](../rag-api-authentication.md)。本接口不要求知识库已开启 Wiki；Wiki 的开启方法见[创建知识库并导入](../rag-api-knowledge-base/rag-api-create-index.md)与[更新知识库](../rag-api-knowledge-base/rag-api-update-index.md)。

仅统计已导入完成的文档。开启 Wiki 后，已导入的文档自动进入待提交状态。

[请求体](#h-ragapi-wiki-progress-req) · [请求示例](#h-ragapi-wiki-progress-eg) · [返回字段](#h-ragapi-wiki-progress-dto) · [响应示例](#h-ragapi-wiki-progress-resp) · [错误码](#h-ragapi-wiki-progress-errors)

<a id="请求体"></a>

<a id="h-ragapi-wiki-progress-req"></a>

### 请求体

按字段组查找

-   [`data`](#kb-out-data)

点按完整路径选中后即可复制。

<a id="kb-in-index_id"></a>

`index_id`string必填

示例值 `x7k2m9q4zt`

知识库 ID，即[创建知识库并导入](../rag-api-knowledge-base/rag-api-create-index.md)返回的 `data.pipelineId`。

<a id="请求示例"></a>

<a id="h-ragapi-wiki-progress-eg"></a>

### 请求示例

设置同一业务空间的 `WORKSPACE_ID` 和 `DASHSCOPE_API_KEY`。将 `YOUR_` 开头的值换成实际 ID。

<a id="fig-code-group"></a>

<a id="fig-code-group-请求命令-tab"></a>

请求命令

<a id="code-code-group-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/wiki/progress" \
    --data '{
      "index_id": "YOUR_INDEX_ID"
    }'
```

<a id="fig-code-group-请求体-tab"></a>

请求体

<a id="code-code-group-请求体"></a>

```json
{
  "index_id": "YOUR_INDEX_ID"
}
```

<a id="返回字段"></a>

<a id="h-ragapi-wiki-progress-dto"></a>

## 返回字段

<a id="kb-out-request_id"></a>

`request_id`string

请求唯一标识，排查问题时请提供此 ID。

<a id="kb-out-code"></a>

`code`string

响应码，成功时为 `Success`。

<a id="kb-out-status_code"></a>

`status_code`integer

响应体中的业务状态码，不代表传输层 HTTP 状态码。

<a id="kb-out-success"></a>

`success`boolean

请求是否成功。若错误响应中无此字段，请检查 HTTP 状态码和 `code`。

<a id="kb-out-message"></a>

`message`string

响应消息，成功时为 `success`。

<a id="kb-out-status"></a>

`status`string

请求状态：成功 `SUCCESS`，失败 `ERROR`。

<a id="kb-out-data"></a>

`data`object

本次请求的返回数据。

子字段（6）

<a id="kb-out-data--none"></a>

`none`integer

data.none

无需 Wiki 处理的文档数。未开启 Wiki 的知识库，文档全部落在这一档。

<a id="kb-out-data--pending"></a>

`pending`integer

data.pending

待提交的文档数。新导入的文档与生成被撤销的文档都在这一档。

<a id="kb-out-data--processing"></a>

`processing`integer

data.processing

生成中的文档数。

<a id="kb-out-data--cancelling"></a>

`cancelling`integer

data.cancelling

正在取消生成的文档数。取消后请轮询至 `processing` 和 `cancelling` 均为 0。此时可重新提交 `pending` 或 `failed` 的文档，已生成成功的文档为 `ready`。

<a id="kb-out-data--ready"></a>

`ready`integer

data.ready

生成成功的文档数。

<a id="kb-out-data--failed"></a>

`failed`integer

data.failed

生成失败的文档数。这些文档不会被再次自动生成，需要手动重新提交。

<a id="响应示例"></a>

<a id="h-ragapi-wiki-progress-resp"></a>

### 响应示例

请求成功返回 200。

<a id="fig-code-group-2"></a>

<a id="fig-code-group-2-生成进行中-tab"></a>

生成进行中

<a id="code-code-group-2-生成进行中"></a>

```json
{
  "request_id": "0b9c47a1-52e8-9d34-b1f7-6a3c8e5d2049",
  "status_code": 200,
  "code": "Success",
  "message": "success",
  "status": "SUCCESS",
  "success": true,
  "data": {
    "none": 0,
    "pending": 3,
    "processing": 5,
    "cancelling": 0,
    "ready": 40,
    "failed": 2
  }
}
```

<a id="fig-code-group-2-全部生成完成-tab"></a>

全部生成完成

<a id="code-code-group-2-全部生成完成"></a>

```json
{
  "request_id": "7e3a91c6-84d2-9f50-a6b8-2c1d4e7f9083",
  "status_code": 200,
  "code": "Success",
  "message": "success",
  "status": "SUCCESS",
  "success": true,
  "data": {
    "none": 0,
    "pending": 0,
    "processing": 0,
    "cancelling": 0,
    "ready": 50,
    "failed": 0
  }
}
```

<a id="错误码"></a>

<a id="h-ragapi-wiki-progress-errors"></a>

## 错误码

本接口可能返回的错误码如下，通用鉴权与服务开通错误码见 [Knowledge API 错误码](../rag-api-errors.md)。

| HTTP 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | `Index.InvalidParameter` | `index_id` 缺失或为空白 |
| 400 | `Index.IndexNotExist` | 知识库不存在或不在当前业务空间 |
