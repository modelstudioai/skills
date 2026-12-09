---
source_url: https://help.aliyun.com/zh/model-studio/sandbox-api-file-status
---

# 查询模板文件状态

读取模板文件元数据、校验状态和是否可下载，并可等待状态变为 available。

<a id="前提"></a>

<a id="h-sbxapi-file-status-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见 [API 总览与认证](../sandbox-api-overview.md)。已取得待查询的 `fileId`。

<a id="接口"></a>

<a id="h-sbxapi-file-status-endpoint"></a>

## 接口

GET`/files/{fileId}`

读取模板文件元数据、校验状态和是否可下载。`get` 查询一次当前状态；`awaitAvailable` 轮询到 `available` 后返回文件对象。

SDK：`client.templateFiles().get(fileId)`、`client.templateFiles().awaitAvailable(fileId, wait)`；Python 为 `client.template_files.get(file_id)`、`client.template_files.wait_available(file_id, timeout=600)`。

<a id="状态说明"></a>

<a id="h-sbxapi-file-status-state"></a>

## 状态说明

`status` 取值：

-   `checking`：已确认上传，等待平台校验。
-   `available`：校验通过，可用于模板挂载。
-   `rejected`：文件内容未通过校验。
-   `type_rejected`：文件类型不支持。

仅 `available` 可用于模板挂载。`available` 不表示允许下载，下载前检查 `downloadable`。

`uploading`、`failed`、`deleted` 不作为本接口的可见状态返回；未找到或不可见时按服务端错误响应处理。SDK 等待逻辑也识别 `failed`、`deleted` 等失败状态，但不把它们作为当前 GET 的正常响应。

<a id="请求头"></a>

<a id="h-sbxapi-file-status-headers"></a>

## 请求头

`Authorization`string必填

`Bearer <平台APIKey>`，使用对当前工作空间有权限的百炼 API Key。SDK 通过客户端 `apiKey(...)` 自动设置。

<a id="路径参数"></a>

<a id="h-sbxapi-file-status-path"></a>

## 路径参数

`fileId`string必填

文件业务 ID，非空，以 `file_` 开头，最长 64 字符。使用当前工作空间内可访问的文件 ID。

<a id="sdk-等待参数"></a>

<a id="h-sbxapi-file-status-sdk"></a>

## SDK 等待参数

`wait`Duration等待方法必填

Java `awaitAvailable` 的本地总等待预算，正时长，无方法级默认值。不是文件服务 JSON 字段。单次请求默认 30 秒，轮询默认 350 毫秒，可由客户端配置。Python `wait_available` 使用秒数作为 `timeout`，默认 600 秒。

<a id="请求体"></a>

<a id="h-sbxapi-file-status-req"></a>

## 请求体

`Body`none可选

GET 无业务请求体。

<a id="响应字段"></a>

<a id="h-sbxapi-file-status-resp"></a>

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

<a id="h-sbxapi-file-status-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X GET "$BASE_URL/files/file_example" \
  -H "Authorization: Bearer $BAILIAN_API_KEY"
```

<a id="fig-code-group-java-tab"></a>

Java

<a id="code-code-group-java"></a>

```java
import java.time.Duration;

TemplateFile file = client.templateFiles().get("file_example");
TemplateFile ready = client.templateFiles()
        .awaitAvailable("file_example", Duration.ofMinutes(5));
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
file = client.template_files.get("file_example")
ready = client.template_files.wait_available("file_example", timeout=300)
```

客户端初始化见 [SDK](../../../application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-dashscope-sdk.md)。

`BASE_URL` 为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio`，`BAILIAN_API_KEY` 为阿里云百炼 API Key。

<a id="响应示例"></a>

<a id="h-sbxapi-file-status-resp-eg"></a>

## 响应示例

HTTP 200 返回文件元数据。以下示例已可挂载，但不允许公开下载：

<a id="code-block"></a>

```json
{
  "id": "file_example",
  "type": "file",
  "filename": "config.json",
  "mime_type": "application/json",
  "size_bytes": 18,
  "downloadable": false,
  "status": "available",
  "created_at": "2026-11-19T08:00:00Z",
  "request_id": "req_example"
}
```

> **说明**
>
> `get` 只查询当前状态；`awaitAvailable` 或 `wait_available` 在状态为 `available` 时返回，遇到 `rejected`、`type_rejected` 等失败状态抛出 `FILE_*` 异常，超出等待预算抛出 `SandboxWaitTimeoutException`（Python 为 `SandboxWaitTimeoutError`）。需要下载时，先确认 `downloadable` 为 `true`，再调用[下载模板文件](sandbox-api-file-download.md)。

错误码见 [Harness Sandbox API 错误码](../sandbox-api-errors.md)。
