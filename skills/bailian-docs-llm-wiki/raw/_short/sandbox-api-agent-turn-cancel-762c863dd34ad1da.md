---
source_url: https://help.aliyun.com/zh/model-studio/sandbox-api-agent-turn-cancel
---

# 取消 Turn

请求取消指定 Turn 并返回当前快照，最终状态以查询结果为准。

<a id="前提"></a>

<a id="h-sbxapi-agent-turn-cancel-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../application-api-reference/sandbox-api/sandbox-api-overview.md)。

<a id="接口"></a>

<a id="h-sbxapi-agent-turn-cancel-endpoint"></a>

## 接口

POST`/turns/{turnId}/cancel`

请求取消指定轮次并返回当前快照。取消请求是异步操作：`CANCEL_REQUESTED` 表示取消处理中，不等于已取消，最终状态以查询 Turn 的结果为准。SDK 用 `turn.cancel()` 请求取消并返回当前快照。

<a id="路径参数"></a>

<a id="h-sbxapi-agent-turn-cancel-path"></a>

## 路径参数

`turnId`string必填

目标对话轮次 ID；无业务请求 Body。

<a id="响应字段"></a>

<a id="h-sbxapi-agent-turn-cancel-resp"></a>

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

<a id="h-sbxapi-agent-turn-cancel-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X POST "$BASE_URL/turns/ar_example/cancel" \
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
TurnResult result = turn.cancel();
System.out.println(result.status());

TurnResult finalResult = turn.awaitResult(Duration.ofMinutes(3));
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
turn = client.agents.turn("ar_example")
result = turn.cancel()
print(result.status)

final_result = turn.wait(timeout=180)
```

客户端初始化见 [SDK](../application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-dashscope-sdk.md)。

其中 `BASE_URL` 为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/agent-runtime`，`BAILIAN_API_KEY` 为阿里云百炼 API Key。

<a id="响应示例"></a>

<a id="h-sbxapi-agent-turn-cancel-resp-eg"></a>

## 响应示例

HTTP 202 表示取消尚未确认：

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
    "status": "CANCEL_REQUESTED",
    "output": [
      {
        "type": "text",
        "text": "已接收的部分文本"
      }
    ],
    "output_status": "partial"
  }
}
```

已确认取消时返回 `status:"CANCELLED"`、`output_status:"partial"`、`stop_reason:"cancelled"` 和 `events_end_seq`。若轮次先完成，也可能返回 `SUCCEEDED` 等其他终态。

> **说明**
>
> HTTP 对 `SUCCEEDED`、`CANCELLED`、`FAILED`、`UNKNOWN` 终态返回 200，其余状态返回 202，两种状态使用同一响应结构。`cancel()` 返回当前快照，不会把 `CANCEL_REQUESTED` 当作已取消，需再次[查询 Turn 详情与结果](../application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-session-turn/sandbox-api-agent-turn-get.md)确认终态。

错误码见 [Harness Sandbox API 错误码](../application-api-reference/sandbox-api/sandbox-api-errors.md)。
