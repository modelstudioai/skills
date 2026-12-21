---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-add-file
---

# 注册文件

上传文件的最后一步。在通过 OSS 上传文件内容后，调用此接口将文件注册到数据中心。

先[申请租约](rag-api-upload-lease.md)并完成上传。注册成功后，使用返回的文件 ID [检查解析状态](rag-api-describe-file.md)。

<a id="请求"></a>

<a id="h-ragapi-add-file-endpoint"></a>

## 请求

POST`https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/connector/dash/addFile`

<a id="h-ragapi-add-file-prereq"></a>

使用北京地域同一业务空间的[API Key](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key) 和业务空间 ID。`/api/v1/connector/dash/` 下的接口使用统一的 [Knowledge API 地址](../rag-api-overview.md)和[鉴权方式](../rag-api-authentication.md)。

> **警告**
>
> 类目 ID 的参数名为 `category`，**不是** `categoryId`。这与 [`listFile`](rag-api-list-file.md)、[`addFilesFromAuthorizedOss`](rag-api-oss-import.md) 等接口使用的 `categoryId` 参数名不同，请注意区分。

[请求体](#h-ragapi-add-file-req) · [请求示例](#h-ragapi-add-file-eg) · [返回字段](#h-ragapi-add-file-dto) · [响应示例](#h-ragapi-add-file-resp) · [错误码](#h-ragapi-add-file-err)

<a id="请求体"></a>

<a id="h-ragapi-add-file-req"></a>

### 请求体

按字段组查找

-   [`parserConfig`](#kb-in-parserConfig)
-   [`data`](#kb-out-data)

点按完整路径选中后即可复制。

<a id="kb-in-leaseId"></a>

`leaseId`string必填

示例值 `lease_abc123`

上传租约 ID，即 `applyFileUploadLease` 接口返回的 `leaseId`。

<a id="kb-in-category"></a>

`category`string必填

示例值 `cate_abc123`

类目 ID（注意：此字段名为 category，不是 categoryId），通过 `listCategory` 获取。

可传入 `default` 使用系统默认类目。

categoryType 为 `SESSION_FILE` 时传入 `default` 即可。

<a id="kb-in-categoryType"></a>

`categoryType`string可选

示例值 `UNSTRUCTURED`

类目类型，默认 `UNSTRUCTURED`。

`UNSTRUCTURED`：类目，用于构建知识库。

`SESSION_FILE`：用于智能体应用会话交互的文件。

使用 `SESSION_FILE` 时，applyFileUploadLease 的 categoryType 也须传 `SESSION_FILE`。

此类文件仅当前会话有效，关闭会话后过期（最长 7 天），不支持长期保存。

<a id="kb-in-parser"></a>

`parser`string必填

示例值 `AUTO_SELECT`

解析器类型。

`AUTO_SELECT` 自动选择解析器。

`DOCMIND` 智能文档解析。

`DOCMIND_DIGITAL` 电子文档解析。

`DOCMIND_LLM_VERSION` 大模型文档解析。

`DASH_QWEN_VL_PARSER` Qwen VL 解析（需同时传 parserConfig）。

`DOCMIND_LLM_VERSION_MEDIA` 音视频解析。

categoryType 为 `UNSTRUCTURED` 时按类目数据解析设置解析文件。

为 `SESSION_FILE` 时系统使用默认方式解析（不支持更改）。

<a id="kb-in-tags"></a>

`tags`array<string>可选

示例值 `["产品","指南"]`

文件关联的标签列表，默认为空（不设置标签）。最多传入 100 个标签，所有标签字符长度总和不超过 700，单个标签最多 64 个字符。

<a id="kb-in-aclScope"></a>

`aclScope`array<string>可选

本次上传文件的初始读取范围。

ACL 已开启时，省略或传 `[]` 都保存为空标签。

ACL 已关闭时请省略，传 `[]` 也会校验失败。

标签格式见[批量更新文件 ACL](rag-api-batch-update-file-acl.md)。

<a id="kb-in-originalFileUrl"></a>

`originalFileUrl`string可选

为文件关联一个 URL。

构建文档搜索类知识库时系统记录该链接，与智能体应用对话时随该文件召回结果返回（通过 `docUrl` 字段）。

智能体应用须开启知识库并启用“展示回答来源”，否则此参数不生效。

<a id="kb-in-parserConfig"></a>

`parserConfig`object条件必填

解析配置，仅 parser 为 `DASH_QWEN_VL_PARSER` 时必填，其他解析方式无需传入。

子字段（2）

<a id="kb-in-parserConfig--modelName"></a>

`modelName`string

parserConfig.modelName

视觉解析模型，枚举 `qwen3-vl-plus`。

<a id="kb-in-parserConfig--modelPrompt"></a>

`modelPrompt`string

parserConfig.modelPrompt

解析提示词，长度 1–1500 字符。

<a id="请求示例"></a>

<a id="h-ragapi-add-file-eg"></a>

### 请求示例

设置同一业务空间的 `WORKSPACE_ID` 和 `DASHSCOPE_API_KEY`。 将 `YOUR_CATEGORY_ID` 换成[类目 ID](rag-api-list-category.md)。 将 `YOUR_LEASE_ID` 换成上传成功的文件所用的 `leaseId`，类目与申请租约时保持一致。

<a id="fig-code-group"></a>

<a id="fig-code-group-请求命令-tab"></a>

请求命令

<a id="code-code-group-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/connector/dash/addFile" \
    --data '{
      "leaseId": "YOUR_LEASE_ID",
      "category": "YOUR_CATEGORY_ID",
      "categoryType": "UNSTRUCTURED",
      "parser": "AUTO_SELECT",
      "tags": [
        "产品",
        "指南"
      ]
    }'
```

<a id="fig-code-group-请求体-tab"></a>

请求体

<a id="code-code-group-请求体"></a>

```json
{
  "leaseId": "YOUR_LEASE_ID",
  "category": "YOUR_CATEGORY_ID",
  "categoryType": "UNSTRUCTURED",
  "parser": "AUTO_SELECT",
  "tags": [
    "产品",
    "指南"
  ]
}
```

<a id="返回字段"></a>

<a id="h-ragapi-add-file-dto"></a>

## 返回字段

注册成功后，保存 `data.fileId`，调用[查询文件详情](rag-api-describe-file.md)确认解析是否完成。

<a id="kb-out-code"></a>

`code`string

响应码，成功时为 `Success`。

<a id="kb-out-status_code"></a>

`status_code`integer

部分响应包含此状态码。请先检查 `code`，如果返回了 `status`，再核对其值。

<a id="kb-out-data"></a>

`data`object

本次请求的返回数据。

子字段（3）

<a id="kb-out-data--fileId"></a>

`fileId`string

data.fileId

注册成功后的文件 ID。

<a id="kb-out-data--status"></a>

`status`string

data.status

文件注册状态，成功为 `SUCCESS`。

<a id="kb-out-data--parser"></a>

`parser`string

data.parser

实际使用的解析器。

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

<a id="h-ragapi-add-file-resp"></a>

### 响应示例

请求成功时返回 HTTP 200。

<a id="code-block"></a>

```json
{
  "code": "Success",
  "status_code": 200,
  "data": {
    "fileId": "file_abc123",
    "status": "SUCCESS"
  },
  "requestId": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"
}
```

<a id="错误码"></a>

<a id="h-ragapi-add-file-err"></a>

## 错误码

| 状态码 | 错误码 `code` | 说明 |
| --- | --- | --- |
| 400 | `InvalidParameter` | 请求参数无效。`message` 示例：`Required parameter missing or invalid.` |
| 401 | `InvalidApiKey` | 鉴权失败，API Key 无效或缺失。`message` 示例：`Invalid API-key provided.` |

HTTP 200 也可能表示业务失败。先检查 `code` 是否为 `Success`，再读取 `data`。部分响应只含 `status_code`，不含 `status`。
