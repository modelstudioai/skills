---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-agent-copy
---

# 复制 Agent

复制已有 Agent，生成新的草稿。

<a id="请求"></a>

<a id="h-ragapi-copy-endpoint"></a>

## 请求

POST`https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/app/copy`

<a id="h-ragapi-copy-prereq"></a>

用同一业务空间的 ID 和百炼 API Key [配置 Knowledge API 鉴权](../rag-api-authentication.md)。复制 Agent 需要知识库-创建权限，由[业务空间成员管理](https://bailian.console.aliyun.com/cn-beijing/settings/workspace)中的角色决定，详见[权限要求](rag-api-agent-overview.md)。

复制指定 Agent，创建一个新的草稿 Agent。新 Agent 名称自动添加 `copy_` 前缀，版本号为 `beta`，状态为 `draft`，配置继承自源 Agent。

[请求体](#h-ragapi-copy-req) · [请求示例](#h-ragapi-copy-eg) · [返回字段](#h-ragapi-copy-dto) · [响应示例](#h-ragapi-copy-resp) · [错误码](#h-ragapi-copy-err)

<a id="请求体"></a>

<a id="h-ragapi-copy-req"></a>

### 请求体

按字段组查找

-   [`data`](#kb-out-data)

点按完整路径选中后即可复制。

<a id="kb-in-agent_id"></a>

`agent_id`string必填

示例值 `aid-8f3a1b2c4d5e6f70`

源 Agent ID。

<a id="请求示例"></a>

<a id="h-ragapi-copy-eg"></a>

### 请求示例

设置同一业务空间的 `WORKSPACE_ID` 和 `DASHSCOPE_API_KEY`。将 `YOUR_` 开头的值换成实际 ID。

<a id="fig-code-group"></a>

<a id="fig-code-group-请求命令-tab"></a>

请求命令

<a id="code-code-group-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/app/copy" \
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

<a id="h-ragapi-copy-dto"></a>

## 返回字段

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

子字段（4）

<a id="kb-out-data--agent_id"></a>

`agent_id`string

data.agent\_id

新创建的 Agent ID。

<a id="kb-out-data--agent_name"></a>

`agent_name`string

data.agent\_name

新 Agent 名称，自动添加 `copy_` 前缀。

<a id="kb-out-data--agent_version"></a>

`agent_version`string

data.agent\_version

Agent 版本号，复制后为 `beta`。

<a id="kb-out-data--agent_status"></a>

`agent_status`string

data.agent\_status

Agent 状态，复制后为 `draft`。

<a id="响应示例"></a>

<a id="h-ragapi-copy-resp"></a>

### 响应示例

操作成功返回 200。

<a id="code-block"></a>

```json
{
  "request_id": "a7b8c9d0-e1f2-3456-abcd-567890123456",
  "status_code": 200,
  "code": "Success",
  "message": "",
  "status": "SUCCESS",
  "success": true,
  "data": {
    "agent_id": "aid-9a0b1c2d3e4f5678",
    "agent_name": "copy_客服知识问答助手 v2",
    "agent_version": "beta",
    "agent_status": "draft"
  }
}
```

<a id="错误码"></a>

<a id="h-ragapi-copy-err"></a>

## 错误码

| HTTP 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | `Index.InvalidParameter` | 请求参数不合法，请检查参数是否完整且类型正确。 |

失败响应示例：

<a id="code-block-2"></a>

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
