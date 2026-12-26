---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-wiki-submit
---

# 按文档状态提交 Wiki 生成

按文档状态筛选整库文档，批量提交 Wiki 生成

只处理指定的文档 ID 时使用[指定文档提交 Wiki 生成](rag-api-wiki-submit-documents.md)。提交后[查询进度](rag-api-wiki-progress.md)并[核对各文档结果](../rag-api-documents/rag-api-list-file-details.md)。

<a id="请求"></a>

<a id="h-ragapi-wiki-submit-endpoint"></a>

## 请求

POST`https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/indices/wiki/submit`

<a id="h-ragapi-wiki-submit-prereq"></a>

已完成 Endpoint 与鉴权配置，详见 [API 总览](../rag-api-overview.md)和[认证](../rag-api-authentication.md)。知识库需已开启 Wiki，开启方法见[创建知识库并导入](../rag-api-knowledge-base/rag-api-create-index.md)与[更新知识库](../rag-api-knowledge-base/rag-api-update-index.md)；Wiki 的适用范围见 [Wiki 与本体知识图谱](../../../application-user-guide/agent-context/knowledge-base/best-practices/rag-wiki.md)。

提交范围由 `doc_status` 决定。返回只代表已受理，生成异步进行，进展用[查询 Wiki 生成进度](rag-api-wiki-progress.md)查看。只提交指定若干文档时用[指定文档提交 Wiki 生成](rag-api-wiki-submit-documents.md)。

重复提交是安全的：同一篇文档不会被重复生成，已在生成中或已生成成功的文档会被跳过。

取消生成后，仅在撤销扫描完成前会返回 HTTP 409（`Index.WikiCancelInProgress`）。扫描完成后，即使仍有文档处于 `cancelling`，提交也会返回 HTTP 200 并跳过这些文档。请[查询进度](rag-api-wiki-progress.md)，等 `processing` 和 `cancelling` 均为 0 后，再提交 `pending` 或 `failed` 的文档。

[请求体](#h-ragapi-wiki-submit-req) · [请求示例](#h-ragapi-wiki-submit-eg) · [返回字段](#h-ragapi-wiki-submit-dto) · [响应示例](#h-ragapi-wiki-submit-resp) · [错误码](#h-ragapi-wiki-submit-errors)

<a id="请求体"></a>

<a id="h-ragapi-wiki-submit-req"></a>

### 请求体

按字段组查找

-   [`data`](#kb-out-data)

点按完整路径选中后即可复制。

<a id="kb-in-index_id"></a>

`index_id`string必填

示例值 `x7k2m9q4zt`

知识库 ID，即[创建知识库并导入](../rag-api-knowledge-base/rag-api-create-index.md)返回的 `data.pipelineId`。

<a id="kb-in-doc_status"></a>

`doc_status`string可选

默认值为 `PENDING`。

示例值 `FAILED`

本次要提交生成的文档状态。  
`PENDING` 只提交待提交的文档，`ALL` 一并提交无需处理、待提交与生成失败的文档，`FAILED` 只重投生成失败的文档。  
生成中与已生成成功的文档都不在范围内。

<a id="请求示例"></a>

<a id="h-ragapi-wiki-submit-eg"></a>

### 请求示例

设置同一业务空间的 `WORKSPACE_ID` 和 `DASHSCOPE_API_KEY`。将 `YOUR_` 开头的值换成实际 ID。

<a id="sec-tabs"></a>

<a id="待提交"></a>

<a id="待提交-h4"></a>

#### 待提交

<a id="fig-code-group"></a>

<a id="fig-code-group-请求命令-tab"></a>

请求命令

<a id="code-code-group-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/wiki/submit" \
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

<a id="重试失败"></a>

<a id="重试失败-h4"></a>

#### 重试失败

<a id="fig-code-group-2"></a>

<a id="fig-code-group-2-请求命令-tab"></a>

请求命令

<a id="code-code-group-2-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/wiki/submit" \
    --data '{
      "index_id": "YOUR_INDEX_ID",
      "doc_status": "FAILED"
    }'
```

<a id="fig-code-group-2-请求体-tab"></a>

请求体

<a id="code-code-group-2-请求体"></a>

```json
{
  "index_id": "YOUR_INDEX_ID",
  "doc_status": "FAILED"
}
```

<a id="返回字段"></a>

<a id="h-ragapi-wiki-submit-dto"></a>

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

子字段（1）

<a id="kb-out-data--accepted"></a>

`accepted`boolean

data.accepted

提交是否已受理，成功时为 `true`。生成异步进行，进展用[查询 Wiki 生成进度](rag-api-wiki-progress.md)查看。

<a id="响应示例"></a>

<a id="h-ragapi-wiki-submit-resp"></a>

### 响应示例

请求成功返回 200。

<a id="fig-code-group-3"></a>

<a id="fig-code-group-3-按待提交状态提交-tab"></a>

按待提交状态提交

<a id="code-code-group-3-按待提交状态提交"></a>

```json
{
  "request_id": "2a7f5c19-63d8-9b40-8e21-5f0a7c3d9416",
  "status_code": 200,
  "code": "Success",
  "message": "success",
  "status": "SUCCESS",
  "success": true,
  "data": {
    "accepted": true
  }
}
```

<a id="fig-code-group-3-按生成失败状态重投-tab"></a>

按生成失败状态重投

<a id="code-code-group-3-按生成失败状态重投"></a>

```json
{
  "request_id": "9d1b48e7-25c3-9a60-b7f4-8e2d6a1c0537",
  "status_code": 200,
  "code": "Success",
  "message": "success",
  "status": "SUCCESS",
  "success": true,
  "data": {
    "accepted": true
  }
}
```

<a id="错误码"></a>

<a id="h-ragapi-wiki-submit-errors"></a>

## 错误码

本接口可能返回的错误码如下，通用鉴权与服务开通错误码见 [Knowledge API 错误码](../rag-api-errors.md)。

| HTTP 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | `Index.InvalidParameter` | 参数缺失、非法或取值不受支持，按 `message` 定位字段 |
| 400 | `Index.IndexNotExist` | 知识库不存在或不在当前业务空间 |
| 400 | `Index.WikiPreconditionNotMet` | 知识库刚创建、尚未就绪，稍后重试 |
| 400 | `Index.WikiNotEnabled` | 知识库未开启 Wiki |
| 409 | `Index.WikiCancelInProgress` | 取消请求已受理，撤销扫描尚未完成。请退避后[轮询进度](rag-api-wiki-progress.md)，等 `processing` 和 `cancelling` 均为 0 后，再将 `doc_status` 设为 `PENDING` 或 `FAILED` 重新提交。 |
