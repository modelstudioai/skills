---
source_url: https://help.aliyun.com/zh/model-studio/sandbox-api-file-upload-form
---

# 表单上传模板文件

直接提交文件内容并登记为模板文件，返回文件 ID 和处理状态。

<a id="前提"></a>

<a id="h-sbxapi-file-form-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../sandbox-api-overview.md)。

<a id="接口"></a>

<a id="h-sbxapi-file-form-endpoint"></a>

## 接口

POST`/files`

直接提交文件内容和 `source=sandbox_template`，把文件登记为模板文件。响应为裸文件元数据，不使用 `data` 包装。

SDK：`templateFiles().upload(path)` 读取本地文件并自动带上 `source=sandbox_template`。

<a id="请求头"></a>

<a id="h-sbxapi-file-form-headers"></a>

## 请求头

`Authorization`string必填

`Bearer <平台APIKey>`，使用对当前工作空间有权限的百炼 API Key。SDK 通过客户端 `apiKey(...)` 自动设置。

`Content-Type`string必填

`multipart/form-data; boundary=...`。SDK 自动生成 boundary。

<a id="表单字段"></a>

<a id="h-sbxapi-file-form-form"></a>

## 表单字段

`file`binary必填

非空可读文件。Part 带原文件名，SDK 使用 `application/octet-stream` 传输。文件类型、单文件大小和工作空间配额受当前环境限制。

`source`string模板用途必填

固定为 `sandbox_template`。省略时按普通文件处理，不属于模板文件。SDK 自动设置该字段。

<a id="sdk-参数"></a>

<a id="h-sbxapi-file-form-sdk"></a>

## SDK 参数

`path`Path必填

`upload(Path)` 的本地文件参数，无默认值。文件名取 `path.getFileName()`，不能含控制字符；内容从该文件流式读取。

<a id="响应字段"></a>

<a id="h-sbxapi-file-form-resp"></a>

## 响应字段

`id`string

文件业务 ID，`file_` 前缀。后续查询、完成、下载、删除或模板挂载均引用它。

`type`string

固定为 `file`。

`filename`string

平台保存的文件名，可能已去除路径和控制字符。

`mime_type`string

平台归一化后的 MIME 类型。

`size_bytes`integer

文件大小，单位字节，以平台当前保存的值为准。

`downloadable`boolean

是否允许公开内容下载。`available` 不等于可下载，必须检查此字段。

`status`string

文件处理状态，取值为 `checking`、`available`、`rejected`、`type_rejected`。仅 `available` 可用于模板挂载。

`created_at`string

RFC 3339 创建时间，服务端有创建时间时返回。

`request_id`string

本次请求的追踪 ID。响应不是 `data` 包装，`TemplateFile` 没有对应 getter。

<a id="请求示例"></a>

<a id="h-sbxapi-file-form-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X POST "$BASE_URL/files" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -F "file=@config.json" \
  -F "source=sandbox_template"
```

<a id="fig-code-group-java-tab"></a>

Java

<a id="code-code-group-java"></a>

```java
TemplateFile file = client.templateFiles().upload(Paths.get("config.json"));
String fileId = file.id();
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
file = client.template_files.upload("config.json")
file_id = file.id
```

客户端初始化见 [SDK](../../../application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-dashscope-sdk.md)。

其中 `BASE_URL` 为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio`，`BAILIAN_API_KEY` 为阿里云百炼 API Key。

<a id="响应示例"></a>

<a id="h-sbxapi-file-form-resp-eg"></a>

## 响应示例

HTTP 200 返回裸文件元数据：

<a id="code-block"></a>

```json
{
  "id": "file_example",
  "type": "file",
  "filename": "config.json",
  "mime_type": "application/json",
  "size_bytes": 18,
  "downloadable": false,
  "status": "checking",
  "created_at": "2026-11-19T08:00:00Z",
  "request_id": "req_example"
}
```

> **说明**
>
> 上传回执通常为 `checking`，不代表已经可挂载。轮询查询接口或调用 SDK 的等待方法，待 `status` 变为 `available` 后再引用文件。文件类型、单文件大小和工作空间配额受当前环境限制。`source` 固定为 `sandbox_template`；省略时按普通文件处理。大文件或需要直传时，改用[申请预签名上传票据](sandbox-api-file-upload-ticket.md)。

错误码见 [Harness Sandbox API 错误码](../sandbox-api-errors.md)。
