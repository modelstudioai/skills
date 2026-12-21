---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-list-file
---

# 查询文件列表

查询当前业务空间下的文件列表，支持按类目、文件名和文件 ID 过滤。

本接口列出数据集内的文件。用[查询源文件和解析状态](rag-api-describe-file.md)查看解析结果，用[查询文档列表](../rag-api-documents/rag-api-list-documents.md)确认哪些文件已进入知识库。

<a id="请求"></a>

<a id="h-ragapi-list-file-endpoint"></a>

## 请求

POST`https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/connector/dash/listFile`

<a id="h-ragapi-list-file-prereq"></a>

使用北京地域同一业务空间的[API Key](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key) 和业务空间 ID。`/api/v1/connector/dash/` 下的接口使用统一的 [Knowledge API 地址](../rag-api-overview.md)和[鉴权方式](../rag-api-authentication.md)。

> **说明**
>
> 通过 `fileIds` 参数批量查询时，单次最多传入 20 个文件 ID。

[请求体](#h-ragapi-list-file-req) · [请求示例](#h-ragapi-list-file-eg) · [返回字段](#h-ragapi-list-file-dto) · [响应示例](#h-ragapi-list-file-resp) · [错误码](#h-ragapi-list-file-err)

<a id="请求体"></a>

<a id="h-ragapi-list-file-req"></a>

### 请求体

按字段组查找

-   [`data`](#kb-out-data)
-   [`data.fileList[]`](#kb-out-data--fileList)

点按完整路径选中后即可复制。

<a id="kb-in-categoryId"></a>

`categoryId`string必填

示例值 `cate_abc123`

类目 ID，通过 `listCategory` 获取。

<a id="kb-in-fileName"></a>

`fileName`string可选

使用完整文件名，只去掉最后一个扩展名。例如，查询 `report.v2.pdf` 时传 `report.v2`，不要传 `report` 或 `report.v2.pdf`。

<a id="kb-in-fileIds"></a>

`fileIds`array<string>可选

文件 ID 列表，最多 20 个，用于批量查询指定文件。

<a id="kb-in-nextToken"></a>

`nextToken`string可选

分页游标，首次查询不传；翻页时传入上一页响应返回的 nextToken 值。

<a id="kb-in-maxResult"></a>

`maxResult`integer可选

每页返回的文件数量，默认 20。注意参数名为 maxResult（单数），传入 maxResults（复数）会被静默忽略。

<a id="请求示例"></a>

<a id="h-ragapi-list-file-eg"></a>

### 请求示例

设置同一业务空间的 `WORKSPACE_ID` 和 `DASHSCOPE_API_KEY`。 将 `YOUR_CATEGORY_ID` 换成[类目 ID](rag-api-list-category.md)。

<a id="sec-tabs"></a>

<a id="按类目"></a>

<a id="按类目-h4"></a>

#### 按类目

<a id="fig-code-group"></a>

<a id="fig-code-group-请求命令-tab"></a>

请求命令

<a id="code-code-group-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/connector/dash/listFile" \
    --data '{
      "categoryId": "YOUR_CATEGORY_ID"
    }'
```

<a id="fig-code-group-请求体-tab"></a>

请求体

<a id="code-code-group-请求体"></a>

```json
{
  "categoryId": "YOUR_CATEGORY_ID"
}
```

<a id="按名称"></a>

<a id="按名称-h4"></a>

#### 按名称

查询 `product-guide.pdf` 时，省略扩展名。

<a id="fig-code-group-2"></a>

<a id="fig-code-group-2-请求命令-tab"></a>

请求命令

<a id="code-code-group-2-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/connector/dash/listFile" \
    --data '{
      "categoryId": "YOUR_CATEGORY_ID",
      "fileName": "product-guide"
    }'
```

<a id="fig-code-group-2-请求体-tab"></a>

请求体

<a id="code-code-group-2-请求体"></a>

```json
{
  "categoryId": "YOUR_CATEGORY_ID",
  "fileName": "product-guide"
}
```

<a id="按文件-id"></a>

<a id="按文件-id-h4"></a>

#### 按文件 ID

将示例 ID 换成同一类目中的文件 ID。

<a id="fig-code-group-3"></a>

<a id="fig-code-group-3-请求命令-tab"></a>

请求命令

<a id="code-code-group-3-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/connector/dash/listFile" \
    --data '{
      "categoryId": "YOUR_CATEGORY_ID",
      "fileIds": [
        "YOUR_FILE_ID",
        "YOUR_SECOND_FILE_ID"
      ]
    }'
```

<a id="fig-code-group-3-请求体-tab"></a>

请求体

<a id="code-code-group-3-请求体"></a>

```json
{
  "categoryId": "YOUR_CATEGORY_ID",
  "fileIds": [
    "YOUR_FILE_ID",
    "YOUR_SECOND_FILE_ID"
  ]
}
```

<a id="返回字段"></a>

<a id="h-ragapi-list-file-dto"></a>

## 返回字段

在 `data.fileList` 中核对文件名和 `fileId`。如果 `data.hasNext` 为 `true`，保持筛选条件不变，将 `data.nextToken` 传给下一次请求。

<a id="kb-out-code"></a>

`code`string

响应码，成功时为 `Success`。

<a id="kb-out-message"></a>

`message`string

错误或提示信息，成功时为空字符串。

<a id="kb-out-requestId"></a>

`requestId`string

请求唯一标识，排查问题时请提供此 ID。

<a id="kb-out-data"></a>

`data`object

本次请求的返回数据。

子字段（5）

<a id="kb-out-data--hasNext"></a>

`hasNext`boolean

data.hasNext

是否还有下一页。

<a id="kb-out-data--maxResult"></a>

`maxResult`integer

data.maxResult

本次请求的每页条数。

<a id="kb-out-data--totalCount"></a>

`totalCount`integer

data.totalCount

符合条件的总条数。

<a id="kb-out-data--fileList"></a>

`fileList`array<object>

data.fileList

文件列表。

子字段（14）

<a id="kb-out-data--fileList-array--fileId"></a>

`fileId`string

data.fileList\[\].fileId

文件 ID。

<a id="kb-out-data--fileList-array--status"></a>

`status`string

data.fileList\[\].status

文件状态，如 PARSE\_SUCCESS、PARSING、FAIL。

<a id="kb-out-data--fileList-array--fileName"></a>

`fileName`string

data.fileList\[\].fileName

文件名。

<a id="kb-out-data--fileList-array--fileType"></a>

`fileType`string

data.fileList\[\].fileType

文件类型，如 pdf、md、docx。

<a id="kb-out-data--fileList-array--parser"></a>

`parser`string

data.fileList\[\].parser

解析方式，如 DASHSCOPE\_DOCMIND、DOCUMENT\_PARSE\_LLM。

<a id="kb-out-data--fileList-array--sizeBytes"></a>

`sizeBytes`integer

data.fileList\[\].sizeBytes

文件大小（字节）。

<a id="kb-out-data--fileList-array--uploadTime"></a>

`uploadTime`string

data.fileList\[\].uploadTime

上传时间。

<a id="kb-out-data--fileList-array--category"></a>

`category`string

data.fileList\[\].category

所属类目 ID。

<a id="kb-out-data--fileList-array--autoId"></a>

`autoId`integer

data.fileList\[\].autoId

自增 ID。

<a id="kb-out-data--fileList-array--parseErrorMessage"></a>

`parseErrorMessage`string

data.fileList\[\].parseErrorMessage

解析失败时的错误信息，成功时为空。

<a id="kb-out-data--fileList-array--aclEnabled"></a>

`aclEnabled`boolean

data.fileList\[\].aclEnabled

文件所属数据集是否已开启 ACL。

<a id="kb-out-data--fileList-array--aclStatus"></a>

`aclStatus`string

data.fileList\[\].aclStatus

当前文件的权限状态，取值见[查询文件详情](rag-api-describe-file.md#h-ragapi-describe-file-acl)。

<a id="kb-out-data--fileList-array--tags"></a>

`tags`array<string>

data.fileList\[\].tags

文件标签。未设置标签时，响应可能省略此字段。

<a id="kb-out-data--fileList-array--sourcePlatform"></a>

`sourcePlatform`string

data.fileList\[\].sourcePlatform

权限来源，取值见[查询文件详情](rag-api-describe-file.md#h-ragapi-describe-file-acl)。

<a id="kb-out-data--nextToken"></a>

`nextToken`string

data.nextToken

下一页游标。将该值作为下次请求的 `nextToken` 即可翻页。

<a id="kb-out-status"></a>

`status`integer

业务状态码。成功时为 `200`，参数错误时可为 `400`。即使 HTTP 状态码为 200，也要检查本字段与 `code`。

<a id="响应示例"></a>

<a id="h-ragapi-list-file-resp"></a>

### 响应示例

请求成功时返回 HTTP 200。

<a id="code-block"></a>

```json
{
  "code": "Success",
  "message": "",
  "messageUnmodified": false,
  "requestId": "xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx",
  "data": {
    "hasNext": false,
    "maxResult": 20,
    "totalCount": 1,
    "maxId": 338031,
    "fileList": [
      {
        "fileId": "file_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx_xxxxxx",
        "status": "PARSE_SUCCESS",
        "fileName": "a.md",
        "fileType": "md",
        "parser": "DASHSCOPE_DOCMIND",
        "sizeBytes": 21,
        "uploadTime": "2026-04-01 16:03:45",
        "category": "cate_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx_xxxxxx",
        "autoId": 338031,
        "parseErrorMessage": "",
        "aclEnabled": true,
        "aclStatus": "UNSET",
        "tags": ["demo"],
        "sourcePlatform": "LOCAL"
      }
    ]
  },
  "status": 200
}
```

<a id="错误码"></a>

<a id="h-ragapi-list-file-err"></a>

## 错误码

| 状态码 | 错误码 `code` | 说明 |
| --- | --- | --- |
| 400 | `InvalidParameter` | 请求参数无效。`message` 示例：`Required parameter missing or invalid.` |
| 401 | `InvalidApiKey` | 鉴权失败，API Key 无效或缺失。`message` 示例：`Invalid API-key provided.` |

HTTP 200 也可能表示业务失败。先检查 `code` 是否为 `Success`，再读取 `data`。部分响应只含 `status_code`，不含 `status`。
