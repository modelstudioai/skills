---
source_url: https://help.aliyun.com/zh/model-studio/sandbox-api-file-delete
---

# 删除模板文件

删除不再使用的模板文件，返回删除回执；删除后不可恢复。

<a id="前提"></a>

<a id="h-sbxapi-file-delete-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见 [API 总览与认证](../sandbox-api-overview.md)。已确认该文件不再被模板或实例引用。

<a id="接口"></a>

<a id="h-sbxapi-file-delete-endpoint"></a>

## 接口

DELETE`/files/{fileId}`

删除不再使用的模板文件。HTTP 200 返回裸删除回执，SDK 返回 `void`，不暴露删除回执对象。

SDK：`client.templateFiles().delete(fileId)`；Python 为 `client.template_files.delete(file_id)`。

<a id="请求头"></a>

<a id="h-sbxapi-file-delete-headers"></a>

## 请求头

`Authorization`string必填

`Bearer <平台APIKey>`，使用对当前工作空间有权限的百炼 API Key。SDK 通过客户端 `apiKey(...)` 自动设置。

<a id="路径参数"></a>

<a id="h-sbxapi-file-delete-path"></a>

## 路径参数

`fileId`string必填

文件业务 ID，非空，以 `file_` 开头，最长 64 字符。使用当前工作空间内可访问的文件 ID。

<a id="请求体"></a>

<a id="h-sbxapi-file-delete-req"></a>

## 请求体

`Body`none可选

DELETE 无业务请求体。

<a id="响应字段"></a>

<a id="h-sbxapi-file-delete-resp"></a>

## 响应字段

`id`string

已删除文件的业务 ID，与路径中的 `fileId` 对应。

`type`string

固定为 `file_deleted`。

`request_id`string

请求追踪 ID。

`Java 返回值`void

正常结束无返回对象；HTTP 错误通过 `SandboxApiException` 表达。

<a id="请求示例"></a>

<a id="h-sbxapi-file-delete-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X DELETE "$BASE_URL/files/file_example" \
  -H "Authorization: Bearer $BAILIAN_API_KEY"
```

<a id="fig-code-group-java-tab"></a>

Java

<a id="code-code-group-java"></a>

```java
client.templateFiles().delete("file_example");
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
client.template_files.delete("file_example")
```

客户端初始化见 [SDK](../../../application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-dashscope-sdk.md)。

`BASE_URL` 为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio`，`BAILIAN_API_KEY` 为阿里云百炼 API Key。

<a id="响应示例"></a>

<a id="h-sbxapi-file-delete-resp-eg"></a>

## 响应示例

HTTP 200：

<a id="code-block"></a>

```json
{
  "id": "file_example",
  "type": "file_deleted",
  "request_id": "req_example"
}
```

> **说明**
>
> 删除后不可恢复。清理时先释放使用该文件的实例，再删除关联模板，最后删除模板文件。HTTP 错误由 `SandboxApiException` 表达，SDK 不返回删除回执对象。

错误码见 [Harness Sandbox API 错误码](../sandbox-api-errors.md)。
