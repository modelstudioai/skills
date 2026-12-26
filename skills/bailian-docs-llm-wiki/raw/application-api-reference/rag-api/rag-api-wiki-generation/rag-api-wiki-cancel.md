---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-wiki-cancel
---

# 取消生成

中断知识库当前正在进行的 Wiki 生成

取消当前生成任务后，[复查进度](rag-api-wiki-progress.md)。要修改后续生成配置，请[更新知识库](../rag-api-knowledge-base/rag-api-update-index.md)。

<a id="请求"></a>

<a id="h-ragapi-wiki-cancel-endpoint"></a>

## 请求

POST`https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/indices/wiki/cancel`

<a id="h-ragapi-wiki-cancel-prereq"></a>

已完成 Endpoint 与鉴权配置，详见 [API 总览](../rag-api-overview.md)和[认证](../rag-api-authentication.md)。知识库需已开启 Wiki，开启方法见[创建知识库并导入](../rag-api-knowledge-base/rag-api-create-index.md)与[更新知识库](../rag-api-knowledge-base/rag-api-update-index.md)；Wiki 的适用范围见 [Wiki 与本体知识图谱](../../../application-user-guide/agent-context/knowledge-base/best-practices/rag-wiki.md)。

把生成中的文档从本轮撤下。已生成成功的页面原样保留，本接口不改变知识库的 Wiki 开启状态。

取消操作是异步的，服务会尽力撤销生成任务。请求成功仅表示已受理。请轮询[生成进度](rag-api-wiki-progress.md)，等 `processing` 和 `cancelling` 均为 0 后再提交。文档最终可能处于 `pending`、`ready` 或 `failed`，其中 `pending` 和 `failed` 可以重新提交。

重复调用不会重复撤销同一篇文档。从受理取消请求到后台扫描将生成中的文档标记为 `cancelling` 这段时间内，[按状态提交](rag-api-wiki-submit.md)和[按文档提交](rag-api-wiki-submit-documents.md)均返回 HTTP 409（`Index.WikiCancelInProgress`），请退避后轮询生成进度，等上述两项计数归零再重试。扫描完成后，两种提交都会跳过仍在取消中的文档并返回 HTTP 200。

[请求体](#h-ragapi-wiki-cancel-req) · [请求示例](#h-ragapi-wiki-cancel-eg) · [返回字段](#h-ragapi-wiki-cancel-dto) · [响应示例](#h-ragapi-wiki-cancel-resp) · [错误码](#h-ragapi-wiki-cancel-errors)

<a id="请求体"></a>

<a id="h-ragapi-wiki-cancel-req"></a>

### 请求体

按字段组查找

-   [`data`](#kb-out-data)

点按完整路径选中后即可复制。

<a id="kb-in-index_id"></a>

`index_id`string必填

示例值 `x7k2m9q4zt`

知识库 ID，即[创建知识库并导入](../rag-api-knowledge-base/rag-api-create-index.md)返回的 `data.pipelineId`。取消范围为该知识库当前这一轮生成。

<a id="请求示例"></a>

<a id="h-ragapi-wiki-cancel-eg"></a>

### 请求示例

设置同一业务空间的 `WORKSPACE_ID` 和 `DASHSCOPE_API_KEY`。将 `YOUR_` 开头的值换成实际 ID。

<a id="fig-code-group"></a>

<a id="fig-code-group-请求命令-tab"></a>

请求命令

<a id="code-code-group-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/wiki/cancel" \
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

<a id="h-ragapi-wiki-cancel-dto"></a>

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

取消是否已受理，成功时为 `true`。不返回撤销条数，[查询生成进度](rag-api-wiki-progress.md)按状态汇总文档数量，不返回单篇文档的状态。

<a id="响应示例"></a>

<a id="h-ragapi-wiki-cancel-resp"></a>

### 响应示例

请求成功返回 200。

<a id="code-block"></a>

```json
{
  "request_id": "3e9a70c2-58d1-94b6-a2f7-0c5b8d3e1647",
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

<a id="h-ragapi-wiki-cancel-errors"></a>

## 错误码

本接口可能返回的错误码如下，通用鉴权与服务开通错误码见 [Knowledge API 错误码](../rag-api-errors.md)。

| HTTP 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | `Index.InvalidParameter` | `index_id` 缺失或为空白 |
| 400 | `Index.IndexNotExist` | 知识库不存在或不在当前业务空间 |
| 400 | `Index.WikiPreconditionNotMet` | 知识库刚创建、尚未就绪，稍后重试 |
| 400 | `Index.WikiNotEnabled` | 知识库未开启 Wiki |
