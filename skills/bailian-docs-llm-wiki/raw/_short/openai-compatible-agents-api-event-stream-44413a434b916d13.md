---
source_url: https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-event-stream
---

# 订阅 Event stream

通过 Server-Sent Events 订阅 Session 的实时事件流，接收 Turn、Item、文本增量和状态变更。

<a id="接口"></a>

<a id="h-oa-event-stream-endpoint"></a>

## 接口

成功返回 `200 text/event-stream`。订阅不创建 Turn，也不启动模型。

推荐先建立 SSE 连接并确认就绪，再 `POST` 事件。

GET`/agents/sessions/{session_id}/events`

<a id="路径参数"></a>

<a id="h-oa-event-stream-params"></a>

## 路径参数

`session_id`string必填

Session ID，例如 `sess_xxx`

<a id="查询参数"></a>

<a id="h-oa-event-stream-params-query"></a>

## 查询参数

`Accept`string必填

请求头，固定为 `text/event-stream`

`OpenAI-Beta`string必填

兼容客户端可以发送 `agents=v1`

<a id="请求示例"></a>

<a id="h-oa-event-stream-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -N "$BASE_URL/agents/sessions/sess_xxx/events" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "OpenAI-Beta: agents=v1" \
  -H "Accept: text/event-stream"
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
with client.beta.agents.sessions.events.stream("sess_xxx") as stream:
    for event in stream:
        print(event.type)
```

<a id="响应字段"></a>

<a id="h-oa-event-stream-response"></a>

## 响应字段

连接建立后先收到注释行 `: connected`，它不是 JSON 事件。

`type`string

事件类型

`event_id`string

事件身份

`session_id`string

Session 身份

`turn_id`string / null

涉及 Turn 时存在

每个事件包含公共字段：

<a id="响应示例"></a>

<a id="h-oa-event-stream-resp"></a>

## 响应示例

<a id="code-block"></a>

```text
: connected

data: {"type":"agent.session.turn.output_text.delta","event_id":"evt_xxx","session_id":"sess_xxx","turn_id":"turn_xxx","item_id":"msg_xxx","output_index":0,"content_index":0,"delta":"你好"}
```

<a id="常用事件"></a>

<a id="h-oa-event-stream-events"></a>

## 常用事件

事件按所属对象分组，展开查看事件名称和负载。

<a id="accordion-session-事件"></a>

Session 事件

| 事件 | 含义 |
| --- | --- |
| `agent.session.created` | Session 创建，`session` 为完整快照 |
| `agent.session.in_progress` | Session 进入执行中 |
| `agent.session.idle` | Session 回到空闲 |
| `agent.session.failed` | Session 失败 |
| `agent.session.requires_action` | Session 需要客户端处理，`session` 为完整快照 |

事件携带 `session` 完整快照。

<a id="accordion-环境事件"></a>

环境事件

| 事件 | 含义 |
| --- | --- |
| `agent.session.environment.ready` / `failed` | 环境状态变化，`environment` 为安全状态摘要 |
| `agent.session.environment.reset` | 托管沙箱已被替换，payload 包含稳定的 `environment_id` 和递增的 `reset_count`；旧沙箱中的文件改动和进程不会保留 |

事件携带 `environment` 安全状态摘要；reset 事件包含 `environment_id` 和 `reset_count`。

<a id="accordion-turn-事件"></a>

Turn 事件

| 事件 | 含义 |
| --- | --- |
| `agent.session.turn.created` | Turn 创建，`turn.status` 可为 `queued` |
| `agent.session.turn.in_progress` | Turn 执行中 |
| `agent.session.turn.completed` | Turn 完成 |
| `agent.session.turn.failed` | Turn 失败 |
| `agent.session.turn.cancelled` | Turn 已取消 |

事件携带 `turn` 完整公开对象；`turn.created` 中 `turn.status` 可为 `queued`，queued 为持久状态，可通过 Turns 列表和详情读取，开始执行后变为 `in_progress`；`turn.completed` 可能包含 `usage`。

<a id="accordion-subagent-事件"></a>

Subagent 事件

| 事件 | 含义 |
| --- | --- |
| `agent.session.subagent.created` | 子 Agent 创建 |
| `agent.session.subagent.active` | 子 Agent 恢复为活动状态 |
| `agent.session.subagent.closed` | 子 Agent 关闭 |

事件携带 `subagent` 公开对象。子 Agent 关闭后可恢复同一子 Agent；恢复完成后发送 `agent.session.subagent.active`。

<a id="accordion-item-事件"></a>

Item 事件

| 事件 | 含义 |
| --- | --- |
| `agent.session.turn.item.added` | Item 加入 |
| `agent.session.turn.item.done` | Item 完成 |

事件携带 `item` 和 `output_index`；`item.added` 可能是进行中状态，`item.done` 是完成状态。

<a id="accordion-内容片段事件"></a>

内容片段事件

| 事件 | 含义 |
| --- | --- |
| `agent.session.turn.content_part.added` | 内容片段开始 |
| `agent.session.turn.content_part.done` | 内容片段完成 |

事件携带 `item_id`、`output_index`、`content_index` 和 `part`。

<a id="accordion-文本事件"></a>

文本事件

| 事件 | 含义 |
| --- | --- |
| `agent.session.turn.output_text.delta` | 输出文本增量 |
| `agent.session.turn.output_text.done` | 输出文本完成 |

增量事件携带 `delta`；完成事件携带完整 `text`。

<a id="accordion-推理摘要事件"></a>

推理摘要事件

| 事件 | 含义 |
| --- | --- |
| `agent.session.turn.reasoning_summary_part.added` / `done` | 推理摘要片段开始或完成 |
| `agent.session.turn.reasoning_summary_text.delta` | 推理摘要增量 |
| `agent.session.turn.reasoning_summary_text.done` | 推理摘要完成 |

事件携带 `summary_index`；`part` 为摘要片段。

<a id="断线重连"></a>

<a id="h-oa-event-stream-reconnect"></a>

## 断线重连

SSE 不重放断线期间的增量。连接中断后，重新获取 Session、Turns 和 Items 补齐已持久化结果；不要依赖 `Last-Event-ID` 恢复。GET 订阅不会因 Session idle 或单个 Turn 终态自动结束。`[DONE]` 不是成功判据。

<a id="错误码"></a>

<a id="h-oa-event-stream-errors"></a>

## 错误码

| HTTP 状态码 | 错误类型 / 错误码 | 解决方案 |
| --- | --- | --- |
| `404` | `not_found_error` / `not_found_error` | 使用当前工作空间中存在且未删除的 Session ID |
| `502` | `server_error` / `agents_api_upstream_unavailable` | 重新建立 SSE 连接；持续失败时提交工单并提供 `x-request-id` |

连接中断时 HTTP 流直接结束，重新订阅不会补发离线期间的事件。
