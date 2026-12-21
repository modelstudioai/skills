---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-delete-index
---

# 删除知识库

永久删除指定的知识库及其所有文档和切片。删除后无法恢复，请在调用前确认目标知识库已无业务依赖。

<a id="请求"></a>

<a id="h-ragapi-delete-index-endpoint"></a>

## 请求

POST`https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/delete`

<a id="h-ragapi-delete-index-prereq"></a>

用业务空间 ID 配置 [Knowledge API 地址](../rag-api-overview.md#h-ragapi-overview-endpoint)，并使用同一空间的[百炼 API Key 鉴权](../rag-api-authentication.md)。

> **警告**
>
> 此操作不可逆。删除后，该知识库下的所有文档、切片和索引数据将被一并移除，且无法恢复。请在调用前确认目标知识库已无业务依赖。

[请求体](#h-ragapi-delete-index-req) · [请求示例](#h-ragapi-delete-index-eg) · [返回字段](#h-ragapi-delete-index-dto) · [响应示例](#h-ragapi-delete-index-resp)

<a id="请求体"></a>

<a id="h-ragapi-delete-index-req"></a>

### 请求体

<a id="kb-in-index_id"></a>

`index_id`string必填

示例值 `your-kb-id`

要删除的知识库 ID，即[创建知识库并导入](rag-api-create-index.md)接口返回的 `data.pipelineId`。

<a id="请求示例"></a>

<a id="h-ragapi-delete-index-eg"></a>

### 请求示例

设置同一业务空间的 `WORKSPACE_ID` 和 `DASHSCOPE_API_KEY`。将 `YOUR_` 开头的值换成实际 ID。请先核对要删除的知识库 ID。

<a id="fig-code-group"></a>

<a id="fig-code-group-请求命令-tab"></a>

请求命令

<a id="code-code-group-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/delete" \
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

<a id="h-ragapi-delete-index-dto"></a>

## 返回字段

<a id="kb-out-code"></a>

`code`string

响应码，成功时为 `Success`。

<a id="kb-out-status_code"></a>

`status_code`integer

HTTP 状态码。

<a id="kb-out-success"></a>

`success`boolean

操作是否成功。

<a id="kb-out-message"></a>

`message`string

响应消息，成功时为 `success`。

<a id="kb-out-request_id"></a>

`request_id`string

请求唯一标识，排查问题时请提供此 ID。

<a id="kb-out-status"></a>

`status`string

请求状态，成功时为 `SUCCESS`。

<a id="响应示例"></a>

<a id="h-ragapi-delete-index-resp"></a>

### 响应示例

建库后如果删除请求返回 HTTP 400 和 `Index.IndexStatusError`，请稍后再查库名和 ID。确认仍是要删除的库后再重试。可参考[测试资源清理示例](../../../application-user-guide/agent-context/knowledge-base/integration/rag-knowledge-base-api-guide.md#3fb0970bd7enw)。

删除成功返回 200。

<a id="code-block"></a>

```json
{
  "code": "Success",
  "status_code": 200,
  "success": true,
  "message": "success",
  "request_id": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "status": "SUCCESS"
}
```
