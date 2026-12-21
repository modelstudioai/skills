---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-get-connector
---

# 查询数据集

查询指定数据集的详细信息。可通过数据集 ID 或名称查询，至少传入其中一个参数。

按 ID 或名称查询数据集。返回的 `data.aclEnabled` 表示文件 ACL 是否已开启。

<a id="请求"></a>

<a id="h-ragapi-get-connector-endpoint"></a>

## 请求

POST`https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/connector/dash/getConnector`

<a id="h-ragapi-get-connector-prereq"></a>

在目标业务空间[获取百炼 API Key](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key)，按[鉴权说明](../rag-api-authentication.md)配置请求头。数据导入接口使用 [Knowledge API 地址](../rag-api-overview.md#h-ragapi-overview-endpoint)，路径以 `/api/v1/connector/dash/` 开头。

> **说明**
>
> `connectorId` 和 `connectorName` 至少需要传入一个。两者都传入时，以 `connectorId` 为准。

[请求体](#h-ragapi-get-connector-req) · [请求示例](#h-ragapi-get-connector-eg) · [返回字段](#h-ragapi-get-connector-dto) · [响应示例](#h-ragapi-get-connector-resp) · [错误码](#h-ragapi-get-connector-err)

<a id="请求体"></a>

<a id="h-ragapi-get-connector-req"></a>

### 请求体

按字段组查找

-   [`data`](#kb-out-data)

点按完整路径选中后即可复制。

<a id="kb-in-connectorId"></a>

`connectorId`string至少填一项

示例值 `conn_abc123`

数据集 ID。同时提供名称时，优先使用 ID。

<a id="kb-in-connectorName"></a>

`connectorName`string至少填一项

数据集名称，最长 20 个字符。省略 `connectorId` 时必填。

<a id="请求示例"></a>

<a id="h-ragapi-get-connector-eg"></a>

### 请求示例

设置同一业务空间的 `WORKSPACE_ID` 和 `DASHSCOPE_API_KEY`。如果已配置 `BASE_URL` 和 `BAILIAN_API_KEY`，请将地址中的业务空间 ID 用作 `WORKSPACE_ID`，将同一 API Key 用作 `DASHSCOPE_API_KEY`。

<a id="sec-tabs"></a>

<a id="按-id"></a>

<a id="按-id-h4"></a>

#### 按 ID

将 `YOUR_CONNECTOR_ID` 换成数据集 ID。

<a id="fig-code-group"></a>

<a id="fig-code-group-请求命令-tab"></a>

请求命令

<a id="code-code-group-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/connector/dash/getConnector" \
    --data '{
      "connectorId": "YOUR_CONNECTOR_ID"
    }'
```

<a id="fig-code-group-请求体-tab"></a>

请求体

<a id="code-code-group-请求体"></a>

```json
{
  "connectorId": "YOUR_CONNECTOR_ID"
}
```

<a id="按名称"></a>

<a id="按名称-h4"></a>

#### 按名称

将示例名称换成实际的数据集名称。

<a id="fig-code-group-2"></a>

<a id="fig-code-group-2-请求命令-tab"></a>

请求命令

<a id="code-code-group-2-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/connector/dash/getConnector" \
    --data '{
      "connectorName": "产品文档数据集"
    }'
```

<a id="fig-code-group-2-请求体-tab"></a>

请求体

<a id="code-code-group-2-请求体"></a>

```json
{
  "connectorName": "产品文档数据集"
}
```

<a id="返回字段"></a>

<a id="h-ragapi-get-connector-dto"></a>

## 返回字段

核对 `data.connectorId` 和 `data.connectorName`。要更改 `data.aclEnabled`，请调用[设置数据集 ACL](rag-api-update-connector.md)。

<a id="kb-out-code"></a>

`code`string

响应码，成功时为 `Success`。

<a id="kb-out-message"></a>

`message`string

结果提示。成功时通常为空字符串，失败时说明原因。

<a id="kb-out-requestId"></a>

`requestId`string

请求唯一标识，排查问题时请提供此 ID。

<a id="kb-out-data"></a>

`data`object

本次请求的返回数据。

子字段（8）

<a id="kb-out-data--connectorId"></a>

`connectorId`string

data.connectorId

数据集 ID。

<a id="kb-out-data--connectorName"></a>

`connectorName`string

data.connectorName

数据集名称。

<a id="kb-out-data--connectorType"></a>

`connectorType`string

data.connectorType

数据集类型，当前仅支持 FILE。

<a id="kb-out-data--connectorSubType"></a>

`connectorSubType`string

data.connectorSubType

数据集子类型，如 `UNSTRUCTURED`。

<a id="kb-out-data--description"></a>

`description`string

data.description

数据集描述。

<a id="kb-out-data--gmtCreate"></a>

`gmtCreate`string

data.gmtCreate

创建时间，格式 `YYYY-MM-DD HH:mm:ss`。

<a id="kb-out-data--gmtModified"></a>

`gmtModified`string

data.gmtModified

最后修改时间，格式 `YYYY-MM-DD HH:mm:ss`。

<a id="kb-out-data--aclEnabled"></a>

`aclEnabled`boolean

data.aclEnabled

文件数据集当前的 ACL 开关。`true` 表示已开启，`false` 表示已关闭。

<a id="kb-out-status"></a>

`status`integer

业务状态码。成功时为 `200`，参数错误时可能为 `400`。先检查 `code`，再读取 `data`。

<a id="响应示例"></a>

<a id="h-ragapi-get-connector-resp"></a>

### 响应示例

示例中的数据集未开启 ACL。

<a id="code-block"></a>

```json
{
  "code": "Success",
  "message": "",
  "messageUnmodified": false,
  "requestId": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "data": {
    "connectorId": "conn_abc123",
    "connectorName": "产品文档数据集",
    "connectorType": "FILE",
    "connectorSubType": "UNSTRUCTURED",
    "description": "用于导入产品文档的文件数据集",
    "gmtCreate": "2026-03-16 16:13:26",
    "gmtModified": "2026-03-16 16:13:26",
    "aclEnabled": false
  },
  "status": 200
}
```

<a id="错误码"></a>

<a id="h-ragapi-get-connector-err"></a>

## 错误码

| 状态码 | 错误码 `code` | 说明 |
| --- | --- | --- |
| 400 | `InvalidParameter` | 请求参数无效。`message` 示例：`Required parameter missing or invalid.` |
| 401 | `InvalidApiKey` | 鉴权失败，API Key 无效或缺失。`message` 示例：`Invalid API-key provided.` |

HTTP 200 也可能表示业务失败。先检查 `code` 是否为 `Success`，再读取 `data`。部分响应只含 `status_code`，不含 `status`。

同时省略 `connectorId` 和 `connectorName` 时，可能返回 HTTP 200、`status=400` 和 `code=InvalidParameter`，且不包含 `data`。
