---
source_url: https://help.aliyun.com/zh/model-studio/sandbox-api-agent-file-upload
---

# 上传 Agent 附件

把文件上传到托管 Agent 实例，返回可随 Turn 引用的附件 ID。

<a id="前提"></a>

<a id="h-sbxapi-agent-upload-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../application-api-reference/sandbox-api/sandbox-api-overview.md)。目标实例状态为 `READY`。

<a id="接口"></a>

<a id="h-sbxapi-agent-upload-endpoint"></a>

## 接口

POST`/instances/{instanceId}/files`

把文件写入 Agent 实例所在的 Sandbox，返回可随 Turn 引用的附件 ID。

SDK：`agent.upload(path)` 读取本地文件并返回 `UploadedFile`；`upload(name, stream, sizeBytes)` 用于流式上传。Python 对应 `agent.upload(name_or_path, stream=None, size_bytes=-1)`。`id()` 对应响应中的 `file_id`。

<a id="请求头"></a>

<a id="h-sbxapi-agent-upload-headers"></a>

## 请求头

`Authorization`string必填

`Bearer <平台APIKey>`，使用当前工作空间的平台鉴权凭据。SDK 通过客户端 `apiKey(...)` 自动设置。

`Content-Type`string必填默认 application/octet-stream

发送原始文件字节。不是 `multipart/form-data`，也不是 JSON base64。

`Content-Length`integer可选

已知长度必须与实际字节数一致，允许 0。未知长度时不声明；默认上限为 16777216 字节，超限返回 413。

<a id="路径参数"></a>

<a id="h-sbxapi-agent-upload-path"></a>

## 路径参数

`instanceId`string必填

目标托管 Agent ID，实例须为 `READY`。

<a id="查询参数"></a>

<a id="h-sbxapi-agent-upload-query"></a>

## 查询参数

`name`string必填

文件名须 URL 编码。解码后非空白，最多 255 UTF-8 字节；禁止 `/`、反斜杠、`.`、`..` 及控制字符。

<a id="请求体"></a>

<a id="h-sbxapi-agent-upload-req"></a>

## 请求体

`Body`binary必填

原始文件内容，允许空文件。最大值以实例 `max_upload_bytes` 为准。

<a id="sdk-参数"></a>

<a id="h-sbxapi-agent-upload-sdk"></a>

## SDK 参数

`file`Path必填

`upload(Path)` 的本地普通文件参数。SDK 读取文件名与大小。

`name / content / sizeBytes`String / InputStream / long流式重载必填

流式上传参数。`sizeBytes=-1` 表示未知长度，不能小于 -1；SDK 接管并关闭输入流。

<a id="响应字段"></a>

<a id="h-sbxapi-agent-upload-resp"></a>

## 响应字段

`request_id`string

本次请求的追踪 ID，响应头同时有 `X-Request-Id`。

`data.file_id`string

Agent 附件 ID，后续写入 `attachment_ids`。不是模板文件 ID。

`data.instance_id`string

附件所属托管 Agent ID。

`data.name`string

原始文件名，保留中文。

`data.path`string

Sandbox 内保存路径，形如 `/workspace/uploads/<file_id>/<name>`。

`data.size_bytes`integer

实际上传的字节数，可以为 0。

`data.created_at`string

ISO 8601 附件登记时间。

<a id="请求示例"></a>

<a id="h-sbxapi-agent-upload-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X POST "$BASE_URL/instances/ai_example/files?name=%E8%B5%84%E6%96%99.txt" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/octet-stream" \
  --data-binary @资料.txt
```

<a id="fig-code-group-java-tab"></a>

Java

<a id="code-code-group-java"></a>

```java
import com.alibaba.dashscope.applications.agentstudio.sandbox.agent.UploadedFile;
import java.nio.file.Paths;

UploadedFile file = agent.upload(Paths.get("资料.txt"));
String fileId = file.id();
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
from dashscope.applications.agentstudio.sandbox import SandboxClient

with SandboxClient(base_url=BASE_URL, api_key=API_KEY) as client:
    agent = client.agents.connect("ai_example")
    file = agent.upload("资料.txt")
    file_id = file.id
```

客户端初始化见 [SDK](../application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-dashscope-sdk.md)。

`BASE_URL` 为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/agent-runtime`，`BAILIAN_API_KEY` 为阿里云百炼 API Key。

<a id="响应示例"></a>

<a id="h-sbxapi-agent-upload-resp-eg"></a>

## 响应示例

HTTP 201 返回附件元数据：

<a id="code-block"></a>

```json
{
  "request_id": "req_example",
  "data": {
    "file_id": "af_example",
    "instance_id": "ai_example",
    "name": "资料.txt",
    "path": "/workspace/uploads/af_example/资料.txt",
    "size_bytes": 5,
    "created_at": "2026-11-19T12:00:00Z"
  }
}
```

在[提交一次对话 Turn](sandbox-api-agent-turn-create-ca3300664ebe3c96.md)的 `attachment_ids` 中引用 `file_id`。

> **说明**
>
> 请求体是原始文件字节，不使用 multipart。附件只能由所属 Agent 实例引用，跨实例引用返回 409 `ATTACHMENT_INSTANCE_MISMATCH`。单文件上限以实例 `max_upload_bytes` 为准，默认 16 MiB，超限返回 413。

错误码见 [Harness Sandbox API 错误码](../application-api-reference/sandbox-api/sandbox-api-errors.md)。
