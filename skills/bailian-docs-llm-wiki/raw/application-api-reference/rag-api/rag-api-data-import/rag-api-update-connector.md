---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-update-connector
---

# 开启或关闭数据集 ACL

开启或关闭文件数据集的 ACL 权限。关闭成功后清空数据集内文件的当前权限。

设置文件数据集的访问控制列表（ACL）。

启用后按来源检查权限。手动上传或 OSS 文件可[批量设置文件 ACL](rag-api-batch-update-file-acl.md)，钉钉文档按[权限同步步骤](../../../application-user-guide/agent-context/knowledge-base/best-practices/acl-best-practice.md)验证。

<a id="请求"></a>

<a id="h-ragapi-update-connector-endpoint"></a>

## 请求

POST`https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/connector/dash/updateConnector`

<a id="h-ragapi-update-connector-prereq"></a>

使用目标业务空间的 [API Key](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key)。接口沿用 [Knowledge API 地址](../rag-api-overview.md)和[鉴权方式](../rag-api-authentication.md)，路径前缀为 `/api/v1/connector/dash/`。

> **警告**
>
> `aclEnabled` 传 `false` 时，服务端会查询知识库引用情况；关闭成功后清空数据集内文件的当前权限。

[请求体](#h-ragapi-update-connector-req) · [请求示例](#h-ragapi-update-connector-eg) · [返回字段](#h-ragapi-update-connector-dto) · [响应示例](#h-ragapi-update-connector-resp) · [错误码](#h-ragapi-update-connector-err)

<a id="请求体"></a>

<a id="h-ragapi-update-connector-req"></a>

### 请求体

按字段组查找

-   [`data`](#kb-out-data)

点按完整路径选中后即可复制。

<a id="kb-in-connectorId"></a>

`connectorId`string必填

示例值 `conn_abc123`

当前工作空间内目标 FILE 数据集的 ID。

<a id="kb-in-aclEnabled"></a>

`aclEnabled`boolean必填

示例值 `true`

传 JSON 布尔值。`true` 开启 ACL，服务端先校验当前业务空间是否具备开启资格。`false` 关闭 ACL，服务端先查询知识库引用情况。关闭成功后清空当前文件权限。

<a id="请求示例"></a>

<a id="h-ragapi-update-connector-eg"></a>

### 请求示例

设置同一业务空间的 `WORKSPACE_ID` 和 `DASHSCOPE_API_KEY`。如果已配置 `BASE_URL` 和 `BAILIAN_API_KEY`，请将地址中的业务空间 ID 用作 `WORKSPACE_ID`，将同一 API Key 用作 `DASHSCOPE_API_KEY`。用[查询数据集](rag-api-get-connector.md)返回的 `data.connectorId` 替换 `YOUR_CONNECTOR_ID`。

<a id="sec-tabs"></a>

<a id="开启-acl"></a>

<a id="开启-acl-h4"></a>

#### 开启 ACL

仅接受布尔值。`"true"` 和 `null` 均无效。

<a id="fig-code-group"></a>

<a id="fig-code-group-请求命令-tab"></a>

请求命令

<a id="code-code-group-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/connector/dash/updateConnector" \
    --data '{
      "connectorId": "YOUR_CONNECTOR_ID",
      "aclEnabled": true
    }'
```

<a id="fig-code-group-请求体-tab"></a>

请求体

<a id="code-code-group-请求体"></a>

```json
{
  "connectorId": "YOUR_CONNECTOR_ID",
  "aclEnabled": true
}
```

<a id="关闭-acl"></a>

<a id="关闭-acl-h4"></a>

#### 关闭 ACL

**关闭成功会清空文件权限。** 重新开启后，请重新配置并核对权限。

<a id="fig-code-group-2"></a>

<a id="fig-code-group-2-请求命令-tab"></a>

请求命令

<a id="code-code-group-2-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/connector/dash/updateConnector" \
    --data '{
      "connectorId": "YOUR_CONNECTOR_ID",
      "aclEnabled": false
    }'
```

<a id="fig-code-group-2-请求体-tab"></a>

请求体

<a id="code-code-group-2-请求体"></a>

```json
{
  "connectorId": "YOUR_CONNECTOR_ID",
  "aclEnabled": false
}
```

<a id="返回字段"></a>

<a id="h-ragapi-update-connector-dto"></a>

## 返回字段

更新成功后返回数据集 ID。用这个 ID [查询数据集](rag-api-get-connector.md#kb-out-data--aclEnabled)，核对 `data.aclEnabled` 是否与请求值一致。

<a id="kb-out-code"></a>

`code`string

成功时为 `Success`，失败时为业务错误码。

<a id="kb-out-message"></a>

`message`string

结果提示。成功时通常为空字符串，失败时说明原因。

<a id="kb-out-requestId"></a>

`requestId`string

请求唯一标识，排查问题时请提供此 ID。

<a id="kb-out-data"></a>

`data`object

更新结果。

子字段（1）

<a id="kb-out-data--connectorId"></a>

`connectorId`string

data.connectorId

成功时返回本次更新的数据集 ID。

<a id="kb-out-status"></a>

`status`integer

业务状态码。成功时为 `200`。失败时也可能为 `200`，请检查 `code`，再读取 `data`。

<a id="kb-out-status_code"></a>

`status_code`integer

部分响应包含此状态码。请先检查 `code`，如果返回了 `status`，再核对其值。

<a id="响应示例"></a>

<a id="h-ragapi-update-connector-resp"></a>

### 响应示例

先检查 `code` 是否为 `Success`，再读取 `data.connectorId`。

<a id="code-block"></a>

```json
{
  "code": "Success",
  "message": "",
  "requestId": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "data": {
    "connectorId": "conn_abc123"
  },
  "status": 200
}
```

包含 `status_code` 的响应示例

<a id="code-block-2"></a>

```json
{
  "code": "Success",
  "status_code": 200,
  "data": {
    "connectorId": "conn_abc123"
  },
  "requestId": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"
}
```

<a id="错误码"></a>

<a id="h-ragapi-update-connector-err"></a>

## 错误码

| 状态码 | 错误码 `code` | 说明 |
| --- | --- | --- |
| 400 | `InvalidParameter` | 请求参数无效。`message` 示例：`Required parameter missing or invalid.` |
| 401 | `InvalidApiKey` | 鉴权失败，API Key 无效或缺失。`message` 示例：`Invalid API-key provided.` |

HTTP 200 也可能表示业务失败。先检查 `code` 是否为 `Success`，再读取 `data`。部分响应只含 `status_code`，不含 `status`。

开启 ACL 失败时，`message` 可能为 `当前工作空间没有符合条件的企业级知识库，无法开启 ACL` 或 `暂时无法查询开启资格，请稍后重试`。关闭 ACL 失败时，`message` 可能为 `数据集已被知识库引用，无法关闭 ACL` 或 `暂时无法查询知识库引用，请稍后重试`。

省略 `aclEnabled`、传入字符串 `"true"` 或传入 `null` 时，HTTP 状态码和响应体中的 `status` 都可能为 `200`，但 `code` 为 `InvalidParameter`，且没有 `data`。此时更新未生效。
