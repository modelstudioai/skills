---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-batch-update-tag
---

# 批量更新文件标签

批量更新多个文件的标签，支持覆盖和追加两种模式。

业务标签用于[检索过滤](../../../application-user-guide/agent-context/knowledge-base/data-connection-overview/auto-tag.md)。按用户限制访问时，另用[文件 ACL](rag-api-batch-update-file-acl.md)。

<a id="请求"></a>

<a id="h-ragapi-batch-update-tag-endpoint"></a>

## 请求

POST`https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/connector/dash/batchUpdateFileTag`

<a id="h-ragapi-batch-update-tag-prereq"></a>

使用北京地域同一业务空间的[API Key](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key) 和业务空间 ID。`/api/v1/connector/dash/` 下的接口使用统一的 [Knowledge API 地址](../rag-api-overview.md)和[鉴权方式](../rag-api-authentication.md)。

> **说明**
>
> `updateMode` 的两种模式：`OVERWRITE` 会替换文件的全部现有标签；`APPEND` 在现有标签基础上追加。

[请求体](#h-ragapi-batch-update-tag-req) · [请求示例](#h-ragapi-batch-update-tag-eg) · [返回字段](#h-ragapi-batch-update-tag-dto) · [响应示例](#h-ragapi-batch-update-tag-resp) · [错误码](#h-ragapi-batch-update-tag-err)

<a id="请求体"></a>

<a id="h-ragapi-batch-update-tag-req"></a>

### 请求体

按字段组查找

-   [`fileInfos[]`](#kb-in-fileInfos)
-   [`data`](#kb-out-data)
-   [`data.results[]`](#kb-out-data--results)

点按完整路径选中后即可复制。

<a id="kb-in-fileInfos"></a>

`fileInfos`array<object>必填

示例值 `[{"fileId":"file_abc123","tags":["V2"]}]`

文件标签信息列表，1–20 个元素。

子字段（2）

<a id="kb-in-fileInfos-array--fileId"></a>

`fileId`string必填

fileInfos\[\].fileId

文件 ID，通过 `listFile` 获取。

<a id="kb-in-fileInfos-array--tags"></a>

`tags`array<string>必填

fileInfos\[\].tags

文件关联的标签列表。最多传入 100 个标签，所有标签字符长度总和不超过 700，单个标签最多 64 个字符。

<a id="kb-in-updateMode"></a>

`updateMode`string可选

示例值 `OVERWRITE`

更新模式取值：

1.  `OVERWRITE`（覆盖现有标签）
    
2.  `APPEND`（追加标签）。
    

<a id="请求示例"></a>

<a id="h-ragapi-batch-update-tag-eg"></a>

### 请求示例

设置同一业务空间的 `WORKSPACE_ID` 和 `DASHSCOPE_API_KEY`。 请使用[文件列表](rag-api-list-file.md)中的 `fileId` 替换示例中的文件 ID。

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
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/connector/dash/batchUpdateFileTag" \
    --data '{
      "fileInfos": [
        {
          "fileId": "YOUR_FILE_ID",
          "tags": [
            "产品",
            "V2"
          ]
        },
        {
          "fileId": "YOUR_SECOND_FILE_ID",
          "tags": [
            "FAQ"
          ]
        }
      ],
      "updateMode": "APPEND"
    }'
```

<a id="fig-code-group-请求体-tab"></a>

请求体

<a id="code-code-group-请求体"></a>

```json
{
  "fileInfos": [
    {
      "fileId": "YOUR_FILE_ID",
      "tags": [
        "产品",
        "V2"
      ]
    },
    {
      "fileId": "YOUR_SECOND_FILE_ID",
      "tags": [
        "FAQ"
      ]
    }
  ],
  "updateMode": "APPEND"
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
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/connector/dash/batchUpdateFileTag" \
    --data '{
      "fileInfos": [
        {
          "fileId": "YOUR_FILE_ID",
          "tags": [
            "产品",
            "V2"
          ]
        },
        {
          "fileId": "YOUR_SECOND_FILE_ID",
          "tags": [
            "FAQ"
          ]
        }
      ],
      "updateMode": "OVERWRITE"
    }'
```

<a id="fig-code-group-2-请求体-tab"></a>

请求体

<a id="code-code-group-2-请求体"></a>

```json
{
  "fileInfos": [
    {
      "fileId": "YOUR_FILE_ID",
      "tags": [
        "产品",
        "V2"
      ]
    },
    {
      "fileId": "YOUR_SECOND_FILE_ID",
      "tags": [
        "FAQ"
      ]
    }
  ],
  "updateMode": "OVERWRITE"
}
```

<a id="返回字段"></a>

<a id="h-ragapi-batch-update-tag-dto"></a>

## 返回字段

按 `data.results[].fileId` 核对每个文件的 `success`。再用[查询文件详情](rag-api-describe-file.md)核对 `data.tags`。

<a id="kb-out-code"></a>

`code`string

响应码，成功时为 `Success`。

<a id="kb-out-status_code"></a>

`status_code`integer

部分响应包含此状态码。请先检查 `code`，如果返回了 `status`，再核对其值。

<a id="kb-out-data"></a>

`data`object

逐个文件的更新结果。

子字段（1）

<a id="kb-out-data--results"></a>

`results`array<object>

data.results

文件更新结果列表。

子字段（2）

<a id="kb-out-data--results-array--fileId"></a>

`fileId`string

data.results\[\].fileId

文件 ID。

<a id="kb-out-data--results-array--success"></a>

`success`boolean

data.results\[\].success

该文件标签是否更新成功。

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

<a id="h-ragapi-batch-update-tag-resp"></a>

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

<a id="h-ragapi-batch-update-tag-err"></a>

## 错误码

| 状态码 | 错误码 `code` | 说明 |
| --- | --- | --- |
| 400 | `InvalidParameter` | 请求参数无效。`message` 示例：`Required parameter missing or invalid.` |
| 401 | `InvalidApiKey` | 鉴权失败，API Key 无效或缺失。`message` 示例：`Invalid API-key provided.` |

HTTP 200 也可能表示业务失败。先检查 `code` 是否为 `Success`，再读取 `data`。部分响应只含 `status_code`，不含 `status`。
