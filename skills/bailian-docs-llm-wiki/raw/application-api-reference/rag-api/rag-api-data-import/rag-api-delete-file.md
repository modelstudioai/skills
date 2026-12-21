---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-delete-file
---

# 删除数据集文件

永久删除指定的文件。删除后文件数据将无法恢复。

删除前用[数据集文件列表](rag-api-list-file.md)确认源文件。若仅要解除某个知识库的引用，请[移除库内文档](../rag-api-documents/rag-api-delete-document.md)。

> **警告**
>
> 此操作不可逆，删除后文件数据将被永久移除，无法恢复。本接口仅删除数据管理（数据集）中的文件，不会删除已导入知识库的文档及其切片索引；如需从知识库移除该文档，请另行调用[删除文档](../rag-api-documents/rag-api-delete-document.md)。

<a id="请求"></a>

<a id="h-ragapi-delete-file-endpoint"></a>

## 请求

POST`https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/connector/dash/deleteFile`

<a id="h-ragapi-delete-file-prereq"></a>

使用北京地域同一业务空间的[API Key](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key) 和业务空间 ID。`/api/v1/connector/dash/` 下的接口使用统一的 [Knowledge API 地址](../rag-api-overview.md)和[鉴权方式](../rag-api-authentication.md)。

[请求体](#h-ragapi-delete-file-req) · [请求示例](#h-ragapi-delete-file-eg) · [返回字段](#h-ragapi-delete-file-dto) · [响应示例](#h-ragapi-delete-file-resp) · [错误码](#h-ragapi-delete-file-err)

<a id="请求体"></a>

<a id="h-ragapi-delete-file-req"></a>

### 请求体

按字段组查找

-   [`data`](#kb-out-data)

点按完整路径选中后即可复制。

<a id="kb-in-fileId"></a>

`fileId`string必填

示例值 `file_abc123`

文件 ID，通过 `listFile` 获取。

<a id="请求示例"></a>

<a id="h-ragapi-delete-file-eg"></a>

### 请求示例

设置同一业务空间的 `WORKSPACE_ID` 和 `DASHSCOPE_API_KEY`。 请使用[文件列表](rag-api-list-file.md)中的 `fileId` 替换示例中的文件 ID。

<a id="fig-code-group"></a>

<a id="fig-code-group-请求命令-tab"></a>

请求命令

<a id="code-code-group-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/connector/dash/deleteFile" \
    --data '{
      "fileId": "YOUR_FILE_ID"
    }'
```

<a id="fig-code-group-请求体-tab"></a>

请求体

<a id="code-code-group-请求体"></a>

```json
{
  "fileId": "YOUR_FILE_ID"
}
```

<a id="返回字段"></a>

<a id="h-ragapi-delete-file-dto"></a>

## 返回字段

核对 `data.fileId` 和 `data.status`，再按 ID [查询文件列表](rag-api-list-file.md)确认源文件已移除。

<a id="kb-out-code"></a>

`code`string

响应码，成功时为 `Success`。

<a id="kb-out-status_code"></a>

`status_code`integer

部分响应包含此状态码。请先检查 `code`，如果返回了 `status`，再核对其值。

<a id="kb-out-data"></a>

`data`object

删除结果。

子字段（2）

<a id="kb-out-data--fileId"></a>

`fileId`string

data.fileId

已删除的文件 ID。

<a id="kb-out-data--status"></a>

`status`string

data.status

删除后状态，为 `DELETED`。

<a id="kb-out-requestId"></a>

`requestId`string

请求唯一标识，排查问题时请提供此 ID。

<a id="kb-out-message"></a>

`message`string

错误或提示信息，成功时为空字符串。

<a id="kb-out-status"></a>

`status`integer

业务状态码。成功时为 `200`，参数错误时可为 `400`。即使 HTTP 状态码为 200，也要检查本字段与 `code`。

<a id="响应示例"></a>

<a id="h-ragapi-delete-file-resp"></a>

### 响应示例

请求成功时返回 HTTP 200。

<a id="code-block"></a>

```json
{
  "code": "Success",
  "status_code": 200,
  "data": {
    "fileId": "file_abc123",
    "status": "DELETED"
  },
  "requestId": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"
}
```

<a id="错误码"></a>

<a id="h-ragapi-delete-file-err"></a>

## 错误码

| 状态码 | 错误码 `code` | 说明 |
| --- | --- | --- |
| 400 | `InvalidParameter` | 请求参数无效。`message` 示例：`Required parameter missing or invalid.` |
| 401 | `InvalidApiKey` | 鉴权失败，API Key 无效或缺失。`message` 示例：`Invalid API-key provided.` |

HTTP 200 也可能表示业务失败。先检查 `code` 是否为 `Success`，再读取 `data`。部分响应只含 `status_code`，不含 `status`。
