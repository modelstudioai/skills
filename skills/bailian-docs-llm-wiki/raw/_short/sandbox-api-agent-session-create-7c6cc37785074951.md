---
source_url: https://help.aliyun.com/zh/model-studio/sandbox-api-agent-session-create
---

# 新建独立会话

在指定托管 Agent 实例中新建一个独立上下文的会话，返回会话 ID 和实例 ID。

<a id="前提"></a>

<a id="h-sbxapi-agent-session-create-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../application-api-reference/sandbox-api/sandbox-api-overview.md)。

<a id="接口"></a>

<a id="h-sbxapi-agent-session-create-endpoint"></a>

## 接口

POST`/instances/{instanceId}/sessions`

在同一个托管 Agent 实例中创建独立上下文，不增加 Sandbox 实例。SDK 方法：`agent.newSession()`；`agent.defaultSession()` 只读取已有默认会话的 Handle。

<a id="路径参数"></a>

<a id="h-sbxapi-agent-session-create-path"></a>

## 路径参数

`instanceId`string必填

目标托管 Agent 实例 ID。实例须为 `READY`，且没有进行中或未确认的实例操作。

<a id="请求体"></a>

<a id="h-sbxapi-agent-session-create-req"></a>

## 请求体

请求体可省略或传空对象 `{}`，没有业务字段；传入额外键返回 422 `UNSUPPORTED_CAPABILITY`。

`Body`object可选

JSON 对象，默认为 `{}`。

<a id="响应字段"></a>

<a id="h-sbxapi-agent-session-create-resp"></a>

## 响应字段

`request_id`string

本次请求的追踪 ID。

`data.session_id`string

新建托管会话 ID。

`data.instance_id`string

所属托管 Agent ID，与路径中的实例一致。

<a id="请求示例"></a>

<a id="h-sbxapi-agent-session-create-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X POST "$BASE_URL/instances/ai_example/sessions" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{}'
```

<a id="fig-code-group-java-tab"></a>

Java

<a id="code-code-group-java"></a>

```java
import com.alibaba.dashscope.applications.agentstudio.sandbox.agent.AgentHandle;
import com.alibaba.dashscope.applications.agentstudio.sandbox.agent.SessionHandle;

AgentHandle agent = client.agents().connect("ai_example");
SessionHandle session = agent.newSession();
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
agent = client.agents.connect("ai_example")
session = agent.new_session()
```

客户端初始化见 [SDK](../application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-dashscope-sdk.md)。

其中 `BASE_URL` 为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/agent-runtime`，`BAILIAN_API_KEY` 为阿里云百炼 API Key。

<a id="响应示例"></a>

<a id="h-sbxapi-agent-session-create-resp-eg"></a>

## 响应示例

HTTP 201 返回新建会话：

<a id="code-block"></a>

```json
{
  "request_id": "req_example",
  "data": {
    "session_id": "as_example",
    "instance_id": "ai_example"
  }
}
```

> **说明**
>
> 新建会话与默认会话相互独立，切换会话不会重建 Sandbox。响应只包含 `session_id` 和 `instance_id`，不返回状态、创建时间或原生会话 ID。

错误码见 [Harness Sandbox API 错误码](../application-api-reference/sandbox-api/sandbox-api-errors.md)。
