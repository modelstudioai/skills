---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-wiki-submit-documents
---

# 指定文档提交 Wiki 生成

对指定文档提交 Wiki 生成，返回本次提交的条数统计

从[库内文档列表](../rag-api-documents/rag-api-list-documents.md)获取目标 ID。提交后[查看进度](rag-api-wiki-progress.md)并[核对各文档状态](../rag-api-documents/rag-api-list-file-details.md)。

<a id="请求"></a>

<a id="h-ragapi-wiki-submit-documents-endpoint"></a>

## 请求

POST`https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/indices/wiki/documents/submit`

<a id="h-ragapi-wiki-submit-documents-prereq"></a>

已完成 Endpoint 与鉴权配置，详见 [API 总览](../rag-api-overview.md)和[认证](../rag-api-authentication.md)。知识库需已开启 Wiki，开启方法见[创建知识库并导入](../rag-api-knowledge-base/rag-api-create-index.md)与[更新知识库](../rag-api-knowledge-base/rag-api-update-index.md)；Wiki 的适用范围见 [Wiki 与本体知识图谱](../../../application-user-guide/agent-context/knowledge-base/best-practices/rag-wiki.md)。

整库提交一轮生成用[按文档状态提交 Wiki 生成](rag-api-wiki-submit.md)。

不符合条件的文档仅计入 `skipped`，不会导致整个请求失败。`success` 仅表示提交请求已受理，汇总计数见 `submitted`、`skipped` 与 `failed`；整批文档均提交失败时，请求本身仍返回成功。逐篇失败原因可通过[查询文档列表](../rag-api-documents/rag-api-list-documents.md)或[查询文件详情列表](../rag-api-documents/rag-api-list-file-details.md)返回的 `wiki_error_message` 查看。

取消生成后，仅在撤销扫描完成前会返回 HTTP 409（`Index.WikiCancelInProgress`）。扫描完成后，即使仍有文档处于 `cancelling`，提交也会返回 HTTP 200 并跳过这些文档。如果指定的文档都在取消中，`submitted` 为 0。请[查询进度](rag-api-wiki-progress.md)，等 `processing` 和 `cancelling` 均为 0 后，再提交 `pending` 或 `failed` 的文档。

[请求体](#h-ragapi-wiki-submit-documents-req) · [请求示例](#h-ragapi-wiki-submit-documents-eg) · [返回字段](#h-ragapi-wiki-submit-documents-dto) · [响应示例](#h-ragapi-wiki-submit-documents-resp) · [错误码](#h-ragapi-wiki-submit-documents-errors)

<a id="请求体"></a>

<a id="h-ragapi-wiki-submit-documents-req"></a>

### 请求体

按字段组查找

-   [`data`](#kb-out-data)

点按完整路径选中后即可复制。

<a id="kb-in-index_id"></a>

`index_id`string必填

示例值 `x7k2m9q4zt`

知识库 ID，即[创建知识库并导入](../rag-api-knowledge-base/rag-api-create-index.md)返回的 `data.pipelineId`。

<a id="kb-in-doc_ids"></a>

`doc_ids`array<string>必填

从 `data.rows[].doc_id` 取值，每次提交 1–200 个文档 ID。

示例值 `["file_abc_123","file_def_456","file_ghi_789"]`

从[文档列表](../rag-api-documents/rag-api-list-documents.md)获取文档 ID。数组不能为空，单次最多传 200 项，重复 ID 也占用名额。例如，201 项即使全部相同，也会返回 HTTP 400 和 `Index.InvalidParameter`。每次出现都计入 `requested`，同一篇文档只生成一次。建议先去重再分批提交。

<a id="请求示例"></a>

<a id="h-ragapi-wiki-submit-documents-eg"></a>

### 请求示例

设置同一业务空间的 `WORKSPACE_ID` 和 `DASHSCOPE_API_KEY`。将 `YOUR_` 开头的值换成实际 ID。

<a id="fig-code-group"></a>

<a id="fig-code-group-请求命令-tab"></a>

请求命令

<a id="code-code-group-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/wiki/documents/submit" \
    --data '{
      "index_id": "YOUR_INDEX_ID",
      "doc_ids": [
        "YOUR_DOC_ID_1",
        "YOUR_DOC_ID_2",
        "YOUR_DOC_ID_3"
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
    "YOUR_DOC_ID_1",
    "YOUR_DOC_ID_2",
    "YOUR_DOC_ID_3"
  ]
}
```

<a id="返回字段"></a>

<a id="h-ragapi-wiki-submit-documents-dto"></a>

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

子字段（4）

<a id="kb-out-data--requested"></a>

`requested`integer

data.requested

本次请求的文档条数，等于 `submitted`、`skipped` 与 `failed` 之和。

<a id="kb-out-data--submitted"></a>

`submitted`integer

data.submitted

已提交生成的文档条数。生成异步进行，进展用[查询 Wiki 生成进度](rag-api-wiki-progress.md)查看。

<a id="kb-out-data--skipped"></a>

`skipped`integer

data.skipped

未提交的文档条数。导入未完成、已生成成功、正在生成或取消中、以及在本知识库下查不到的文档都计入这一档，不报错。

<a id="kb-out-data--failed"></a>

`failed`integer

data.failed

提交失败的文档条数。这些文档已置为生成失败，可再次提交重投。逐篇失败原因用[查询文档列表](../rag-api-documents/rag-api-list-documents.md)或[查询文件详情列表](../rag-api-documents/rag-api-list-file-details.md)返回的 `wiki_error_message` 查看。

<a id="响应示例"></a>

<a id="h-ragapi-wiki-submit-documents-resp"></a>

### 响应示例

请求成功返回 200。

<a id="fig-code-group-2"></a>

<a id="fig-code-group-2-部分文档被跳过-tab"></a>

部分文档被跳过

<a id="code-code-group-2-部分文档被跳过"></a>

```json
{
  "request_id": "4b8e2d05-71f9-9c36-a05d-3e7b1c9f8240",
  "status_code": 200,
  "code": "Success",
  "message": "success",
  "status": "SUCCESS",
  "success": true,
  "data": {
    "requested": 3,
    "submitted": 2,
    "skipped": 1,
    "failed": 0
  }
}
```

<a id="fig-code-group-2-全部文档失败-tab"></a>

全部文档失败

<a id="code-code-group-2-全部文档失败"></a>

```json
{
  "request_id": "1f6c93a8-40b2-97e5-8d14-6a2e5b7c0391",
  "status_code": 200,
  "code": "Success",
  "message": "success",
  "status": "SUCCESS",
  "success": true,
  "data": {
    "requested": 3,
    "submitted": 0,
    "skipped": 0,
    "failed": 3
  }
}
```

<a id="错误码"></a>

<a id="h-ragapi-wiki-submit-documents-errors"></a>

## 错误码

本接口可能返回的错误码如下，通用鉴权与服务开通错误码见 [Knowledge API 错误码](../rag-api-errors.md)。

| HTTP 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | `Index.InvalidParameter` | 参数缺失、`doc_ids` 为空数组或条数越界，按 `message` 定位字段 |
| 400 | `Index.IndexNotExist` | 知识库不存在或不在当前业务空间 |
| 400 | `Index.WikiPreconditionNotMet` | 知识库刚创建、尚未就绪，稍后重试 |
| 400 | `Index.WikiNotEnabled` | 知识库未开启 Wiki |
| 409 | `Index.WikiCancelInProgress` | 取消请求已受理，撤销扫描尚未完成。请退避后[轮询进度](rag-api-wiki-progress.md)，等 `processing` 和 `cancelling` 均为 0 后，只重新提交 `pending` 或 `failed` 的文档。 |
