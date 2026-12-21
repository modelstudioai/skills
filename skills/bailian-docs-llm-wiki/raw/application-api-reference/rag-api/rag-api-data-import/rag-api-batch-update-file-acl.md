---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-batch-update-file-acl
---

# 批量更新文件 ACL

批量覆盖或追加文件数据集内文件的 ACL 身份标签。仅处理手动上传和 OSS 文件。

先核对[数据集 ACL 设置](rag-api-update-connector.md)与[知识库规格](../../../application-user-guide/agent-context/knowledge-base/best-practices/rag-acl.md)，写入后用[不同身份验证访问范围](../../../application-user-guide/agent-context/knowledge-base/best-practices/acl-best-practice.md#h-aclbp-verify)。

<a id="请求"></a>

<a id="h-ragapi-batch-update-file-acl-endpoint"></a>

## 请求

POST`https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/connector/dash/batchUpdateFileAcl`

<a id="h-ragapi-batch-update-file-acl-prereq"></a>

使用北京地域同一业务空间的[API Key](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key) 和业务空间 ID。`/api/v1/connector/dash/` 下的接口使用统一的 [Knowledge API 地址](../rag-api-overview.md)和[鉴权方式](../rag-api-authentication.md)。

当前业务空间须支持 ACL，且目标 FILE 数据集已开启 ACL。

只读来源直接跳过，结果中没有对应项。

[请求体](#h-ragapi-batch-update-file-acl-req) · [请求示例](#h-ragapi-batch-update-file-acl-eg) · [返回字段](#h-ragapi-batch-update-file-acl-dto) · [响应示例](#h-ragapi-batch-update-file-acl-resp) · [错误码](#h-ragapi-batch-update-file-acl-err)

<a id="请求体"></a>

<a id="h-ragapi-batch-update-file-acl-req"></a>

### 请求体

按字段组查找

-   [`data`](#kb-out-data)
-   [`data.results[]`](#kb-out-data--results)

点按完整路径选中后即可复制。

<a id="kb-in-connectorId"></a>

`connectorId`string必填

示例值 `conn_abc123`

目标文件数据集 ID。

<a id="kb-in-codeList"></a>

`codeList`array<string>必填

示例值 `["file_abc123","file_def456"]`

传 1 至 100 个非空文件编码，取文件列表或详情中的 `fileId`。重复编码只处理一次。

<a id="kb-in-updateMode"></a>

`updateMode`string可选

示例值 `REPLACE`

默认 `REPLACE`，用本次标签覆盖原权限。`APPEND` 按文件追加标签并去重。取值区分大小写。

<a id="kb-in-aclScope"></a>

`aclScope`array<string>必填

示例值 `["u:bailian:10086","d:bailian:4521"]`

须提供字段，显式 `null` 按 `[]` 处理。

`REPLACE` 传 `[]` 清空，`APPEND` 传 `[]` 保留原值。

追加后超过 2000 个标签的文件返回单项失败。

标签格式见[查询文件详情](rag-api-describe-file.md#h-ragapi-describe-file-acl-scope)。

<a id="请求示例"></a>

<a id="h-ragapi-batch-update-file-acl-eg"></a>

### 请求示例

设置同一业务空间的 `WORKSPACE_ID` 和 `DASHSCOPE_API_KEY`。 请使用[文件列表](rag-api-list-file.md)中的 `fileId` 替换示例中的文件 ID。 将 `YOUR_CONNECTOR_ID` 换成已开启 ACL 的文件数据集 ID，并替换示例中的身份标签。

<a id="sec-tabs"></a>

<a id="追加"></a>

<a id="追加-h4"></a>

#### 追加

保留已有标签。

<a id="fig-code-group"></a>

<a id="fig-code-group-请求命令-tab"></a>

请求命令

<a id="code-code-group-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/connector/dash/batchUpdateFileAcl" \
    --data '{
      "connectorId": "YOUR_CONNECTOR_ID",
      "codeList": [
        "YOUR_FILE_ID",
        "YOUR_SECOND_FILE_ID"
      ],
      "updateMode": "APPEND",
      "aclScope": [
        "u:bailian:10086",
        "d:bailian:4521"
      ]
    }'
```

<a id="fig-code-group-请求体-tab"></a>

请求体

<a id="code-code-group-请求体"></a>

```json
{
  "connectorId": "YOUR_CONNECTOR_ID",
  "codeList": [
    "YOUR_FILE_ID",
    "YOUR_SECOND_FILE_ID"
  ],
  "updateMode": "APPEND",
  "aclScope": [
    "u:bailian:10086",
    "d:bailian:4521"
  ]
}
```

<a id="覆盖"></a>

<a id="覆盖-h4"></a>

#### 覆盖

确认要替换已有标签后再执行。

<a id="fig-code-group-2"></a>

<a id="fig-code-group-2-请求命令-tab"></a>

请求命令

<a id="code-code-group-2-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/connector/dash/batchUpdateFileAcl" \
    --data '{
      "connectorId": "YOUR_CONNECTOR_ID",
      "codeList": [
        "YOUR_FILE_ID",
        "YOUR_SECOND_FILE_ID"
      ],
      "updateMode": "REPLACE",
      "aclScope": [
        "u:bailian:10086",
        "d:bailian:4521"
      ]
    }'
```

<a id="fig-code-group-2-请求体-tab"></a>

请求体

<a id="code-code-group-2-请求体"></a>

```json
{
  "connectorId": "YOUR_CONNECTOR_ID",
  "codeList": [
    "YOUR_FILE_ID",
    "YOUR_SECOND_FILE_ID"
  ],
  "updateMode": "REPLACE",
  "aclScope": [
    "u:bailian:10086",
    "d:bailian:4521"
  ]
}
```

<a id="返回字段"></a>

<a id="h-ragapi-batch-update-file-acl-dto"></a>

## 返回字段

按 `fileId` 逐项核对 `data.results`。失败时查看同一项中的 `errorCode` 和 `errorMessage`。只读来源会被跳过。

<a id="kb-out-code"></a>

`code`string

响应码，成功时为 `Success`。整批请求校验失败时返回业务错误码。

<a id="kb-out-status_code"></a>

`status_code`integer

部分响应包含此状态码。请先检查 `code`，如果返回了 `status`，再核对其值。

<a id="kb-out-data"></a>

`data`object

逐文件处理结果。

子字段（1）

<a id="kb-out-data--results"></a>

`results`array<object>

data.results

请求通过校验后返回逐文件结果。只读来源直接跳过，结果中没有对应项；全部跳过时返回 `[]`。

子字段（4）

<a id="kb-out-data--results-array--fileId"></a>

`fileId`string

data.results\[\].fileId

对应 `codeList` 中的文件编码。

<a id="kb-out-data--results-array--success"></a>

`success`boolean

data.results\[\].success

`true` 表示该文件处理成功。文件不存在、已删除或属于其他数据集时，该项返回 `false`，其他文件继续处理。

<a id="kb-out-data--results-array--errorCode"></a>

`errorCode`string

data.results\[\].errorCode

单个文件失败时返回该文件的业务错误码。

<a id="kb-out-data--results-array--errorMessage"></a>

`errorMessage`string

data.results\[\].errorMessage

单个文件失败时返回该文件的失败原因。

<a id="kb-out-requestId"></a>

`requestId`string

请求唯一标识，排查问题时请提供此 ID。

<a id="kb-out-message"></a>

`message`string

错误或提示信息，成功时为空字符串。整批请求校验失败时说明原因。

<a id="kb-out-status"></a>

`status`integer

业务状态码。成功时为 `200`，参数错误时可为 `400`。即使 HTTP 状态码为 200，也要检查本字段与 `code`。

<a id="响应示例"></a>

<a id="h-ragapi-batch-update-file-acl-resp"></a>

### 响应示例

请求成功时返回 HTTP 200。

<a id="code-block"></a>

```json
{
  "code": "Success",
  "status_code": 200,
  "data": {
    "results": [
      {
        "fileId": "file_abc123",
        "success": true
      },
      {
        "fileId": "file_def456",
        "success": true
      }
    ]
  },
  "requestId": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"
}
```

<a id="错误码"></a>

<a id="h-ragapi-batch-update-file-acl-err"></a>

## 错误码

| 状态码 | 错误码 `code` | 说明 |
| --- | --- | --- |
| 400 | `InvalidParameter` | 请求参数无效。`message` 示例：`Required parameter missing or invalid.` |
| 401 | `InvalidApiKey` | 鉴权失败，API Key 无效或缺失。`message` 示例：`Invalid API-key provided.` |

HTTP 200 也可能表示业务失败。先检查 `code` 是否为 `Success`，再读取 `data`。部分响应只含 `status_code`，不含 `status`。整批请求校验失败时，读取外层 `code` 和 `message`；单个文件失败时，读取 `data.results[]` 中对应项的 `errorCode` 和 `errorMessage`。

参数错误时，接口可能返回 HTTP 200 和 `code=InvalidParameter`，并省略 `data`。先检查 `code`，再读取结果。
