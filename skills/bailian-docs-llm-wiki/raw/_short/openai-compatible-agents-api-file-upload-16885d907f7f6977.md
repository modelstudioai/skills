---
source_url: https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-file-upload
---

# 上传 File

通过 multipart/form-data 上传 Agent API 源文件，取得 file\_id。

<a id="接口"></a>

<a id="h-oa-file-upload-api"></a>

## 接口

使用 `multipart/form-data` 上传当前工作空间的源文件。成功返回 `200` 和文件元数据。上传与写入环境是两步操作，拿到 `file_id` 后还需[写入环境文件](openai-compatible-agents-api-environment-file-cr-f8552f442d3bb910.md)。

OpenAI SDK 的 `client.files.create()` 默认请求 `/files`，替换 Base URL 后不能直接使用；请按本文示例请求 `/agents/file`。

POST`/agents/file`

<a id="请求体"></a>

<a id="h-oa-file-upload-params"></a>

## 请求体

`file`二进制文件必填

表单中的文件部分；文件名从表单解析

不需要 `purpose` 字段。服务端固定按 Agent API 来源保存文件。上传大小受网关和内容审核限制。

<a id="请求示例"></a>

<a id="h-oa-file-upload-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -sS -X POST "$BASE_URL/agents/file" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "OpenAI-Beta: agents=v1" \
  -F "file=@input.txt;type=text/plain"
```

<a id="响应字段"></a>

<a id="h-oa-file-upload-response"></a>

## 响应字段

`id`string

源文件 ID

`object`string

资源类型，固定为 `file`

`bytes`integer / null

文件大小，单位字节

`created_at`integer

创建时间，Unix 秒

`filename`string

文件名

`status`string

文件状态：`uploaded`、`processed` 或 `error`。`processed` 表示文件可用；`uploaded` 表示已上传、正在内容审核；`error` 表示处理失败或未通过内容审核

上传成功不表示文件已通过检查或可以立即写入环境。文件处于检查中或检查未通过时，写入环境可能失败或等待。

<a id="响应示例"></a>

<a id="h-oa-file-upload-resp"></a>

## 响应示例

<a id="code-block"></a>

```json
{
  "id": "file_xxx",
  "object": "file",
  "bytes": 18,
  "created_at": 1794321796,
  "filename": "input.txt",
  "status": "uploaded"
}
```

<a id="错误码"></a>

<a id="h-oa-file-upload-errors"></a>

## 错误码

| HTTP 状态码 | 错误类型 / 错误码 | 解决方案 |
| --- | --- | --- |
| `400` | `invalid_request_error` / `invalid_request_error`，`param=file` | 选择非空文件后重试 |
| `413` | `invalid_request_error` / `invalid_request_error`，`param=file` | 减小文件大小后重试 |
| — | 可能返回 `No such File` 或 batch 用途限制 | 改用 `/agents/file` 上传源文件 |

网关拒绝可能使用不同状态和结构。排查时保留 HTTP 状态、`x-request-id` 和文件元数据。
