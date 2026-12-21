---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-add-connector
---

# 新增数据集

创建新的数据集，用于管理数据导入来源。

创建文件数据集，保存返回的 `connectorId`，用于管理类目和文件权限。

<a id="请求"></a>

<a id="h-ragapi-add-connector-endpoint"></a>

## 请求

POST`https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/connector/dash/addConnector`

<a id="h-ragapi-add-connector-prereq"></a>

在目标业务空间[获取百炼 API Key](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key)，按[鉴权说明](../rag-api-authentication.md)配置请求头。数据导入接口使用 [Knowledge API 地址](../rag-api-overview.md#h-ragapi-overview-endpoint)，路径以 `/api/v1/connector/dash/` 开头。

> **说明**
>
> 当前 `connectorType` 仅支持 `FILE` 类型。`storeType` 为 `CUSTOM` 时需要额外传入 `regionId` 和 `bucketName`。

[请求体](#h-ragapi-add-connector-req) · [请求示例](#h-ragapi-add-connector-eg) · [返回字段](#h-ragapi-add-connector-dto) · [响应示例](#h-ragapi-add-connector-resp) · [错误码](#h-ragapi-add-connector-err)

<a id="请求体"></a>

<a id="h-ragapi-add-connector-req"></a>

### 请求体

按字段组查找

-   [`fileConnectorConfig`](#kb-in-fileConnectorConfig)
-   [`data`](#kb-out-data)

点按完整路径选中后即可复制。

<a id="kb-in-connectorType"></a>

`connectorType`string必填

示例值 `FILE`

数据集类型，当前仅支持 `FILE`。

<a id="kb-in-connectorName"></a>

`connectorName`string必填

示例值 `产品文档数据集`

数据集名称，长度 1–20 个字符。

<a id="kb-in-description"></a>

`description`string必填

示例值 `用于导入产品文档的文件数据集`

数据集描述信息，长度 1–200 个字符。

<a id="kb-in-fileConnectorConfig"></a>

`fileConnectorConfig`object必填

示例值 `{"storeType":"PLATFORM"}`

文件数据集配置。

子字段（3）

<a id="kb-in-fileConnectorConfig--storeType"></a>

`storeType`string必填

fileConnectorConfig.storeType

示例值 `PLATFORM`

存储类型。`PLATFORM` 使用平台托管存储，`CUSTOM` 使用自定义 OSS Bucket。

<a id="kb-in-fileConnectorConfig--regionId"></a>

`regionId`string条件必填

fileConnectorConfig.regionId

OSS 地域 ID，当 storeType 为 `CUSTOM` 时需要。

<a id="kb-in-fileConnectorConfig--bucketName"></a>

`bucketName`string条件必填

fileConnectorConfig.bucketName

OSS Bucket 名称，当 storeType 为 `CUSTOM` 时需要。

<a id="kb-in-aclEnabled"></a>

`aclEnabled`boolean可选

默认 `false`。传 `true` 时，服务端先校验当前业务空间是否具备开启 ACL 的资格。仅接受 JSON 布尔值，不能传字符串或显式 `null`。

<a id="请求示例"></a>

<a id="h-ragapi-add-connector-eg"></a>

### 请求示例

设置同一业务空间的 `WORKSPACE_ID` 和 `DASHSCOPE_API_KEY`。如果已配置 `BASE_URL` 和 `BAILIAN_API_KEY`，请将地址中的业务空间 ID 用作 `WORKSPACE_ID`，将同一 API Key 用作 `DASHSCOPE_API_KEY`。执行前请替换示例中的数据集名称。

<a id="sec-tabs"></a>

<a id="平台托管"></a>

<a id="平台托管-h4"></a>

#### 平台托管

省略 `aclEnabled`，默认关闭 ACL。

<a id="fig-code-group"></a>

<a id="fig-code-group-请求命令-tab"></a>

请求命令

<a id="code-code-group-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/connector/dash/addConnector" \
    --data '{
      "connectorType": "FILE",
      "connectorName": "产品文档数据集",
      "description": "用于导入产品文档的文件数据集",
      "fileConnectorConfig": {
        "storeType": "PLATFORM"
      }
    }'
```

<a id="fig-code-group-请求体-tab"></a>

请求体

<a id="code-code-group-请求体"></a>

```json
{
  "connectorType": "FILE",
  "connectorName": "产品文档数据集",
  "description": "用于导入产品文档的文件数据集",
  "fileConnectorConfig": {
    "storeType": "PLATFORM"
  }
}
```

<a id="开启-acl"></a>

<a id="开启-acl-h4"></a>

#### 开启 ACL

将 `aclEnabled` 设为布尔值 `true`。已有数据集可直接[设置 ACL](rag-api-update-connector.md)，无需重新创建。

<a id="fig-code-group-2"></a>

<a id="fig-code-group-2-请求命令-tab"></a>

请求命令

<a id="code-code-group-2-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/connector/dash/addConnector" \
    --data '{
      "connectorType": "FILE",
      "connectorName": "DingTalk-ACL",
      "description": "同步钉钉财务文档及源端权限",
      "fileConnectorConfig": {
        "storeType": "PLATFORM"
      },
      "aclEnabled": true
    }'
```

<a id="fig-code-group-2-请求体-tab"></a>

请求体

<a id="code-code-group-2-请求体"></a>

```json
{
  "connectorType": "FILE",
  "connectorName": "DingTalk-ACL",
  "description": "同步钉钉财务文档及源端权限",
  "fileConnectorConfig": {
    "storeType": "PLATFORM"
  },
  "aclEnabled": true
}
```

<a id="自定义-oss"></a>

<a id="自定义-oss-h4"></a>

#### 自定义 OSS

1.  首次使用时，在百炼控制台打开[文件数据集创建页](../../../application-user-guide/agent-context/knowledge-base/data-connection-overview/data-connection.md)，选择**使用自有 OSS 存储**，单击**立即授权**，按提示创建服务关联角色 [`AliyunServiceRoleForAccessCusOss`](../../more/bailian-service-linked-role.md#21281ba873vnj)。授权后即可通过 API 创建数据集，无需在控制台提交。
2.  为目标 Bucket 添加标签 `bailian-connector-access`，值为 `ReadAndWrite`。仅添加标签或仅授权[从 OSS 导入文件](rag-api-oss-import.md)都无法完成自有存储授权。

将 `YOUR_BUCKET_NAME` 和 `regionId` 换成自己的 Bucket 名称和所在地域。

<a id="fig-code-group-3"></a>

<a id="fig-code-group-3-请求命令-tab"></a>

请求命令

<a id="code-code-group-3-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/connector/dash/addConnector" \
    --data '{
      "connectorType": "FILE",
      "connectorName": "ProductDocsOSS",
      "description": "用于导入产品文档的文件数据集",
      "fileConnectorConfig": {
        "storeType": "CUSTOM",
        "regionId": "cn-beijing",
        "bucketName": "YOUR_BUCKET_NAME"
      }
    }'
```

<a id="fig-code-group-3-请求体-tab"></a>

请求体

<a id="code-code-group-3-请求体"></a>

```json
{
  "connectorType": "FILE",
  "connectorName": "ProductDocsOSS",
  "description": "用于导入产品文档的文件数据集",
  "fileConnectorConfig": {
    "storeType": "CUSTOM",
    "regionId": "cn-beijing",
    "bucketName": "YOUR_BUCKET_NAME"
  }
}
```

创建成功后，用 `data.connectorId` [创建类目](rag-api-add-category.md#kb-in-connectorId)。[上传文件](../../../application-user-guide/agent-context/knowledge-base/integration/rag-knowledge-base-api-guide.md#4b4a1236aalno)时，申请租约和注册文件都要将 `category` 设为该类目的 `categoryId`。

<a id="返回字段"></a>

<a id="h-ragapi-add-connector-dto"></a>

## 返回字段

保存 `data.connectorId`。在[创建类目](rag-api-add-category.md)或[查询数据集](rag-api-get-connector.md)时使用此 ID。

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

子字段（1）

<a id="kb-out-data--connectorId"></a>

`connectorId`string

data.connectorId

新创建的数据集 ID。

<a id="kb-out-status"></a>

`status`integer

业务状态码。成功时为 `200`，参数错误时可能为 `400`。先检查 `code`，再读取 `data`。

<a id="kb-out-status_code"></a>

`status_code`integer

部分响应示例中的状态码。响应可能只包含 `status`。

<a id="响应示例"></a>

<a id="h-ragapi-add-connector-resp"></a>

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

<a id="h-ragapi-add-connector-err"></a>

## 错误码

| 状态码 | 错误码 `code` | 说明 |
| --- | --- | --- |
| 400 | `InvalidParameter` | 请求参数无效。`message` 示例：`Required parameter missing or invalid.` |
| 401 | `InvalidApiKey` | 鉴权失败，API Key 无效或缺失。`message` 示例：`Invalid API-key provided.` |

HTTP 200 也可能表示业务失败。先检查 `code` 是否为 `Success`，再读取 `data`。部分响应只含 `status_code`，不含 `status`。

使用 `CUSTOM` 时，如果业务状态为 `400`、`code` 为 `InvalidParameter`，且 `message` 提示“未完成百炼 OSS 访问授权”，请在 RAM 控制台检查服务关联角色 `AliyunServiceRoleForAccessCusOss` 是否存在，再检查 Bucket 的 `bailian-connector-access` 标签值是否为 `ReadAndWrite`。

开启 ACL 失败时，`message` 可能为 `当前工作空间没有符合条件的企业级知识库，无法开启 ACL` 或 `暂时无法查询开启资格，请稍后重试`。
