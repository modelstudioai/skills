---
source_url: https://help.aliyun.com/zh/model-studio/integration-complete
---

# 调用接入模板

向接入模板发送消息，启动会话或延续已有会话，并返回回复。支持多轮会话与 SSE 流式输出。

<a id="前提"></a>

<a id="h-ic-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，并已创建接入模板。详见[API 总览与认证](../managed-agents-api-overview.md)与[接入管理](../../../application-user-guide/agent-development/managed-agents/managed-agents-session/managed-agents-integration.md)。

<a id="接口"></a>

<a id="h-ic-endpoint"></a>

## 接口

POST`/api/v2/apps/agent/{session_template_id}/completions`

向接入模板发送一条消息，按模板当前配置创建会话或延续已有会话，并返回回复。

<a id="路径参数"></a>

<a id="h-ic-path"></a>

## 路径参数

`session_template_id`string必填

接入模板 ID，在控制台接入模板详情页复制。

<a id="请求体"></a>

<a id="h-ic-req"></a>

## 请求体

`input`array<object>必填

本轮消息列表，仅包含一条 `user` 消息。每个元素包含以下子字段：

`role`string必填

消息角色，仅支持 `user`。

`type`string可选

消息类型，示例为 `message`。

`content`array<object>必填

非空内容块列表，支持 `text`、`image`、`file`、`video` 类型。内容块字段见[多模态输入](#h-ic-multimodal)。

`session_id`string可选

多轮会话 ID。首次调用不传；续轮传入上一轮响应中的 `session_id`，并只传本轮新增消息。

`stream`boolean可选

是否以 SSE 流式返回，默认 `false`。为 `true` 时返回增量内容帧和终态 `response` 帧。

<a id="请求示例"></a>

<a id="h-ic-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -sS -X POST "https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v2/apps/agent/{SESSION_TEMPLATE_ID}/completions" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "input": [
      {
        "role": "user",
        "type": "message",
        "content": [{"type": "text", "text": "只回复两个字：可以"}]
      }
    ],
    "stream": false
  }'
```

<a id="响应字段"></a>

<a id="h-ic-dto"></a>

## 响应字段

`id`string

响应 ID。

`object`string

固定为 `response`。

`status`string

响应状态，示例为 `completed`。

`output`array<object>

回复消息列表。每个元素包含以下子字段：

`type`string

消息对象类型，示例为 `message`。

`role`string

回复角色，示例为 `assistant`。

`content`array<object>

回复内容块列表。每个内容块包含以下子字段：

`type`string

内容块类型，示例为 `text`。

`text`string

回复文本。

`usage`object

本轮 Token 用量。包含以下子字段：

`input_tokens`integer

输入 Token 数。

`output_tokens`integer

输出 Token 数。

`total_tokens`integer

总 Token 数。

`session_id`string

会话 ID，用于后续轮次请求。

`model`string

实际使用的模型 ID。

<a id="响应示例"></a>

<a id="h-ic-resp"></a>

## 响应示例

<a id="code-block"></a>

```json
{
  "id": "2a3793d3-301a-9ffe-8ff3-b4827f35f6de",
  "object": "response",
  "status": "completed",
  "output": [
    {
      "type": "message",
      "role": "assistant",
      "content": [
        {"type": "text", "text": "可以"}
      ]
    }
  ],
  "usage": {
    "input_tokens": 8878,
    "output_tokens": 16,
    "total_tokens": 8894
  },
  "session_id": "sesn_xxx",
  "model": "qwen3.8-flash"
}
```

<a id="流式输出"></a>

<a id="h-ic-stream"></a>

## 流式输出

请求体传入 `"stream": true` 并设置请求头 `x-dashscope-sse: enable` 时，响应以 SSE 返回。逐行读取 `data:` 帧，`object` 为 `content` 的帧返回增量文本，`object` 为 `message` 的帧返回完整消息，终态 `object` 为 `response` 的帧包含 `session_id` 和 `usage`。

<a id="流式响应字段"></a>

<a id="h-ic-stream-fields"></a>

## 流式响应字段

`object`string

帧类型：`content` 为增量文本帧，`message` 为完整消息帧，`response` 为终态响应帧。

`status`string

帧状态，示例为 `in_progress` 或 `completed`。

`delta`boolean

`object` 为 `content` 时表示是否为增量文本帧。

`text`string

`object` 为 `content` 时的增量文本。

`output`array<object>

终态 `response` 帧的回复消息列表，结构同[响应字段](#h-ic-dto)中的 `output`。每个元素包含以下子字段：

`type`string

消息对象类型，示例为 `message`。

`role`string

回复角色，示例为 `assistant`。

`content`array<object>

回复内容块列表，每个内容块包含 `type`、`text` 子字段。

`usage`object

终态 `response` 帧的 Token 用量。包含以下子字段：

`input_tokens`integer

输入 Token 数。

`output_tokens`integer

输出 Token 数。

`total_tokens`integer

总 Token 数。

`session_id`string

终态 `response` 帧的会话 ID，用于后续轮次请求。

`model`string

终态 `response` 帧的模型 ID。

<a id="请求示例-2"></a>

<a id="h-ic-stream-eg"></a>

## 请求示例

<a id="fig-code-group-2"></a>

<a id="fig-code-group-2-curl-tab"></a>

curl

<a id="code-code-group-2-curl"></a>

```bash
curl -N -sS -X POST "https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v2/apps/agent/{SESSION_TEMPLATE_ID}/completions" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -H "Accept: text/event-stream" \
  -H "x-dashscope-sse: enable" \
  -d '{
    "input": [
      {
        "role": "user",
        "type": "message",
        "content": [{"type": "text", "text": "只回复两个字：流式"}]
      }
    ],
    "stream": true
  }'
```

<a id="响应示例-2"></a>

<a id="h-ic-stream-resp"></a>

## 响应示例

<a id="code-block-2"></a>

```text
id:1
event:message
:HTTP_STATUS/200
data:{"sequence_number":1,"object":"content","status":"in_progress","type":"text","index":0,"delta":true,"msg_id":"msg_xxx","text":"流式"}

id:2
event:message
:HTTP_STATUS/200
data:{"sequence_number":2,"object":"message","status":"completed","id":"msg_xxx","type":"message","role":"assistant","content":[{"sequence_number":null,"object":"content","status":"completed","type":"text","index":0,"delta":false,"msg_id":"msg_xxx","text":"流式"}],"code":null,"message":null,"metadata":null}

id:3
event:message
:HTTP_STATUS/200
data:{"sequence_number":3,"object":"response","status":"completed","id":"resp_xxx","output":[{"sequence_number":2,"object":"message","status":"completed","id":"msg_xxx","type":"message","role":"assistant","content":[{"sequence_number":null,"object":"content","status":"completed","type":"text","index":0,"delta":false,"msg_id":"msg_xxx","text":"流式"}],"code":null,"message":null,"metadata":null}],"usage":{"input_tokens":8879,"output_tokens":24,"total_tokens":8903},"session_id":"sesn_xxx","model":"qwen3.8-flash"}
```

<a id="多模态输入"></a>

<a id="h-ic-multimodal"></a>

## 多模态输入

<a id="内容块字段"></a>

<a id="h-ic-multimodal-fields"></a>

## 内容块字段

`content`array<object>必填

非空内容块列表。每个内容块包含以下子字段：

`type`string可选

内容块类型：`text`、`image`、`file`、`video`，示例为 `text`。

`text`string

`type` 为 `text` 时的文本内容。

`image_url`string

`type` 为 `image` 时的图片 URL。

`video_url`string

`type` 为 `video` 时的视频 URL。

`file_id`string

文件资源 ID；用于 `file` 内容块时需同时传入 `filename`。

`filename`string

`type` 为 `file` 时的文件名，需与 `file_id` 同时传入。

`media_type`string

`type` 为 `file` 时文件的 MIME 类型，示例为 `application/pdf`。

<a id="请求示例-3"></a>

<a id="h-ic-multimodal-eg"></a>

## 请求示例

<a id="fig-code-group-3"></a>

<a id="fig-code-group-3-curl-tab"></a>

curl

<a id="code-code-group-3-curl"></a>

```bash
curl -sS -X POST "https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v2/apps/agent/{SESSION_TEMPLATE_ID}/completions" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "input": [
      {
        "role": "user",
        "type": "message",
        "content": [
          {"type": "text", "text": "这张图里有什么？只回答一句话"},
          {"type": "image", "image_url": "https://dashscope.oss-cn-beijing.aliyuncs.com/images/dog_and_girl.jpeg"}
        ]
      }
    ],
    "stream": false
  }'
```

<a id="错误码"></a>

<a id="h-ic-err"></a>

## 错误码

本接口的错误响应分为两类：

-   鉴权网关错误（如 401 `InvalidApiKey`）：返回扁平结构 `{"request_id", "code", "message"}`。
-   服务业务错误：返回 `type=error` 结构，错误类型和原因位于 `error.type` 与 `error.message`；排查时可结合 `error.message` 中的 `request_id` 或响应头 `x-request-id` 获取请求 ID。

| 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | `InvalidParameter` | 请求参数非法，例如 `input` 不是恰好一条 `user` 消息，或 `content` 为空。 |
| 401 | `InvalidApiKey` | 未提供 API Key 或 API Key 无效（网关层）。 |
| 404 | `session_template_not_found` / `session_not_found` | 接入模板或会话不存在。 |
