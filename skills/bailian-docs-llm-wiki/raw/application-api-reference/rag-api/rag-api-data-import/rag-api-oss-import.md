---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-oss-import
---

# 从 OSS 批量导入

从已授权的阿里云 OSS Bucket 批量导入文件。使用前需通过服务关联角色（SLR）授权百炼平台访问 OSS。

把已授权 OSS Bucket 中的对象导入指定类目。文件已在 OSS 中，无需申请上传租约。

> **说明**
>
> 首次从 OSS 导入文件时，按[控制台指引](../../../application-user-guide/agent-context/knowledge-base/data-connection-overview/data-connection.md)授权百炼读取源 Bucket，并在 RAM 控制台确认已创建服务关联角色 [`AliyunServiceRoleForSFMDataHubOSSImport`](../../more/bailian-service-linked-role.md#2b75fc8a97g4c)。如果要将 Bucket 用作[数据集的自有存储](rag-api-add-connector.md#kb-in-fileConnectorConfig--storeType)，还需单独授予读写权限。
>
> 为 `ossBucket` 指定的源 Bucket 添加标签 `bailian-datahub-access`，值为 `read`。如果 `message` 包含 `Check bucket tag failed`，请检查标签是否加在 Bucket 上，键和值是否正确。

<a id="请求"></a>

<a id="h-ragapi-oss-import-endpoint"></a>

## 请求

POST`https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/connector/dash/addFilesFromAuthorizedOss`

<a id="h-ragapi-oss-import-prereq"></a>

在目标业务空间[获取百炼 API Key](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key)，按[鉴权说明](../rag-api-authentication.md)配置请求头。数据导入接口使用 [Knowledge API 地址](../rag-api-overview.md#h-ragapi-overview-endpoint)，路径以 `/api/v1/connector/dash/` 开头。

[请求体](#h-ragapi-oss-import-req) · [请求示例](#h-ragapi-oss-import-eg) · [返回字段](#h-ragapi-oss-import-dto) · [响应示例](#h-ragapi-oss-import-resp) · [错误码](#h-ragapi-oss-import-err)

<a id="请求体"></a>

<a id="h-ragapi-oss-import-req"></a>

### 请求体

按字段组查找

-   [`fileDetails[]`](#kb-in-fileDetails)
-   [`fileDetails[].parserConfig`](#kb-in-fileDetails-array--parserConfig)
-   [`data`](#kb-out-data)
-   [`data.addFileResultList[]`](#kb-out-data--addFileResultList)

点按完整路径选中后即可复制。

<a id="kb-in-categoryId"></a>

`categoryId`string必填

示例值 `cate_abc123`

类目 ID，通过 `listCategory` 获取。

<a id="kb-in-categoryType"></a>

`categoryType`string必填

示例值 `UNSTRUCTURED`

类目类型，默认 `UNSTRUCTURED`。

枚举取值：

1.  `UNSTRUCTURED`
    
2.  `SESSION_FILE`。
    

<a id="kb-in-ossBucket"></a>

`ossBucket`string必填

示例值 `my-docs-bucket`

OSS Bucket 名称。

<a id="kb-in-ossRegionId"></a>

`ossRegionId`string必填

示例值 `cn-beijing`

OSS 所在地域，如 cn-beijing。

<a id="kb-in-fileDetails"></a>

`fileDetails`array<object>必填

示例值 `[{"fileName":"faq.txt","ossKey":"docs/faq.txt"}]`

要导入的文件详情列表，1–10 个元素。

子字段（4）

<a id="kb-in-fileDetails-array--fileName"></a>

`fileName`string必填

fileDetails\[\].fileName

导入后的文件名称，长度 1–500 个字符。

<a id="kb-in-fileDetails-array--ossKey"></a>

`ossKey`string必填

fileDetails\[\].ossKey

OSS 对象 Key（文件在 Bucket 中的路径），长度 1–256 个字符。

<a id="kb-in-fileDetails-array--parser"></a>

`parser`string可选

fileDetails\[\].parser

示例值 `AUTO_SELECT`

解析器类型，默认 `AUTO_SELECT`

`AUTO_SELECT` 自动选择解析器。

`DOCMIND` 智能文档解析。

`DOCMIND_DIGITAL` 电子文档解析。

`DOCMIND_LLM_VERSION` 大模型文档解析。

`DASH_QWEN_VL_PARSER` Qwen VL 解析（需同时传 parserConfig）。

`DOCMIND_LLM_VERSION_MEDIA` 音视频解析。

categoryType 为 `UNSTRUCTURED` 时按类目数据解析设置解析文件。

为 `SESSION_FILE` 时系统使用默认方式解析（不支持更改）。

<a id="kb-in-fileDetails-array--parserConfig"></a>

`parserConfig`object条件必填

fileDetails\[\].parserConfig

解析配置，仅 parser 为 `DASH_QWEN_VL_PARSER` 时必填，其他解析方式无需传入。

子字段（2）

<a id="kb-in-fileDetails-array--parserConfig--modelName"></a>

`modelName`string可选

fileDetails\[\].parserConfig.modelName

视觉解析模型，枚举 `qwen3-vl-plus`。

<a id="kb-in-fileDetails-array--parserConfig--modelPrompt"></a>

`modelPrompt`string可选

fileDetails\[\].parserConfig.modelPrompt

解析提示词，长度 1–1500 字符。

<a id="kb-in-tags"></a>

`tags`array<string>可选

文件关联的标签列表，最多 10 个。

<a id="kb-in-aclScope"></a>

`aclScope`array<string>可选

本次请求中所有文件共用的初始读取范围。

ACL 已开启时，省略或传 `[]` 都保存为空标签。

ACL 已关闭时请省略，传 `[]` 也会校验失败。

标签格式见[批量更新文件 ACL](rag-api-batch-update-file-acl.md)。

<a id="kb-in-overWriteFileByOssKey"></a>

`overWriteFileByOssKey`boolean可选

当 ossKey 对应的文件已存在时是否覆盖，默认 false。

<a id="请求示例"></a>

<a id="h-ragapi-oss-import-eg"></a>

### 请求示例

设置同一业务空间的 `WORKSPACE_ID` 和 `DASHSCOPE_API_KEY`。 将 `YOUR_CATEGORY_ID` 换成[类目 ID](rag-api-list-category.md)。 替换 Bucket 名称、地域、对象路径和文件名。

<a id="fig-code-group"></a>

<a id="fig-code-group-请求命令-tab"></a>

请求命令

<a id="code-code-group-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/connector/dash/addFilesFromAuthorizedOss" \
    --data '{
      "categoryId": "YOUR_CATEGORY_ID",
      "categoryType": "UNSTRUCTURED",
      "ossBucket": "my-docs-bucket",
      "ossRegionId": "cn-beijing",
      "fileDetails": [
        {
          "fileName": "product-guide.pdf",
          "ossKey": "docs/product-guide.pdf"
        },
        {
          "fileName": "faq.docx",
          "ossKey": "docs/faq.docx"
        }
      ]
    }'
```

<a id="fig-code-group-请求体-tab"></a>

请求体

<a id="code-code-group-请求体"></a>

```json
{
  "categoryId": "YOUR_CATEGORY_ID",
  "categoryType": "UNSTRUCTURED",
  "ossBucket": "my-docs-bucket",
  "ossRegionId": "cn-beijing",
  "fileDetails": [
    {
      "fileName": "product-guide.pdf",
      "ossKey": "docs/product-guide.pdf"
    },
    {
      "fileName": "faq.docx",
      "ossKey": "docs/faq.docx"
    }
  ]
}
```

<a id="返回字段"></a>

<a id="h-ragapi-oss-import-dto"></a>

## 返回字段

即使 `code` 为 `Success`，也可能只有部分文件导入成功。如果返回 `data.addFileResultList`，只取 `status` 为 `SUCCESS` 的项。如果只返回 `data.fileIds`，使用列表中的 ID。然后用 `fileId` [逐个检查解析状态](rag-api-describe-file.md)。

<a id="kb-out-code"></a>

`code`string

响应码，成功时为 `Success`。

<a id="kb-out-data"></a>

`data`object

导入结果。

子字段（2）

<a id="kb-out-data--fileIds"></a>

`fileIds`array<string>

data.fileIds

文件 ID 列表。仅在响应包含该字段时读取，不要假设它与 `addFileResultList` 同时返回。

<a id="kb-out-data--addFileResultList"></a>

`addFileResultList`array<object>

data.addFileResultList

按对象返回的导入结果。用 `ossKey` 匹配请求项。

子字段（5）

<a id="kb-out-data--addFileResultList-array--ossKey"></a>

`ossKey`string

data.addFileResultList\[\].ossKey

对象在 Bucket 中的完整路径。

<a id="kb-out-data--addFileResultList-array--status"></a>

`status`string

data.addFileResultList\[\].status

单个对象的导入结果，例如 `SUCCESS`（成功）或 `FAILED`（失败）。导入成功后，文件可能仍在解析。

<a id="kb-out-data--addFileResultList-array--fileId"></a>

`fileId`string

data.addFileResultList\[\].fileId

文件 ID。失败项也可能包含此字段，先检查该项的 `status`。

<a id="kb-out-data--addFileResultList-array--parser"></a>

`parser`string

data.addFileResultList\[\].parser

文件解析器，例如 `AUTO_SELECT`。

<a id="kb-out-data--addFileResultList-array--msg"></a>

`msg`string

data.addFileResultList\[\].msg

该对象的导入提示。导入失败时，结合 `ossKey` 定位问题。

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

<a id="h-ragapi-oss-import-resp"></a>

### 响应示例

示例中只有 `product-guide.pdf` 导入成功。`msg` 的内容已省略。

<a id="code-block"></a>

```json
{
  "code": "Success",
  "status": 200,
  "data": {
    "addFileResultList": [
      {
        "ossKey": "docs/product-guide.pdf",
        "status": "SUCCESS",
        "fileId": "file_abc123",
        "parser": "AUTO_SELECT",
        "msg": "..."
      },
      {
        "ossKey": "docs/faq.docx",
        "status": "FAILED",
        "fileId": "file_def456",
        "parser": "AUTO_SELECT",
        "msg": "..."
      }
    ]
  },
  "requestId": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"
}
```

如果响应使用文件 ID 列表，格式如下。

<a id="code-block-2"></a>

```json
{
  "code": "Success",
  "status_code": 200,
  "data": {
    "fileIds": [
      "file_abc123",
      "file_def456"
    ]
  },
  "requestId": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"
}
```

<a id="错误码"></a>

<a id="h-ragapi-oss-import-err"></a>

## 错误码

| 状态码 | 错误码 `code` | 说明 |
| --- | --- | --- |
| 400 | `InvalidParameter` | 请求参数无效。`message` 示例：`Required parameter missing or invalid.` |
| 401 | `InvalidApiKey` | 鉴权失败，API Key 无效或缺失。`message` 示例：`Invalid API-key provided.` |

HTTP 200 也可能表示业务失败。先检查 `code` 是否为 `Success`，再读取 `data`。部分响应只含 `status_code`，不含 `status`。

参数错误时，接口可能返回 HTTP 200 和 `code=InvalidParameter`，并省略 `data`。先检查 `code`，再读取结果。
