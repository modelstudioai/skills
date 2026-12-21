---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-agent-deploy
---

# 发布 Agent

将 beta 草稿发布为新版本，版本号自增。

发布后[核对版本](rag-api-agent-get.md)。按服务类型使用同一个服务 ID 调用 [Search](../knowledge/knowledgesearch.md) 或 [Chat](../knowledge/knowledgechat.md)。

<a id="请求"></a>

<a id="h-ragapi-deploy-endpoint"></a>

## 请求

POST`https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/app/deploy`

<a id="h-ragapi-deploy-prereq"></a>

已获取阿里云百炼 API Key 与业务空间 ID，鉴权方式见[API 认证](../rag-api-authentication.md)。发布 Agent 需要知识库-修改权限，由[业务空间成员管理](https://bailian.console.aliyun.com/cn-beijing/settings/workspace)中的角色决定，详见[权限要求](rag-api-agent-overview.md)。

将指定 Agent 的 `beta` 版本发布为正式版本。发布后 Agent 状态变为 `deployed`，版本号递增为数字（如 `1`、`2` 等）。

> **说明**
>
> 并发发布后，请核对实际生效的版本。

[请求体](#h-ragapi-deploy-req) · [请求示例](#h-ragapi-deploy-eg) · [返回字段](#h-ragapi-deploy-dto) · [响应示例](#h-ragapi-deploy-resp) · [错误码](#h-ragapi-deploy-err)

<a id="请求体"></a>

<a id="h-ragapi-deploy-req"></a>

### 请求体

按字段组查找

-   [`data`](#kb-out-data)

点按完整路径选中后即可复制。

<a id="kb-in-agent_id"></a>

`agent_id`string必填

示例值 `aid-8f3a1b2c4d5e6f70`

Agent ID。

<a id="kb-in-agent_version_desc"></a>

`agent_version_desc`string可选

示例值 `新增防泄漏功能，优化检索参数`

本次发布的版本描述。

<a id="请求示例"></a>

<a id="h-ragapi-deploy-eg"></a>

### 请求示例

设置同一业务空间的 `WORKSPACE_ID` 和 `DASHSCOPE_API_KEY`。将 `YOUR_` 开头的值换成实际 ID。

<a id="fig-code-group"></a>

<a id="fig-code-group-请求命令-tab"></a>

请求命令

<a id="code-code-group-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/app/deploy" \
    --data '{
      "agent_id": "YOUR_AGENT_ID",
      "agent_version_desc": "新增防泄漏功能，优化检索参数"
    }'
```

<a id="fig-code-group-请求体-tab"></a>

请求体

<a id="code-code-group-请求体"></a>

```json
{
  "agent_id": "YOUR_AGENT_ID",
  "agent_version_desc": "新增防泄漏功能，优化检索参数"
}
```

<a id="返回字段"></a>

<a id="h-ragapi-deploy-dto"></a>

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

子字段（3）

<a id="kb-out-data--agent_id"></a>

`agent_id`string

data.agent\_id

Agent ID。

<a id="kb-out-data--agent_version"></a>

`agent_version`string

data.agent\_version

发布后的版本号，如 `1`、`2`。

<a id="kb-out-data--agent_status"></a>

`agent_status`string

data.agent\_status

Agent 状态，发布后为 `deployed`。

<a id="响应示例"></a>

<a id="h-ragapi-deploy-resp"></a>

### 响应示例

操作成功返回 200。

<a id="fig-code-group-2"></a>

<a id="fig-code-group-2-省略-tab"></a>

省略

<a id="code-code-group-2-省略"></a>

```json
{
  "request_id": "c3d4e5f6-a7b8-9012-cdef-123456789012",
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
  "request_id": "c3d4e5f6-a7b8-9012-cdef-123456789012",
  "status_code": 200,
  "code": "Success",
  "message": "",
  "status": "SUCCESS",
  "success": true,
  "data": {
    "agent_id": "aid-8f3a1b2c4d5e6f70",
    "agent_version": "2",
    "agent_status": "deployed"
  }
}
```

<a id="错误码"></a>

<a id="h-ragapi-deploy-err"></a>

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
