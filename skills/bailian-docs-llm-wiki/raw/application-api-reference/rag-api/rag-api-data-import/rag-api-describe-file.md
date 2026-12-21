---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-describe-file
---

# 查询源文件和解析状态

查询指定文件的详细信息，包括文件大小、MD5、标签、创建和更新时间等。

先检查返回的业务状态，再检查文件解析状态。解析完成后可[创建知识库](../rag-api-knowledge-base/rag-api-create-index.md)或[追加文档](../rag-api-sync-jobs/rag-api-submit-sync-job.md)。已导入的文档用[查询库内文档详情](../rag-api-documents/rag-api-list-file-details.md)查询。

<a id="请求"></a>

<a id="h-ragapi-describe-file-endpoint"></a>

## 请求

POST`https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/connector/dash/describeFile`

<a id="h-ragapi-describe-file-prereq"></a>

使用北京地域同一业务空间的[API Key](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key) 和业务空间 ID。`/api/v1/connector/dash/` 下的接口使用统一的 [Knowledge API 地址](../rag-api-overview.md)和[鉴权方式](../rag-api-authentication.md)。

[请求体](#h-ragapi-describe-file-req) · [请求示例](#h-ragapi-describe-file-eg) · [返回字段](#h-ragapi-describe-file-dto) · [响应示例](#h-ragapi-describe-file-resp) · [权限](#h-ragapi-describe-file-acl) · [错误码](#h-ragapi-describe-file-err)

<a id="请求体"></a>

<a id="h-ragapi-describe-file-req"></a>

### 请求体

按字段组查找

-   [`data`](#kb-out-data)

点按完整路径选中后即可复制。

<a id="kb-in-fileId"></a>

`fileId`string必填

示例值 `file_abc123`

文件 ID，通过 `listFile` 获取。

<a id="请求示例"></a>

<a id="h-ragapi-describe-file-eg"></a>

### 请求示例

设置同一业务空间的 `WORKSPACE_ID` 和 `DASHSCOPE_API_KEY`。 请使用[文件列表](rag-api-list-file.md)中的 `fileId` 替换示例中的文件 ID。

<a id="fig-code-group"></a>

<a id="fig-code-group-请求命令-tab"></a>

请求命令

<a id="code-code-group-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/connector/dash/describeFile" \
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

<a id="h-ragapi-describe-file-dto"></a>

## 返回字段

先检查外层 `code` 和 `status`。`data.status` 是文件解析状态，`PARSE_SUCCESS` 表示解析完成。权限标签见 [ACL 字段取值](#h-ragapi-describe-file-acl)。

<a id="kb-out-code"></a>

`code`string

响应码，成功时为 `Success`。

<a id="kb-out-message"></a>

`message`string

错误或提示信息，成功时为空字符串。

<a id="kb-out-messageUnmodified"></a>

`messageUnmodified`boolean

消息标记。判断请求是否成功请使用 `code`。

<a id="kb-out-requestId"></a>

`requestId`string

请求唯一标识，排查问题时请提供此 ID。

<a id="kb-out-data"></a>

`data`object

本次请求的返回数据。

子字段（14）

<a id="kb-out-data--fileId"></a>

`fileId`string

data.fileId

文件 ID。

<a id="kb-out-data--status"></a>

`status`string

data.status

文件状态。枚举：`INIT`、`PARSING`、`PARSE_SUCCESS`、`FAIL`。

<a id="kb-out-data--fileName"></a>

`fileName`string

data.fileName

文件名。

<a id="kb-out-data--fileType"></a>

`fileType`string

data.fileType

文件类型，如 pdf、md、docx。

<a id="kb-out-data--parser"></a>

`parser`string

data.parser

解析方式，如 DASHSCOPE\_DOCMIND。

<a id="kb-out-data--sizeBytes"></a>

`sizeBytes`integer

data.sizeBytes

文件大小（字节），最小为 1。

<a id="kb-out-data--uploadTime"></a>

`uploadTime`string

data.uploadTime

上传时间。

<a id="kb-out-data--category"></a>

`category`string

data.category

所属类目 ID。

<a id="kb-out-data--tags"></a>

`tags`array<string>

data.tags

文件标签列表。

<a id="kb-out-data--aclEnabled"></a>

`aclEnabled`boolean

data.aclEnabled

文件所属数据集是否已开启 ACL。

<a id="kb-out-data--aclStatus"></a>

`aclStatus`string

data.aclStatus

当前文件的权限状态，大写枚举见下文。

<a id="kb-out-data--sourcePlatform"></a>

`sourcePlatform`string

data.sourcePlatform

权限来源，取值见下文。

<a id="kb-out-data--aclScope"></a>

`aclScope`array<string>

data.aclScope

文件当前的身份标签。历史文件尚无权限记录或手动清空后返回 `[]`；显式设为公开时返回 `["s:public"]`。源端标签可包含 `feishu`、`dtalk` 或 `sharepoint`。

<a id="kb-out-data--aclSyncTime"></a>

`aclSyncTime`string

data.aclSyncTime

有权限同步记录时返回最近同步时间，使用 ISO 8601 UTC 格式，例如 `2026-11-30T08:00:00Z`。

<a id="kb-out-status"></a>

`status`integer

业务状态码。成功时为 `200`，参数错误时可为 `400`。即使 HTTP 状态码为 200，也要检查本字段与 `code`。 [查看错误处理示例](../rag-api-errors.md#parse-error)。

<a id="kb-out-status_code"></a>

`status_code`integer

部分响应包含此状态码。请先检查 `code`，如果返回了 `status`，再核对其值。

<a id="响应示例"></a>

<a id="h-ragapi-describe-file-resp"></a>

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
    "fileId": "file_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx_xxxxxx",
    "status": "PARSE_SUCCESS",
    "fileName": "a.md",
    "fileType": "md",
    "parser": "DOCMIND_DIGITAL",
    "sizeBytes": 21,
    "uploadTime": "2026-04-01 16:03:45",
    "category": "cate_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx_xxxxxx",
    "tags": [
      "产品",
      "指南"
    ],
    "aclEnabled": true,
    "aclStatus": "EXPLICIT",
    "sourcePlatform": "FEISHU",
    "aclScope": [
      "u:feishu:on_9f2c"
    ],
    "aclSyncTime": "2026-11-30T08:00:00Z"
  },
  "status": 200
}
```

<a id="acl-字段取值"></a>

<a id="h-ragapi-describe-file-acl"></a>

## ACL 字段取值

<a id="身份标签-aclscope"></a>

<a id="h-ragapi-describe-file-acl-scope"></a>

### 身份标签（aclScope）

手动设置标签时，用户、部门和群组均使用 `bailian` 来源。每次最多 2000 个标签，每个标签最长 512 个字符。主体 ID 不能含空白或冒号。

| 示例 | 含义 |
| --- | --- |
| `u:bailian:10086` | 允许指定用户读取。 |
| `d:bailian:4521` | 允许指定部门读取。 |
| `g:bailian:group123` | 允许指定群组读取。 |
| `s:public` | 显式公开。 |
| `[]` | 空标签。导入或覆盖后，文件详情显示空数组。 |

<a id="权限状态-aclstatus"></a>

<a id="h-ragapi-describe-file-acl-status"></a>

### 权限状态（aclStatus）

| 取值 | 含义 |
| --- | --- |
| `UNSET` | 尚未设置权限，或已清空标签。 |
| `EXPLICIT` | 已设置权限，具体标签见文件详情。 |
| `FAILED` | 源端权限读取或解析失败。 |
| `OVERFLOW` | 标签数量或长度超限。 |
| `UNSUPPORTED` | 采集结果无法转换为支持的权限标签。 |
| `NOT_SUPPORTED` | 语雀文件不支持 ACL。 |

<a id="权限来源-sourceplatform"></a>

<a id="h-ragapi-describe-file-acl-source"></a>

### 权限来源（sourcePlatform）

| 取值 | 来源 | 可批量编辑 |
| --- | --- | --- |
| `LOCAL`、`OSS` | 手动上传、OSS 文件 | 是 |
| `FEISHU`、`DINGDING`、`SHAREPOINT`、`YUQUE` | 飞书、钉钉、SharePoint、语雀同步 | 否 |
| `DASH`、`UNKNOWN` | Dash 来源、未识别来源 | 否 |

<a id="错误码"></a>

<a id="h-ragapi-describe-file-err"></a>

## 错误码

| 状态码 | 错误码 `code` | 说明 |
| --- | --- | --- |
| 400 | `InvalidParameter` | 请求参数无效。`message` 示例：`Required parameter missing or invalid.` |
| 401 | `InvalidApiKey` | 鉴权失败，API Key 无效或缺失。`message` 示例：`Invalid API-key provided.` |

HTTP 200 也可能表示业务失败。先检查 `code` 是否为 `Success`，再读取 `data`。部分响应只含 `status_code`，不含 `status`。

频繁查询时，如果 `code` 为 `DataCenter.Throttling`，请延长轮询间隔后重试。
