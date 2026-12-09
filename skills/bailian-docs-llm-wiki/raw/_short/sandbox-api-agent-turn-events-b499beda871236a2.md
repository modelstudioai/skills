---
source_url: https://help.aliyun.com/zh/model-studio/sandbox-api-agent-turn-events
---

# 订阅或续读 Turn 事件

通过 SSE 订阅托管 Agent 轮次的增量正文和状态事件，并按序号续读已接收的事件。

<a id="前提"></a>

<a id="h-sbxapi-agent-events-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../application-api-reference/sandbox-api/sandbox-api-overview.md)。目标轮次所属的托管 Agent 实例仍可用。

<a id="接口"></a>

<a id="h-sbxapi-agent-events-endpoint"></a>

## 接口

GET`/turns/{turnId}/events`

通过 SSE 接收指定轮次的增量正文和状态事件。`after_seq` 只重放序号大于游标的事件，用于断线续读。

SDK：Java 使用 `turn.subscribe(afterSequence, listener)`；Python 使用 `turn.subscribe(callback=..., after_sequence=...)`。`lastSequence()` / `last_sequence` 返回已交给回调的最后序号，`completion()` / `wait()` 用于等待事件流结束，`close()` 只断开订阅。

<a id="请求头"></a>

<a id="h-sbxapi-agent-events-headers"></a>

## 请求头

`Authorization`string必填

`Bearer <平台APIKey>`，使用当前工作空间的平台鉴权凭据。SDK 通过客户端 `apiKey(...)` 自动设置。

`Accept`string建议

建议设置为 `text/event-stream`。SDK 自动设置，响应为 SSE。

`Last-Event-ID`string可选

格式为 `<turn_id>:<sequence>`。sequence 为规范十进制正整数且须属于当前 Turn；与 `after_seq` 同时提供时两者须一致。

<a id="路径参数"></a>

<a id="h-sbxapi-agent-events-path"></a>

## 路径参数

`turnId`string必填

目标对话轮次 ID。所属托管 Agent 实例须仍可用。

<a id="查询参数"></a>

<a id="h-sbxapi-agent-events-query"></a>

## 查询参数

`after_seq`integer可选默认 0

非负整数。只重放序号大于该值的已接收事件。

<a id="sdk-参数"></a>

<a id="h-sbxapi-agent-events-sdk"></a>

## SDK 参数

`handler`Consumer<JsonNode>必填

接收每个业务事件的 JSON 对象，不接收外层 envelope；不能为 `null`。

`afterSequence`long可选默认 0

非负整数。SDK 通过 `after_seq` 查询参数发送；不会自动取消或重发 Turn。

<a id="事件字段"></a>

<a id="h-sbxapi-agent-events-resp"></a>

## 事件字段

`schema_version`integer

每个正常业务事件为 `1`。SSE data 不套 `request_id` / `data` envelope。

`instance_id`string

所属托管 Agent ID。

`session_id`string

所属托管会话 ID。

`turn_id`string

本次订阅的轮次 ID。

`sequence`integer

从 1 开始的连续递增序号。续读只发送大于游标的事件。

`event_id`string

格式为 `<turn_id>:<sequence>`，同时作为 SSE 的 `id:`。

`type`string

业务事件类型，同时作为 SSE 的 `event:`。

`timestamp`string

ISO 8601 事件时间。

`payload`object

事件负载，具体形态见下表。

| type | payload 形态 | 说明 |
| --- | --- | --- |
| `turn.accepted` | `{}` | 轮次已接受。 |
| `turn.started` | `{}` | 后台轮次开始；不保证首段正文已到达。 |
| `message.delta` | `{"message_id":"<turn_id>:assistant","delta":"增量文本"}` | `delta` 是本次增量文本。 |
| `message.completed` | `{"message_id":"<turn_id>:assistant","text":"最终完整文本"}` | `text` 是提交后的最终正文，不是再追加一段 delta。没有正文的失败或 UNKNOWN 不保证有此事件。 |
| `turn.completed` | `{"status":"SUCCEEDED","stop_reason":"…"}` | 已确认成功终态；完整结果另行[查询 Turn 详情与结果](../application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-session-turn/sandbox-api-agent-turn-get.md)。 |
| `turn.cancelled` | `{"status":"CANCELLED","stop_reason":"…"}` | 已确认取消终态。 |
| `turn.failed` | `{"status":"FAILED","stop_reason":"…"}` | 已确认失败终态；payload 不包含 `error`，错误详情另查 Turn。 |
| `turn.state_changed` | `{"status":"UNKNOWN","error":{"code":"…","message":"…"}}` | 结果未确认，保留已接收历史后结束本次事件流。 |

<a id="请求示例"></a>

<a id="h-sbxapi-agent-events-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -N "$BASE_URL/turns/ar_example/events?after_seq=2" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Accept: text/event-stream"
```

<a id="fig-code-group-java-tab"></a>

Java

<a id="code-code-group-java"></a>

```java
import com.alibaba.dashscope.applications.agentstudio.sandbox.agent.EventSubscription;
import com.alibaba.dashscope.applications.agentstudio.sandbox.agent.TurnHandle;

TurnHandle turn = client.agents().turn("ar_example");
try (EventSubscription subscription = turn.subscribe(2, event -> {
    if ("message.delta".equals(event.path("type").asText())) {
        System.out.print(event.path("payload").path("delta").asText());
    }
})) {
    subscription.completion().toCompletableFuture().join();
    long cursor = subscription.lastSequence();
}
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
from dashscope.applications.agentstudio.sandbox import SandboxClient

with SandboxClient(base_url=BASE_URL, api_key=API_KEY) as client:
    turn = client.agents.turn("ar_example")
    subscription = turn.subscribe(
        after_sequence=2,
        callback=lambda event: print(event["type"], event.get("payload", {})),
    )
    subscription.wait()
    cursor = subscription.last_sequence
    subscription.close()
```

客户端初始化见 [SDK](../application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-dashscope-sdk.md)。

`BASE_URL` 为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/agent-runtime`，`BAILIAN_API_KEY` 为阿里云百炼 API Key。

<a id="事件示例"></a>

<a id="h-sbxapi-agent-events-resp-eg"></a>

## 事件示例

HTTP 200 返回 `text/event-stream`：

<a id="code-block"></a>

```text
HTTP/1.1 200 OK
Content-Type: text/event-stream
X-Request-Id: req_example

: connected

id: ar_example:3
event: message.delta
data: {"schema_version":1,"instance_id":"ai_example","session_id":"as_example","turn_id":"ar_example","sequence":3,"event_id":"ar_example:3","type":"message.delta","timestamp":"2026-11-19T12:01:01Z","payload":{"message_id":"ar_example:assistant","delta":"你好"}}

id: ar_example:4
event: message.completed
data: {"schema_version":1,"instance_id":"ai_example","session_id":"as_example","turn_id":"ar_example","sequence":4,"event_id":"ar_example:4","type":"message.completed","timestamp":"2026-11-19T12:01:02Z","payload":{"message_id":"ar_example:assistant","text":"你好"}}

id: ar_example:5
event: turn.completed
data: {"schema_version":1,"instance_id":"ai_example","session_id":"as_example","turn_id":"ar_example","sequence":5,"event_id":"ar_example:5","type":"turn.completed","timestamp":"2026-11-19T12:01:03Z","payload":{"status":"SUCCEEDED","stop_reason":"end_turn"}}
```

> **说明**
>
> `turn.completed`、`turn.cancelled` 和 `turn.failed` 的 payload 只有 `status` 和 `stop_reason`，完整结果需另行[查询 Turn 详情与结果](../application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-session-turn/sandbox-api-agent-turn-get.md)。`message.completed.payload.text` 是最终正文，不能再次拼接到增量文本末尾；模型重试可能改变实时预览，最终正文以完成事件或 Turn 查询结果为准。关闭订阅不会取消已提交的 Turn，正常结束或主动关闭订阅也不能代替 Turn 结果查询。`: connected` 和 `: heartbeat` 是 SSE 注释，不是业务事件。收到 410 `EVENT_HISTORY_EXPIRED` 或 `TURN_HISTORY_UNAVAILABLE` 时，改用[查询 Turn 详情与结果](../application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-session-turn/sandbox-api-agent-turn-get.md)获取原轮次状态。

错误码见 [Harness Sandbox API 错误码](../application-api-reference/sandbox-api/sandbox-api-errors.md)。
