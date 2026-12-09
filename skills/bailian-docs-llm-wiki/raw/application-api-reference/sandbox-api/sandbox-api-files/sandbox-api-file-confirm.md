---
source_url: https://help.aliyun.com/zh/model-studio/sandbox-api-file-confirm
---

# 确认上传完成

通知平台直传内容已写入，触发文件校验和状态更新，并返回文件元数据。

<a id="前提"></a>

<a id="h-sbxapi-file-confirm-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见 [API 总览与认证](../sandbox-api-overview.md)。已将文件内容 PUT 到票据中的 `upload_url`。

<a id="接口"></a>

<a id="h-sbxapi-file-confirm-endpoint"></a>

## 接口

POST`/files/{fileId}/complete`

通知平台直传内容已写入，触发文件校验和状态更新，返回确认后的裸文件元数据。

SDK：`client.templateFiles().complete(fileId)`；Python 为 `client.template_files.complete(file_id)`。

<a id="请求头"></a>

<a id="h-sbxapi-file-confirm-headers"></a>

## 请求头

`Authorization`string必填

`Bearer <平台APIKey>`，使用对当前工作空间有权限的百炼 API Key。SDK 通过客户端 `apiKey(...)` 自动设置。

<a id="路径参数"></a>

<a id="h-sbxapi-file-confirm-path"></a>

## 路径参数

`fileId`string必填

文件业务 ID，非空，以 `file_` 开头，最长 64 字符。使用当前工作空间内可访问的文件 ID。

<a id="请求体"></a>

<a id="h-sbxapi-file-confirm-req"></a>

## 请求体

`Body`none可选

无业务请求体。文件 ID 位于路径，SDK 不发送 `file_id` Body 字段。

<a id="响应字段"></a>

<a id="h-sbxapi-file-confirm-resp"></a>

## 响应字段

`id`string

文件业务 ID，以 `file_` 开头。后续查询、完成、下载、删除或模板挂载均引用它。

`type`string

固定为 `file`。

`filename`string

平台保存的文件名，可能已去除路径和控制字符。

`mime_type`string

平台归一化后的 MIME 类型。

`size_bytes`integer

文件大小，单位字节。以平台当前保存的值为准。

`downloadable`boolean

是否允许公开内容下载。`available` 不等于可下载，必须检查此字段。

`status`string

可见状态为 `checking`、`available`、`rejected`、`type_rejected`。仅 `available` 可用于模板挂载。

`created_at`string

RFC 3339 创建时间；服务端有创建时间时返回。

`request_id`string

请求追踪 ID。响应不是 `data` 包装，SDK `TemplateFile` 没有对应 getter。

<a id="请求示例"></a>

<a id="h-sbxapi-file-confirm-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X POST "$BASE_URL/files/file_example/complete" \
  -H "Authorization: Bearer $BAILIAN_API_KEY"
```

<a id="fig-code-group-java-tab"></a>

Java

<a id="code-code-group-java"></a>

```java
TemplateFile completed = client.templateFiles().complete("file_example");
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
completed = client.template_files.complete("file_example")
```

客户端初始化见 [SDK](../../../application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-dashscope-sdk.md)。

`BASE_URL` 为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio`，`BAILIAN_API_KEY` 为阿里云百炼 API Key。

<a id="响应示例"></a>

<a id="h-sbxapi-file-confirm-resp-eg"></a>

## 响应示例

HTTP 200 返回确认后的文件元数据：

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
> 首次确认成功后文件通常为 `checking`，校验通过后变为 `available`。重复确认可能返回已经处于 `checking` 或 `available` 的文件。确认后平台读取实际上传对象并触发校验，票据中的 `size_bytes` 仅用于预检；仅 `available` 可用于模板挂载。需要等待可挂载状态时，调用[查询模板文件状态](sandbox-api-file-status.md)。目标环境需开启 HTTP 预签名上传。

错误码见 [Harness Sandbox API 错误码](../sandbox-api-errors.md)。
