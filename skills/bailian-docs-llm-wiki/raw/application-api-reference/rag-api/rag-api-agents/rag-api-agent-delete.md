---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-agent-delete
---

# 删除 Agent

软删除 Agent，标记状态为 deleted，接口幂等。

<a id="请求"></a>

<a id="h-ragapi-delete-endpoint"></a>

## 请求

POST`https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/app/delete`

<a id="h-ragapi-delete-prereq"></a>

用同一业务空间的 ID 和百炼 API Key [配置 Knowledge API 鉴权](../rag-api-authentication.md)。删除 Agent 需要知识库-删除权限，由[业务空间成员管理](https://bailian.console.aliyun.com/cn-beijing/settings/workspace)中的角色决定，详见[权限要求](rag-api-agent-overview.md)。

删除指定的 Agent 后，状态变为 `deleted`，该 Agent 无法再用于问答或检索。重复删除不会返回错误。

> **警告**
>
> 删除操作不可逆，删除后 Agent 无法恢复，关联的 `agent_id` 将无法用于 [`knowledge/search`](../knowledge/knowledgesearch.md) 和 [`knowledge/chat`](../knowledge/knowledgechat.md) 调用。

[请求体](#h-ragapi-delete-req) · [请求示例](#h-ragapi-delete-eg) · [返回字段](#h-ragapi-delete-dto) · [响应示例](#h-ragapi-delete-resp) · [错误码](#h-ragapi-delete-err)

<a id="请求体"></a>

<a id="h-ragapi-delete-req"></a>

### 请求体

按字段组查找

-   [`data`](#kb-out-data)

点按完整路径选中后即可复制。

<a id="kb-in-agent_id"></a>

`agent_id`string必填

示例值 `aid-8f3a1b2c4d5e6f70`

Agent ID。

<a id="请求示例"></a>

<a id="h-ragapi-delete-eg"></a>

### 请求示例

设置同一业务空间的 `WORKSPACE_ID` 和 `DASHSCOPE_API_KEY`。将 `YOUR_` 开头的值换成实际 ID。

<a id="fig-code-group"></a>

<a id="fig-code-group-请求命令-tab"></a>

请求命令

<a id="code-code-group-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/app/delete" \
    --data '{
      "agent_id": "YOUR_AGENT_ID"
    }'
```

<a id="fig-code-group-请求体-tab"></a>

请求体

<a id="code-code-group-请求体"></a>

```json
{
  "agent_id": "YOUR_AGENT_ID"
}
```

<a id="返回字段"></a>

<a id="h-ragapi-delete-dto"></a>

## 返回字段

成功响应可能省略 `data`。请保存创建时返回的 `agent_id`，用它[查询服务状态](rag-api-agent-list.md)。

<a id="kb-out-request_id"></a>

`request_id`string

请求唯一标识，排查问题时请提供此 ID。

<a id="kb-out-status_code"></a>

`status_code`integer

HTTP 状态码。

<a id="kb-out-code"></a>

`code`string

响应码，成功时为 `Success`。

<a id="kb-out-message"></a>

`message`string

提示信息。

<a id="kb-out-status"></a>

`status`string

请求状态：`SUCCESS` 或 `FAILED`。

<a id="kb-out-success"></a>

`success`boolean

请求是否成功。

<a id="kb-out-data"></a>

`data`object

本次操作的返回数据。

子字段（2）

<a id="kb-out-data--agent_id"></a>

`agent_id`string

data.agent\_id

Agent ID。

<a id="kb-out-data--agent_status"></a>

`agent_status`string

data.agent\_status

Agent 状态，删除后为 `deleted`。

<a id="响应示例"></a>

<a id="h-ragapi-delete-resp"></a>

### 响应示例

操作成功返回 200。

<a id="fig-code-group-2"></a>

<a id="fig-code-group-2-省略-tab"></a>

省略

<a id="code-code-group-2-省略"></a>

```json
{
  "request_id": "d4e5f6a7-b8c9-0123-defa-234567890123",
  "status_code": 200,
  "code": "Success",
  "message": "",
  "status": "SUCCESS",
  "success": true
}
```

<a id="fig-code-group-2-包含-tab"></a>

包含

<a id="code-code-group-2-包含"></a>

```json
{
  "request_id": "d4e5f6a7-b8c9-0123-defa-234567890123",
  "status_code": 200,
  "code": "Success",
  "message": "",
  "status": "SUCCESS",
  "success": true,
  "data": {
    "agent_id": "aid-8f3a1b2c4d5e6f70",
    "agent_status": "deleted"
  }
}
```

<a id="错误码"></a>

<a id="h-ragapi-delete-err"></a>

## 错误码

| HTTP 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | `Index.InvalidParameter` | 请求参数不合法，请检查参数是否完整且类型正确。 |

失败响应示例：

<a id="code-block"></a>

```json
{
  "request_id": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "status_code": 400,
  "code": "Index.InvalidParameter",
  "message": "请求参数不合法，请检查参数是否完整且类型正确。",
  "status": "FAILED",
  "success": false
}
```
