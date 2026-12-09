---
source_url: https://help.aliyun.com/zh/model-studio/sandbox-api-agent-session-list
---

# 列举已有会话

分页列举指定托管 Agent 的会话，用于选择已有会话继续对话。

<a id="前提"></a>

<a id="h-sbxapi-agent-session-list-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../application-api-reference/sandbox-api/sandbox-api-overview.md)。

<a id="接口"></a>

<a id="h-sbxapi-agent-session-list-endpoint"></a>

## 接口

GET`/instances/{instanceId}/sessions`

分页查回指定托管 Agent 的会话，供选择旧会话继续对话。SDK 方法：`agent.listSessions(...)`、`agents().listSessions(...)`；`agents().session(sessionId)` 仅按 ID 构造 Handle，不发送 HTTP 请求。

<a id="路径参数"></a>

<a id="h-sbxapi-agent-session-list-path"></a>

## 路径参数

`instanceId`string必填

指定托管 Agent。查询列表不要求实例处于 `READY`，但续聊仍要求实例可用。

<a id="查询参数"></a>

<a id="h-sbxapi-agent-session-list-query"></a>

## 查询参数

`limit`integer可选

单页条数，范围 1-100，默认 50；一次只返回一页。

`cursor`string可选

上一页返回的 `next_cursor`，最多 256 个字符；省略表示首页。使用同一身份、同一资源集合及同一父资源返回的游标。

<a id="响应字段"></a>

<a id="h-sbxapi-agent-session-list-resp"></a>

## 响应字段

`request_id`string

本次请求的追踪 ID。

`data.items`array<object>

本页会话，空集合返回 `[]`；按资源登记顺序倒序返回。

`data.next_cursor`string

仅存在下一页时返回；最后一页省略。SDK `nextCursor()` 在无下一页时返回 `null`。

`data.items[].session_id`string

会话 ID。

`data.items[].instance_id`string

会话所属托管 Agent ID。

`data.items[].created_at`string

ISO 8601 资源登记时间。

<a id="请求示例"></a>

<a id="h-sbxapi-agent-session-list-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X GET "$BASE_URL/instances/ai_example/sessions?limit=50" \
  -H "Authorization: Bearer $BAILIAN_API_KEY"
```

<a id="fig-code-group-java-tab"></a>

Java

<a id="code-code-group-java"></a>

```java
import com.alibaba.dashscope.applications.agentstudio.sandbox.agent.AgentHandle;
import com.alibaba.dashscope.applications.agentstudio.sandbox.agent.AgentPage;
import com.alibaba.dashscope.applications.agentstudio.sandbox.agent.AgentSessionInfo;
import com.alibaba.dashscope.applications.agentstudio.sandbox.agent.SessionHandle;

AgentHandle agent = client.agents().connect("ai_example");
AgentPage<AgentSessionInfo> page = agent.listSessions(50, null);
SessionHandle session = client.agents().session(page.items().get(0).sessionId());
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
agent = client.agents.connect("ai_example")
page = agent.list_sessions(limit=50)
session = client.agents.session(page.items[0].session_id)
```

客户端初始化见 [SDK](../application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-dashscope-sdk.md)。

其中 `BASE_URL` 为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/agent-runtime`，`BAILIAN_API_KEY` 为阿里云百炼 API Key。

<a id="响应示例"></a>

<a id="h-sbxapi-agent-session-list-resp-eg"></a>

## 响应示例

HTTP 200 返回会话列表：

<a id="code-block"></a>

```json
{
  "request_id": "req_example",
  "data": {
    "items": [
      {
        "session_id": "as_example",
        "instance_id": "ai_example",
        "created_at": "2026-11-19T12:00:00Z"
      }
    ]
  }
}
```

> **说明**
>
> 示例为最后一页，没有 `next_cursor`。列表不包含 Prompt、正文或原生会话 ID。列表项未设置 `state`，SDK `AgentSessionInfo.state()` 可能为 `null`。`agents().session(sessionId)` 只构造 Handle，不发送 HTTP 请求。

错误码见 [Harness Sandbox API 错误码](../application-api-reference/sandbox-api/sandbox-api-errors.md)。
