---
source_url: https://help.aliyun.com/zh/model-studio/event-post
---

# 发送 Event

向会话写入事件：用户消息、中断、工具审批、回填函数结果。请求体顶层字段为 input（事件数组，长度 1-50）和可选 delivery，事件对象可携带自定义 metadata。

<a id="前提"></a>

<a id="h-ep-prereq"></a>

## 前提

已创建会话，详见[创建 Session](../session-create.md)。

<a id="接口"></a>

<a id="h-ep-endpoint"></a>

## 接口

POST`/sessions/{session_id}/events`

请求体顶层字段为 `input`（事件数组，长度 1-50）和可选 `delivery`。每个事件至少含 `role` 与 `type`。

<a id="路径参数"></a>

<a id="h-event-post-path"></a>

## 路径参数

`session_id`string必填

Session ID，格式 `sesn_<ULID>`

<a id="请求体字段"></a>

<a id="h-ep-body"></a>

## 请求体字段

`delivery`string可选

消息投递方式：`next_turn`（默认，队尾）或 `steer`（队首，有 active 轮立即注入）。

`input`array<object>必填

事件数组，长度 1-50；每个事件按 `type` 取对应结构

`role`string必填

`user` 或 `tool`

`type`string必填

`message`、`interrupt`、`tool_approval_response`、`function_call_output`、`tool_call_output`

`content`array<object>条件必填

结构由 `type` 决定，详见[客户端事件类型](#h-ep-types)；ContentBlock 类型见 [ContentBlock](#h-ep-cb)

`session_thread_id`string可选

多 agent 时定向中断子线程（`interrupt`），或把内置工具回填路由到子 agent 线程（`tool_call_output`）。`function_call_output` 显式指定时只允许当前会话的主线程 ID，建议省略

`is_error`boolean可选

工具执行失败或被中断时为 `true`（`function_call_output` / `tool_call_output`）；失败结果同样会结束该次调用的等待

`metadata`object可选

自由格式对象，键由调用方自定义，值支持字符串、数字、布尔、对象和数组；原样透传到响应回显、SSE 事件流和 `GET /events`，不参与模型输入；详见 [metadata](#h-ep-metadata)

<a id="客户端事件类型"></a>

<a id="h-ep-types"></a>

## 客户端事件类型

`message`object

发送消息，`role=user`，必填 `content`（ContentBlock 数组）。会话空闲时触发智能体进入 `running`；当前轮运行中发送时默认进入等待队列。投递方式由请求顶层 `delivery` 控制：`next_turn`（默认，队尾）或 `steer`（队首，有 active 轮立即注入）。

`interrupt`object

中断当前轮，`role=user`，会话回到 `idle`；可选 `session_thread_id` 定向中断子线程。

`tool_approval_response`object

回应工具审批，`role=user`。`content` 为单个 `data` 块，`content[].data` 包含：

`batch_id`string必填

审批批次 ID

`call_id`string必填

待裁决的工具调用 ID

`result`string必填

`allow` 或 `deny`

`deny_message`string可选

仅 `deny` 时作为工具输出回传给模型

同一请求内的多条响应必须属于同一个 `batch_id`。

`function_call_output`object

回填自定义工具结果，`role=tool`。`type` 必填，固定为 `function_call_output`；`content` 必填且仅含一个 `type=data` 的块，`content[].data` 包含：

`call_id`string必填

原样传回本次函数调用的 ID，无需 `batch_id`

`output`string必填

执行结果或错误说明。结构化结果请先序列化为字符串

事件顶层可选 `is_error`（执行失败时设为 `true`）与 `session_thread_id`（建议省略，显式指定时只允许当前会话的主线程 ID）。

`tool_call_output`object

回填平台内置工具结果，结构同 `function_call_output`。

`interrupt` 与普通 `message` 可在同一请求混发，语义为：先结束当前审批批次，再开始聊天。

> **说明**
>
> `tool_approval_response` 的 `batch_id` 与 `call_id` 共同标识一次审批（复合身份，且均非空），不能只按 `call_id` 匹配，也不得按 `call_id` 做会话级去重。工具审批仅支持主智能体，不支持在子智能体中使用。

等待队列中的消息默认按 `next_turn` 在后续轮次依次执行；请求顶层设置 `delivery=steer` 时消息进入队首，有 active 轮时立即注入。当前轮运行中可通过[查询等待队列](../session-inbox-api/session-inbox-get.md)查询，并[编辑](../session-inbox-api/session-inbox-update.md)、[引导](../session-inbox-api/session-inbox-steer.md)或[撤回](../session-inbox-api/session-inbox-delete.md)等待消息。

<a id="metadata-事件元数据"></a>

<a id="h-ep-metadata"></a>

## metadata：事件元数据

`metadata`object

事件对象可选顶层字段 `metadata`（object），用于携带自由格式的自定义键值对；没有固定子字段，键为字符串，键名由调用方自定义，值支持字符串、数字、布尔、对象和数组。`metadata` 会随事件原样透传到 POST 响应回显、SSE 事件流和 GET `/events` 查询结果，供调用方或前端读取；不参与模型输入，模型只读取事件的 `content`。在 `GET /events` 查询中，未携带 `metadata` 的事件该字段为 `null`。

> **说明**
>
> Java SDK 的
>
> `metadata` 参数为 `Map<String, String>`，只能传字符串值。示例使用 Python SDK 1.27.7、Java SDK 2.23.2，Java 的 `Map.of` 需要 JDK 9 及以上。

<a id="contentblock-消息内容"></a>

<a id="h-ep-cb"></a>

## ContentBlock：消息内容

`content` 是 ContentBlock 数组。每个块按 `type` 区分，必须严格选其中一种载体。

`text`object

纯文本，使用 `text` 字段。

`image`object

图片，使用 `image_url` 或 `file_id`（二选一）。图片进入模型视觉通道：公网 URL 或已上传文件 ID（解引用为临时 URL，仅本轮渲染、不持久化）。

`video`object

视频，使用 `video_url` 或 `file_id`（二选一）。视频进入模型视觉通道：公网 URL 或已上传文件 ID。

`audio`object

音频，使用 `data` + `format` 或 `file_id`（二选一）。仅出现在服务端推送/响应中（作为工具输出附件），不能作为客户端输入发送。

`file`object

文件，使用 `file_id` + `filename`。已上传文件 ID，需携带 `filename`（用于沙箱路径与文件清单）。不支持 base64 输入。文件由平台物化到会话沙箱，模型按需读取；`file_id` 为持久化真相源。

`data`object

结构化数据（JSON），使用 `data` 字段。服务端状态事件也用此承载。

`refusal`object

模型拒绝信息，仅出现在服务端推送中。

<a id="响应字段"></a>

<a id="h-ep-dto"></a>

## 响应字段

`data`array<object>

已受理事件的回显数组，与请求 `input` 顺序对齐；回显仅表示入队成功，不代表已被处理或裁决已生效

`object`string

对象类型，固定为 `message`

`id`string

服务端分配的消息 ID，格式 `msg_&lt;ULID&gt;`

`created_at`string

服务端写入时间，ISO 8601

`role`string

事件角色，回显请求中的 `role`（`user` / `tool`）

`type`string

事件类型，回显请求中所发事件的 `type`（如发送 `message` 则回显 `message`，发送 `tool_approval_response` 则回显 `tool_approval_response`），并非固定为 `message`

`status`string

写入状态，固定为 `completed`

`content`array<object>

ContentBlock 数组，结构同请求

`metadata`object

请求事件携带的 `metadata`，结构由请求决定，原样回显；仅当请求包含 `metadata` 时返回，不参与模型输入

`request_id`string

本次请求的唯一标识

<a id="示例-发送文本消息"></a>

<a id="h-ep-eg-msg"></a>

## 示例：发送文本消息

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X POST "$AGENTSTUDIO_URL/sessions/sesn_01K8ZQX3/events" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "input": [
      {
        "role": "user",
        "type": "message",
        "content": [
          {"type": "text", "text": "分析 /mnt/session/uploads/sales.csv 中 Q3 的销售趋势"}
        ],
        "metadata": {"source": "sales-report", "trace_id": "1234"}
      }
    ]
  }'
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
client.sessions.events.send(
    "sesn_01K8ZQX3",
    events=[
        user_message(
            "分析 /mnt/session/uploads/sales.csv 中 Q3 的销售趋势",
            metadata={"source": "sales-report", "trace_id": "1234"},
        )
    ],
)
```

<a id="fig-code-group-java-tab"></a>

Java

<a id="code-code-group-java"></a>

```java
client.sessions().events().send("sesn_01K8ZQX3",
    Collections.singletonList(
        ClientEvents.userMessage(
            "分析 /mnt/session/uploads/sales.csv 中 Q3 的销售趋势",
            null, // session_thread_id
            Map.of("source", "sales-report", "trace_id", "1234"))));
```

<a id="示例-回填自定义工具结果"></a>

<a id="h-ep-eg-fn"></a>

## 示例：回填自定义工具结果

将 `CALL_ID` 设为本次调用返回的 `content[0].data.call_id`。成功和失败两种结果只需提交一种。

成功示例：

<a id="code-block"></a>

```bash
curl -sS -X POST "$AGENTSTUDIO_URL/sessions/sesn_01K8ZQX3/events" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  --data-binary @- <<JSON
{
  "input": [{
    "role": "tool",
    "type": "function_call_output",
    "is_error": false,
    "content": [{
      "type": "data",
      "data": {
        "call_id": "$CALL_ID",
        "output": "订单 A123 已发货，预计明天送达。"
      }
    }]
  }]
}
JSON
```

失败示例，将 `is_error` 设为 `true`，错误原因写入字符串 `output`：

<a id="code-block-2"></a>

```bash
curl -sS -X POST "$AGENTSTUDIO_URL/sessions/sesn_01K8ZQX3/events" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "input": [{
      "role": "tool",
      "type": "function_call_output",
      "is_error": true,
      "content": [{
        "type": "data",
        "data": {
          "call_id": "call_order_1",
          "output": "当前调用者无权查看订单 A123。"
        }
      }]
    }]
  }'
```

<a id="响应示例"></a>

<a id="h-ep-resp"></a>

## 响应示例

`200 OK` 返回写入成功的事件回显与请求 ID：

<a id="code-block-3"></a>

```json
{
  "data": [
    {
      "object": "message",
      "id": "msg_8f2a1c...",
      "created_at": "2025-10-24T08:15:30.123Z",
      "role": "user",
      "type": "message",
      "status": "completed",
      "content": [{"type": "text", "text": "..."}],
      "metadata": {"source": "sales-report", "trace_id": "1234"}
    }
  ],
  "request_id": "req_01K8ZQX..."
}
```

> **说明**
>
> 200 仅表示事件入队成功，
>
> **不代表** agent 已开始处理或裁决已生效——尤其对 `tool_approval_response`，事件被受理不等于审批已裁决生效。实际处理结果需通过 SSE 事件流或后续 GET `/events` 观察。
