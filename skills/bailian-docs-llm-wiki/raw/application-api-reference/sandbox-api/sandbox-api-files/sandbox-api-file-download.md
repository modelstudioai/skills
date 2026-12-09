---
source_url: https://help.aliyun.com/zh/model-studio/sandbox-api-file-download
---

# 下载模板文件

把允许下载的模板文件读取为二进制响应，并保存到本地目标路径。

<a id="前提"></a>

<a id="h-sbxapi-file-download-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见 [API 总览与认证](../sandbox-api-overview.md)。文件状态为 `available`，且 `downloadable` 为 `true`。

<a id="接口"></a>

<a id="h-sbxapi-file-download-endpoint"></a>

## 接口

GET`/files/{fileId}/content`

把允许下载的模板文件读取为二进制响应。响应体是文件原始内容，不是 JSON。

SDK：`client.templateFiles().download(fileId, target)`；Python 为 `client.template_files.download(file_id, target)`。

<a id="请求头"></a>

<a id="h-sbxapi-file-download-headers"></a>

## 请求头

`Authorization`string必填

`Bearer <平台APIKey>`，使用对当前工作空间有权限的百炼 API Key。SDK 通过客户端 `apiKey(...)` 自动设置。

`Accept`stringSDK 自动设置

SDK 发送 `application/octet-stream`。实际响应 `Content-Type` 可为文件 MIME 类型。

<a id="路径参数"></a>

<a id="h-sbxapi-file-download-path"></a>

## 路径参数

`fileId`string必填

文件业务 ID，非空，以 `file_` 开头，最长 64 字符。使用当前工作空间内可访问的文件 ID。

<a id="sdk-参数"></a>

<a id="h-sbxapi-file-download-sdk"></a>

## SDK 参数

`target`Path必填

本地目标文件路径，无默认值。父目录须存在且可写。此参数与响应 Body 无关，SDK 将完整响应写入该路径。

<a id="响应"></a>

<a id="h-sbxapi-file-download-resp"></a>

## 响应

`HTTP Body`binary

文件原始内容字节，不是 JSON，也没有 `data` 或 `request_id` 业务包装。

`Content-Type`string

文件的 MIME 类型；无法确定时为 `application/octet-stream`。

`Content-Disposition`string

附件下载名，含 ASCII 回退 `filename` 和 UTF-8 `filename*`。

`Content-Length`string可选

十进制字节数字符串。服务端保存的大小大于 0 时设置。

`X-Content-Type-Options`string

固定为 `nosniff`。

`Java 返回值`Path

与方法入参 `target` 相同。完整下载成功后替换已有目标文件；失败不以部分下载覆盖目标文件。

<a id="请求示例"></a>

<a id="h-sbxapi-file-download-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X GET "$BASE_URL/files/file_example/content" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Accept: application/octet-stream" \
  --output ./config.json
```

<a id="fig-code-group-java-tab"></a>

Java

<a id="code-code-group-java"></a>

```java
import java.nio.file.Path;
import java.nio.file.Paths;

Path saved = client.templateFiles()
        .download("file_example", Paths.get("config.json"));
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
saved = client.template_files.download("file_example", "config.json")
```

客户端初始化见 [SDK](../../../application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-dashscope-sdk.md)。

`BASE_URL` 为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio`，`BAILIAN_API_KEY` 为阿里云百炼 API Key。

<a id="响应示例"></a>

<a id="h-sbxapi-file-download-resp-eg"></a>

## 响应示例

<a id="code-block"></a>

```http
HTTP/1.1 200 OK
Content-Type: application/json
Content-Disposition: attachment; filename="config.json"; filename*=UTF-8''config.json
X-Content-Type-Options: nosniff

<config.json 的原始字节>
```

> **说明**
>
> 只有 `downloadable` 为 `true` 的文件可以下载；为 `false` 时返回 HTTP 403 错误 JSON，SDK 抛出异常，不返回 `Path`。下载前可通过[查询模板文件状态](sandbox-api-file-status.md)确认 `downloadable`。`target` 的父目录须已存在且可写。

错误码见 [Harness Sandbox API 错误码](../sandbox-api-errors.md)。
