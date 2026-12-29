---
source_url: https://help.aliyun.com/zh/model-studio/event-list
---

# 列出 Event

分页查询会话历史事件，返回结构同 SSE 帧的 data。支持时间窗口过滤与排序。

<a id="前提"></a>

<a id="h-el-prereq"></a>

## 前提

已创建会话，详见[创建 Session](../session-create.md)。`{session_id}` 形如 `sesn_xxx...`。

<a id="接口"></a>

<a id="h-el-endpoint"></a>

## 接口

GET`/sessions/{session_id}/events`

返回结构同 SSE 帧的 `data`。事件信封字段含义详见[订阅 Event SSE 事件流](event-sse-stream.md)中的**事件信封**一节。

<a id="路径参数"></a>

<a id="h-event-list-path"></a>

## 路径参数

`session_id`string必填

Session ID，格式 `sesn_<ULID>`

<a id="查询参数"></a>

<a id="h-el-q"></a>

## 查询参数

`types`string

按事件类型过滤，可重复传入。如 `?types=message&types=tool_approval_request`。用 `types=error` 补拉运行期错误。Advisor 调用产生的 `model_request_start` / `model_request_end` 仅持久化，可通过本接口查询，不通过 SSE 或 Webhook 推送

`order`string

排序方向：`asc`（升序） / `desc`（降序）

默认值：`asc`

`created_at[gt] / [gte] / [lt] / [lte]`string

按时间窗口过滤，ISO 8601；四个比较运算符可组合

`limit`int

每页数量，最大 100

默认值：`20`

`page`string

首次不传，后续传上一次响应的 `next_page`

<a id="响应字段"></a>

<a id="h-el-dto"></a>

## 响应字段

`data`array<object>

事件 Message 对象数组，按 `order` 排序

`data[].object`string

恒为 `message`

`data[].id`string

事件 ID，前缀 `msg_` 或 `out_`

`data[].created_at`string

事件时间戳，ISO 8601

`data[].sequence_number`integer / null

事件序号；当前实测为 `null`

`data[].thread_id`string

所属线程 ID，如 `thrd_xxx`

`data[].status`string

恒为 `completed`

`data[].role`string

`user` / `assistant` / `tool`

`data[].type`string

事件类型，取值同 SSE 服务端推送事件，详见[订阅 Event SSE 事件流](event-sse-stream.md)

`data[].content`array<object>

ContentBlock 数组，结构同发送侧

`data[].is_error`bool

仅工具输出事件（`tool_call_output` / `mcp_call_output` / `function_call_output`）出现，写在 Message 顶层：`true` 表示该次工具执行失败或被中断 / 拒绝；此时 `data` 仍为 ToolCallOutput、McpCallOutput 或 FunctionCallOutput，至少含 `call_id` 与 `output`

`data[].metadata`object

事件附加信息。发送事件时携带的自定义 `metadata` 会原样返回；不参与模型输入

`next_page`string / null

下一页游标；无更多数据时不返回或为 `null`

`request_id`string

本次请求的唯一标识

<a id="请求示例"></a>

<a id="h-el-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl "$AGENTSTUDIO_URL/sessions/sesn_xxx/events?order=asc&limit=100" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
for event in client.sessions.events.list(
    "sesn_xxx",
    limit=100,
    order="asc",
):
    print(event.type, event.created_at)
```

<a id="fig-code-group-java-tab"></a>

Java

<a id="code-code-group-java"></a>

```java
CursorPage<SessionEvent> events = client.sessions().events().list("sesn_xxx",
    SessionEventListParam.builder()
        .limit(100)
        .order("asc")
        .build());
for (SessionEvent ev : events.getData()) {
    System.out.println("[" + ev.getType() + "] " + ev.getCreatedAt());
}
```

<a id="响应示例"></a>

<a id="h-el-resp"></a>

## 响应示例

返回 `data`（事件 Message 对象数组，结构同 SSE 帧的 `data` 字段，详见[订阅 Event SSE 事件流](event-sse-stream.md)）、`next_page`（下一页游标，无更多数据时不返回或为 `null`）与 `request_id`。`type=error` 为独立分支：错误详情位于 Message 顶层的 `error` 对象（`error.code` / `error.message`），不在 `content[].data` 中。Message 对象字段如下：

<a id="code-block"></a>

```json
{
  "data": [
    {
      "object": "message",
      "status": "completed",
      "id": "sevt_xxx",
      "created_at": "2026-05-28T16:30:00.000Z",
      "sequence_number": null,
      "type": "session_status",
      "content": [
        {
          "type": "data",
          "data": {
            "session_status": "running"
          }
        }
      ]
    },
    {
      "object": "message",
      "status": "completed",
      "id": "sevt_yyy",
      "created_at": "2026-05-28T16:30:01.000Z",
      "sequence_number": null,
      "type": "message",
      "role": "user",
      "thread_id": "thrd_xxx",
      "content": [
        {
          "type": "text",
          "text": "hello"
        }
      ]
    }
  ],
  "next_page": "cursor_xxx",
  "request_id": "req_xxx"
}
```
