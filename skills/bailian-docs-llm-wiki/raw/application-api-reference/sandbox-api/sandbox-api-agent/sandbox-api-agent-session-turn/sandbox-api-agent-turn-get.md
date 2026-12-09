---
source_url: https://help.aliyun.com/zh/model-studio/sandbox-api-agent-turn-get
---

# 查询 Turn 详情与结果

读取指定 Turn 的状态、已接收正文、停止原因和错误。

<a id="前提"></a>

<a id="h-sbxapi-agent-turn-get-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../../sandbox-api-overview.md)。

<a id="接口"></a>

<a id="h-sbxapi-agent-turn-get-endpoint"></a>

## 接口

GET`/turns/{turnId}`

读取单轮的状态、已接收正文、停止原因和错误。SDK 用 `agents().turn(turnId)` 构造句柄，`get()` 查询一次，`awaitResult(wait)` 轮询到终态。

<a id="路径参数"></a>

<a id="h-sbxapi-agent-turn-get-path"></a>

## 路径参数

`turnId`string必填

轮次 ID，来自轮次列表的 `turn_id` 或 `TurnHandle.id()`；所属实例须仍可用。

<a id="sdk-参数"></a>

<a id="h-sbxapi-agent-turn-get-sdk"></a>

## SDK 参数

`wait`duration调用 awaitResult 时必填

本地总等待预算，需大于 0。只控制 SDK 轮询，不作为远端执行期限发送。

<a id="响应字段"></a>

<a id="h-sbxapi-agent-turn-get-resp"></a>

## 响应字段

`request_id`string

本次请求的追踪 ID，响应头同时返回 `X-Request-Id`。

`data.turn_id`string

轮次 ID，始终返回。

`data.instance_id`string

所属托管 Agent ID，始终返回。

`data.session_id`string

所属会话 ID，始终返回。

`data.status`string

轮次状态：`ACCEPTED`、`RUNNING`、`CANCEL_REQUESTED`、`SUCCEEDED`、`CANCELLED`、`FAILED`、`UNKNOWN`。

`data.schema_version`integer

结果快照版本，正常为 `1`；仅返回元数据或 `UNKNOWN` 结果时可省略。

`data.sandbox_id`string

结果快照关联的 Sandbox ID，仅作结果元数据，不作为普通 Harness Sandbox API 的 `sandboxID`；仅返回元数据或 `UNKNOWN` 结果时可省略。

`data.output`array<object>

已接收正文，初始为一个空文本块；历史尚未建立且仅返回元数据时可省略。

`data.output[].type`string

内容块类型，当前为 `text`。

`data.output[].text`string

已接收文本或终态完整文本，可以为空。SDK `text()` 拼接 `type=text` 的文本块。

`data.output_status`string

非终态为 `partial`；仅返回 `ACCEPTED` 元数据时可省略。终态为 `complete`、`truncated`、`refused`、`partial` 或 `unknown`。

`data.stop_reason`string

已确认终态时出现，可能为 `end_turn`、`cancelled`、`max_tokens`、`max_turn_requests`、`refusal`、`native_error`、`not_dispatched`；非终态与 `UNKNOWN` 不保证返回。

`data.events_end_seq`long

终态且事件边界确定时出现，表示该 Turn 的结束事件序号；非终态省略。

`data.error`object

发生错误或结果未确认时出现；正常成功结果省略。

`data.error.code`string

业务错误码。

`data.error.message`string

错误说明。

<a id="请求示例"></a>

<a id="h-sbxapi-agent-turn-get-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X GET "$BASE_URL/turns/ar_example" \
  -H "Authorization: Bearer $BAILIAN_API_KEY"
```

<a id="fig-code-group-java-tab"></a>

Java

<a id="code-code-group-java"></a>

```java
import com.alibaba.dashscope.applications.agentstudio.sandbox.agent.TurnHandle;
import com.alibaba.dashscope.applications.agentstudio.sandbox.agent.TurnResult;
import java.time.Duration;

TurnHandle turn = client.agents().turn("ar_example");
TurnResult result = turn.get();
System.out.println(result.status() + " " + result.text());

TurnResult finalResult = turn.awaitResult(Duration.ofMinutes(3));
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
turn = client.agents.turn("ar_example")
result = turn.get()
print(result.status, result.text)

final_result = turn.wait(timeout=180)
```

客户端初始化见 [SDK](../../../../application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-dashscope-sdk.md)。

其中 `BASE_URL` 为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/agent-runtime`，`BAILIAN_API_KEY` 为阿里云百炼 API Key。

<a id="响应示例"></a>

<a id="h-sbxapi-agent-turn-get-resp-eg"></a>

## 响应示例

HTTP 200 返回单轮结果：

<a id="code-block"></a>

```json
{
  "request_id": "req_example",
  "data": {
    "schema_version": 1,
    "instance_id": "ai_example",
    "sandbox_id": "sandbox_example",
    "session_id": "as_example",
    "turn_id": "ar_example",
    "status": "SUCCEEDED",
    "output": [
      {
        "type": "text",
        "text": "OK"
      }
    ],
    "output_status": "complete",
    "stop_reason": "end_turn",
    "events_end_seq": 6
  }
}
```

> **说明**
>
> `RUNNING`、`CANCEL_REQUESTED` 等非终态返回已接收文本，`output_status` 为 `partial`，并省略 `stop_reason` 和 `events_end_seq`。`UNKNOWN` 表示结果未确认，返回已确认接收的正文、`output_status:"unknown"` 和 `error`，不表示模型执行失败，也不代表可以安全重发。

错误码见 [Harness Sandbox API 错误码](../../sandbox-api-errors.md)。
