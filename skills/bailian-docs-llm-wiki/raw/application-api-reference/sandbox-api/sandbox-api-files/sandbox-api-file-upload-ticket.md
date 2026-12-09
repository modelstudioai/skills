---
source_url: https://help.aliyun.com/zh/model-studio/sandbox-api-file-upload-ticket
---

# 申请预签名上传票据

登记待上传的模板文件，返回文件 ID、签名上传 URL 和有效期。

<a id="前提"></a>

<a id="h-sbxapi-file-ticket-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../sandbox-api-overview.md)。目标环境已开启 HTTP 预签名上传。

<a id="接口"></a>

<a id="h-sbxapi-file-ticket-endpoint"></a>

## 接口

POST`/files`

登记待上传的模板文件，返回文件 ID、签名上传 URL 和有效期。此时尚未上传文件内容。响应为裸上传票据，不使用 `data` 包装。

SDK：`templateFiles().prepareUpload(request)`；Java 传入 `TemplateFilesClient.UploadRequest`。

<a id="请求头"></a>

<a id="h-sbxapi-file-ticket-headers"></a>

## 请求头

`Authorization`string必填

`Bearer <平台APIKey>`，使用对当前工作空间有权限的百炼 API Key。SDK 通过客户端 `apiKey(...)` 自动设置。

`Content-Type`string必填

固定为 `application/json`。本次请求不发送文件字节。

<a id="请求体"></a>

<a id="h-sbxapi-file-ticket-req"></a>

## 请求体

`filename`string必填

非空文件名。文件类型和配额按当前环境校验。

`mime_type`string可选

文件 MIME 类型。省略时由平台结合文件名归一化。

`size_bytes`integer可选

文件大小，单位字节，须为非负数。用于上传前预检；最终大小以完成确认时读取的实际对象为准。

`source`string模板用途必填

固定为 `sandbox_template`。SDK 自动设置，调用方无需单独指定。

<a id="sdk-参数"></a>

<a id="h-sbxapi-file-ticket-sdk"></a>

## SDK 参数

`request`UploadRequest必填

`TemplateFilesClient.UploadRequest`，使用 `new UploadRequest(filename)` 或 `new UploadRequest(filename, mimeType, sizeBytes)` 构造。单参数构造器不发送 `mime_type` 和 `size_bytes`。

<a id="响应字段"></a>

<a id="h-sbxapi-file-ticket-resp"></a>

## 响应字段

`id`string

预创建文件 ID。后续完成、查询与删除使用同一个 ID。

`status`string

固定为 `uploading`。

`upload_url`string

临时签名 PUT URL，保留完整查询参数。只用于本次文件直传。

`upload_expires_at`string

RFC 3339 过期时间。有效期由服务配置，以该字段为准。

`request_id`string

本次请求的追踪 ID。SDK `UploadTicket` 没有对应 getter。

<a id="请求示例"></a>

<a id="h-sbxapi-file-ticket-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X POST "$BASE_URL/files" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "filename": "config.json",
    "mime_type": "application/json",
    "size_bytes": 18,
    "source": "sandbox_template"
  }'
```

<a id="fig-code-group-java-tab"></a>

Java

<a id="code-code-group-java"></a>

```java
UploadTicket ticket = client.templateFiles().prepareUpload(
        new TemplateFilesClient.UploadRequest(
                "config.json", "application/json", 18L));
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
from dashscope.applications.agentstudio.sandbox import UploadRequest

ticket = client.template_files.prepare_upload(
    UploadRequest(
        filename="config.json",
        mime_type="application/json",
        size_bytes=18,
    )
)
```

客户端初始化见 [SDK](../../../application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-dashscope-sdk.md)。

其中 `BASE_URL` 为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio`，`BAILIAN_API_KEY` 为阿里云百炼 API Key。

<a id="响应示例"></a>

<a id="h-sbxapi-file-ticket-resp-eg"></a>

## 响应示例

HTTP 200 返回裸上传票据：

<a id="code-block"></a>

```json
{
  "id": "file_example",
  "status": "uploading",
  "upload_url": "https://storage.example.com/<object>?<signed-query>",
  "upload_expires_at": "2026-11-19T08:10:00Z",
  "request_id": "req_example"
}
```

> **说明**
>
> 目标环境须开启 HTTP 预签名上传，默认关闭；未开启时改用[表单上传模板文件](sandbox-api-file-upload-form.md)。票据只登记文件，尚未传输内容。取得票据后，把文件字节 PUT 到 `upload_url`，再调用 `POST /files/{id}/complete` 完成接口；完成、查询和删除使用同一个 `id`。过期时间以 `upload_expires_at` 为准，过期后重新申请。

错误码见 [Harness Sandbox API 错误码](../sandbox-api-errors.md)。
