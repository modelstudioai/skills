---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-upload-lease
---

# 申请上传租约

上传文件到数据中心的第一步。返回 OSS 预签名 URL 和租约 ID，用于后续上传文件内容。

拿到租约后，按返回的请求头向签名地址 PUT 文件原始字节。上传成功后再[注册文件](rag-api-add-file.md)。参见[三语言上传示例](../../../application-user-guide/agent-context/knowledge-base/integration/rag-knowledge-base-api-guide.md#example-create)。

<a id="前提"></a>

<a id="h-ragapi-upload-lease-prereq"></a>

## 前提

已获取阿里云百炼 API Key（[控制台 API Key 页面](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key)）并完成鉴权配置，详见 [Knowledge（原RAG） API 概览](../rag-api-overview.md)与[鉴权](../rag-api-authentication.md)。数据导入接口与其他 Knowledge API（原RAG API） 使用相同的 Base URL 与鉴权方式，路径前缀为 `/api/v1/connector/dash/`。

<a id="接口"></a>

<a id="h-ragapi-upload-lease-endpoint"></a>

## 接口

**POST** `/api/v1/connector/dash/applyFileUploadLease`

完整上传流程为：1) 调用本接口获取租约 → 2) 使用返回的 URL 通过 PUT 上传文件到 OSS → 3) 调用 addFile 注册文件。

> **说明**
>
> 文件上传分为三步：
>
> 1.  **申请租约**（本接口）— 获取 OSS 预签名 URL 和 `leaseId`
> 2.  **PUT 上传到 OSS** — 使用返回的 `param.url` 和 `param.headers` 通过 HTTP PUT 上传文件二进制内容
> 3.  **注册文件**（[`addFile`](rag-api-add-file.md)）— 使用 `leaseId` 将文件注册到数据中心
>
> 请注意 `sizeBytes` 必须以**字符串格式**传入（如 `"1048576"`），不能传数字。

<a id="请求体"></a>

<a id="h-ragapi-upload-lease-req"></a>

## 请求体

| 字段 | 必填 | 类型 | 说明 | 示例值 |
| --- | --- | --- | --- | --- |
| `category` | 是 | string | 类目 ID（注意：此字段名为 category，不是 categoryId），通过 `listCategory` 获取。 | `cate_abc123` |
| `fileName` | 是 | string | 文件名称，包含扩展名。 | `product-guide.pdf` |
| `sizeBytes` | 是 | string | 文件大小（字节），以字符串格式传入。 | `1048576` |
| `contentMd5` | 是 | string | 文件内容的 MD5 值（Base64 编码），长度 1~64 个字符。 | `d41d8cd98f00b204e9800998ecf8427e` |
| `categoryType` | 否 | string | 类目类型，默认 `UNSTRUCTURED`。<br>`UNSTRUCTURED`：类目，用于构建知识库；<br>`SESSION_FILE`：用于智能体应用会话交互的文件。<br>使用 `SESSION_FILE` 时，addFile 的 categoryType 也须传 `SESSION_FILE`；<br>此类文件仅当前会话有效，关闭会话后过期（最长 7 天），不支持长期保存。 | — |
| `useInternalEndpoint` | 否 | boolean | 是否使用安全存储空间的内网 Endpoint 上传，默认 false。 | — |

<a id="请求示例"></a>

<a id="h-ragapi-upload-lease-eg"></a>

## 请求示例

<a id="code-block"></a>

```bash
curl -X POST "$BASE_URL/api/v1/connector/dash/applyFileUploadLease" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "category": "cate_abc123",
    "fileName": "product-guide.pdf",
    "sizeBytes": "1048576",
    "contentMd5": "d41d8cd98f00b204e9800998ecf8427e"
  }'
```

其中 `BASE_URL` 为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com`（`{workspace_id}` 为业务空间 ID），`BAILIAN_API_KEY` 为阿里云百炼 API Key。

<a id="响应示例"></a>

<a id="h-ragapi-upload-lease-resp"></a>

## 响应示例

成功返回 200。

<a id="code-block-2"></a>

```json
{
  "code": "Success",
  "message": "",
  "messageUnmodified": false,
  "requestId": "xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx",
  "data": {
    "type": "OSS.PreSignedUrl",
    "param": {
      "url": "https://oss-example.aliyuncs.com/...",
      "method": "PUT",
      "headers": {
        "x-bailian-extra": "MTkxMDA3MzE0NjA0NDgzNA==",
        "Content-Type": "text/plain"
      }
    },
    "leaseId": "82845f78ab0343ada293c9595ed93dbf.1782191906659"
  },
  "status": 200
}
```

<a id="响应字段"></a>

<a id="h-ragapi-upload-lease-dto"></a>

### 响应字段

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `code` | string | 响应码，成功时为 `Success`。 |
| `message` | string | 错误或提示信息，成功时为空字符串。 |
| `requestId` | string | 请求唯一标识，排查问题时请提供此 ID。 |
| `data` | object | 子字段见下表。 |
| `status` | integer | 业务状态码。成功为 `200`，参数错误等失败场景为 `400`。注意失败时 HTTP 状态码仍为 200，需根据本字段与 `code` 判断结果。 |

**`data` 子字段**

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `type` | string | 上传类型，固定为 `OSS.PreSignedUrl` |
| `leaseId` | string | 上传租约 ID，在注册文件时使用 |
| `param` | object | OSS 上传参数。子字段见下表。 |

**`data.param` 子字段**

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `url` | string | OSS 预签名上传 URL |
| `method` | string | HTTP 方法，固定为 `PUT` |
| `headers` | object | 上传时需要携带的请求头。子字段见下表。 |

**`data.param.headers` 子字段**

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `x-bailian-extra` | string | 百炼平台附加信息 |
| `Content-Type` | string | 内容类型 |

<a id="错误码"></a>

<a id="h-ragapi-upload-lease-err"></a>

## 错误码

| HTTP 状态码 | 错误码 `code` | 说明 |
| --- | --- | --- |
| 400 | `InvalidParameter` | 请求参数无效。`message` 示例：`Required parameter missing or invalid.` |
| 401 | `InvalidApiKey` | 鉴权失败，API Key 无效或缺失。`message` 示例：`Invalid API-key provided.` |

业务失败时 HTTP 状态码仍为 200，需根据响应体中的 `status` 与 `code` 判断结果。
