---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-upload-lease
---

# 申请上传租约

上传文件到数据中心的第一步。返回 OSS 预签名 URL 和租约 ID，用于后续上传文件内容。

拿到租约后，按返回的请求头向签名地址 PUT 文件原始字节。上传成功后再[注册文件](rag-api-add-file.md)。参见[三语言上传示例](../../../application-user-guide/agent-context/knowledge-base/integration/rag-knowledge-base-api-guide.md#example-create)。

<a id="请求"></a>

<a id="h-ragapi-upload-lease-endpoint"></a>

## 请求

POST`https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/connector/dash/applyFileUploadLease`

<a id="h-ragapi-upload-lease-prereq"></a>

使用北京地域同一业务空间的[API Key](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key) 和业务空间 ID。`/api/v1/connector/dash/` 下的接口使用统一的 [Knowledge API 地址](../rag-api-overview.md)和[鉴权方式](../rag-api-authentication.md)。

`sizeBytes` 使用字符串，例如 `"1048576"`。向 OSS 发送文件原始字节时，只使用租约返回的请求头。

[请求体](#h-ragapi-upload-lease-req) · [请求示例](#h-ragapi-upload-lease-eg) · [返回字段](#h-ragapi-upload-lease-dto) · [响应示例](#h-ragapi-upload-lease-resp) · [错误码](#h-ragapi-upload-lease-err)

<a id="请求体"></a>

<a id="h-ragapi-upload-lease-req"></a>

### 请求体

按字段组查找

-   [`data`](#kb-out-data)
-   [`data.param`](#kb-out-data--param)
-   [`data.param.headers`](#kb-out-data--param--headers)

点按完整路径选中后即可复制。

<a id="kb-in-category"></a>

`category`string必填

示例值 `cate_abc123`

类目 ID（注意：此字段名为 category，不是 categoryId），通过 `listCategory` 获取。

<a id="kb-in-fileName"></a>

`fileName`string必填

示例值 `example.txt`

文件名称，包含扩展名。

<a id="kb-in-sizeBytes"></a>

`sizeBytes`string必填

示例值 `"29"`

文件大小（字节），以字符串格式传入。

<a id="kb-in-contentMd5"></a>

`contentMd5`string必填

示例值 `5Dt7N3EgU4t8BkC7qdN6Bw==`

对文件原始字节计算 MD5，再将 16 字节的摘要编码为 Base64。字段长度为 1–64 个字符。 例如，用 `openssl dgst -md5 -binary example.txt | openssl base64 -A` 计算本地文件的值。

<a id="kb-in-categoryType"></a>

`categoryType`string可选

类目类型，默认 `UNSTRUCTURED`。

`UNSTRUCTURED`：类目，用于构建知识库。

`SESSION_FILE`：用于智能体应用会话交互的文件。

使用 `SESSION_FILE` 时，addFile 的 categoryType 也须传 `SESSION_FILE`。

此类文件仅当前会话有效，关闭会话后过期（最长 7 天），不支持长期保存。

<a id="kb-in-useInternalEndpoint"></a>

`useInternalEndpoint`boolean可选

是否使用安全存储空间的内网 Endpoint 上传，默认 false。

<a id="请求示例"></a>

<a id="h-ragapi-upload-lease-eg"></a>

### 请求示例

设置同一业务空间的 `WORKSPACE_ID` 和 `DASHSCOPE_API_KEY`。 将 `YOUR_CATEGORY_ID` 换成[类目 ID](rag-api-list-category.md)。 在安装了 jq 的 Bash 中运行。命令申请租约并上传一段固定文本，上传成功后输出注册文件所需的 `leaseId`。

<a id="fig-code-group"></a>

<a id="fig-code-group-申请并上传-tab"></a>

申请并上传

<a id="code-code-group-申请并上传"></a>

```bash
(
  set -eo pipefail
  reply=$(
    printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
      curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
        "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/connector/dash/applyFileUploadLease" \
        --data '{
          "category": "YOUR_CATEGORY_ID",
          "fileName": "example.txt",
          "sizeBytes": "29",
          "contentMd5": "5Dt7N3EgU4t8BkC7qdN6Bw=="
        }'
  )
  if ! jq -e '.code == "Success"' <<< "$reply" >/dev/null; then
    jq '{code, message, requestId}' <<< "$reply" >&2
    exit 1
  fi
  url=$(jq -er '.data.param.url' <<< "$reply")
  headers=$(jq -er '.data.param.headers | to_entries[] | "\(.key): \(.value)"' <<< "$reply")
  printf '%s\n' "$headers" |
    curl -q -fsS --max-time 60 -X PUT -H @- \
      --data-binary 'Knowledge API upload example.' "$url"
  jq -er '.data.leaseId' <<< "$reply"
)
```

<a id="fig-code-group-租约请求体-tab"></a>

租约请求体

<a id="code-code-group-租约请求体"></a>

```json
{
  "category": "YOUR_CATEGORY_ID",
  "fileName": "example.txt",
  "sizeBytes": "29",
  "contentMd5": "5Dt7N3EgU4t8BkC7qdN6Bw=="
}
```

换用自己的文件时，按实际字节数和内容重算 `sizeBytes`、`contentMd5`，并用 `--upload-file` 上传同一文件。

<a id="返回字段"></a>

<a id="h-ragapi-upload-lease-dto"></a>

## 返回字段

上传时使用 `data.param.url` 和 `data.param.headers`。签名地址及请求头已脱敏，请使用实际返回值。PUT 成功后，将 `data.leaseId` 传给[注册文件](rag-api-add-file.md)的 `leaseId`。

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

子字段（3）

<a id="kb-out-data--type"></a>

`type`string

data.type

上传类型，固定为 `OSS.PreSignedUrl`。

<a id="kb-out-data--param"></a>

`param`object

data.param

OSS 上传参数。

子字段（3）

<a id="kb-out-data--param--url"></a>

`url`string

data.param.url

OSS 预签名上传 URL。

<a id="kb-out-data--param--method"></a>

`method`string

data.param.method

HTTP 方法，固定为 `PUT`。

<a id="kb-out-data--param--headers"></a>

`headers`object

data.param.headers

上传时需要携带的请求头。

子字段（2）

<a id="kb-out-data--param--headers--x-bailian-extra"></a>

`x-bailian-extra`string

data.param.headers.x-bailian-extra

百炼平台附加信息。

<a id="kb-out-data--param--headers--Content-Type"></a>

`Content-Type`string

data.param.headers.Content-Type

内容类型。

<a id="kb-out-data--leaseId"></a>

`leaseId`string

data.leaseId

上传租约 ID，在注册文件时使用。

<a id="kb-out-status"></a>

`status`integer

业务状态码。成功时为 `200`，参数错误时可为 `400`。即使 HTTP 状态码为 200，也要检查本字段与 `code`。

<a id="响应示例"></a>

<a id="h-ragapi-upload-lease-resp"></a>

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
    "type": "OSS.PreSignedUrl",
    "param": {
      "url": "https://example-bucket.oss-cn-beijing.aliyuncs.com/example.txt?signature=REDACTED",
      "method": "PUT",
      "headers": {
        "x-bailian-extra": "REDACTED",
        "Content-Type": "text/plain"
      }
    },
    "leaseId": "lease_abc123"
  },
  "status": 200
}
```

<a id="错误码"></a>

<a id="h-ragapi-upload-lease-err"></a>

## 错误码

| 状态码 | 错误码 `code` | 说明 |
| --- | --- | --- |
| 400 | `InvalidParameter` | 请求参数无效。`message` 示例：`Required parameter missing or invalid.` |
| 401 | `InvalidApiKey` | 鉴权失败，API Key 无效或缺失。`message` 示例：`Invalid API-key provided.` |

HTTP 200 也可能表示业务失败。先检查 `code` 是否为 `Success`，再读取 `data`。部分响应只含 `status_code`，不含 `status`。
