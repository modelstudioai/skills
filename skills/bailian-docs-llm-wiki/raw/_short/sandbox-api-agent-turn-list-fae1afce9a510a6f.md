---
source_url: https://help.aliyun.com/zh/model-studio/sandbox-api-agent-turn-list
---

# 列举会话的 Turn

分页查询会话中的轮次元数据，返回 Turn ID、状态和创建时间。

<a id="前提"></a>

<a id="h-sbxapi-agent-turn-list-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../application-api-reference/sandbox-api/sandbox-api-overview.md)。

<a id="接口"></a>

<a id="h-sbxapi-agent-turn-list-endpoint"></a>

## 接口

GET`/sessions/{sessionId}/turns`

分页查询会话中的轮次元数据。列表只返回轮次 ID、状态和创建时间，正文与停止原因通过单轮详情读取。SDK 用 `session.listTurns([limit, cursor])` 查询，返回 `AgentPage<AgentTurnInfo>`。

<a id="路径参数"></a>

<a id="h-sbxapi-agent-turn-list-path"></a>

## 路径参数

`sessionId`string必填

目标托管会话 ID，按会话归属查询。

<a id="查询参数"></a>

<a id="h-sbxapi-agent-turn-list-query"></a>

## 查询参数

`limit`integer可选

每页返回的轮次数量，取值范围 1–100，默认 50。一次只返回一页。

`cursor`string可选

分页游标，最多 256 个字符。使用同一身份、同一资源集合及同一父资源返回的 `next_cursor`；省略时返回首页。

<a id="响应字段"></a>

<a id="h-sbxapi-agent-turn-list-resp"></a>

## 响应字段

`request_id`string

本次请求的追踪 ID，响应头同时返回 `X-Request-Id`。

`data.items`array<object>

本页轮次。空集合返回 `[]`，按创建时间倒序返回。

`data.items[].turn_id`string

轮次 ID，用于查询 Turn 详情。

`data.items[].session_id`string

所属托管会话 ID。

`data.items[].instance_id`string

所属托管 Agent ID。

`data.items[].status`string

轮次当前状态：`ACCEPTED`、`RUNNING`、`CANCEL_REQUESTED`、`SUCCEEDED`、`CANCELLED`、`FAILED`、`UNKNOWN`。

`data.items[].created_at`string

创建时间，ISO 8601 格式。

`data.items[].error`object

存在错误信息时出现。

`data.items[].error.code`string

业务错误码。

`data.items[].error.message`string

错误说明。

`data.next_cursor`string

下一页游标，仅存在下一页时出现；最后一页省略。SDK `nextCursor()` 在无下一页时返回 `null`。

<a id="请求示例"></a>

<a id="h-sbxapi-agent-turn-list-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X GET "$BASE_URL/sessions/as_example/turns?limit=1" \
  -H "Authorization: Bearer $BAILIAN_API_KEY"
```

<a id="fig-code-group-java-tab"></a>

Java

<a id="code-code-group-java"></a>

```java
import com.alibaba.dashscope.applications.agentstudio.sandbox.agent.AgentPage;
import com.alibaba.dashscope.applications.agentstudio.sandbox.agent.AgentTurnInfo;

AgentPage<AgentTurnInfo> page = client.agents()
        .session("as_example")
        .listTurns(1, null);
for (AgentTurnInfo turn : page.items()) {
    System.out.println(turn.turnId() + " " + turn.status());
}
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
page = client.agents.session("as_example").list_turns(limit=1)
for turn in page.items:
    print(turn.turn_id, turn.status)
```

客户端初始化见 [SDK](../application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-dashscope-sdk.md)。

其中 `BASE_URL` 为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/agent-runtime`，`BAILIAN_API_KEY` 为阿里云百炼 API Key。

<a id="响应示例"></a>

<a id="h-sbxapi-agent-turn-list-resp-eg"></a>

## 响应示例

HTTP 200 返回一页轮次元数据：

<a id="code-block"></a>

```json
{
  "request_id": "req_example",
  "data": {
    "items": [
      {
        "turn_id": "ar_example",
        "session_id": "as_example",
        "instance_id": "ai_example",
        "status": "SUCCEEDED",
        "created_at": "2026-11-19T12:01:00Z"
      }
    ]
  }
}
```

> **说明**
>
> 列表不返回 `input`、`output`、逐段事件、`schema_version`、`output_status` 或 `stop_reason`。轮次结果通过[查询 Turn 详情与结果](../application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-session-turn/sandbox-api-agent-turn-get.md)读取，逐段事件通过事件订阅读取。`error` 仅在存在错误信息时出现，不保证包含完整错误。

错误码见 [Harness Sandbox API 错误码](../application-api-reference/sandbox-api/sandbox-api-errors.md)。
