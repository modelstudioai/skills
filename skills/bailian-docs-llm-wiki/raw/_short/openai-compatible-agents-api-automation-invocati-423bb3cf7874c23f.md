---
source_url: https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-invocation-create
---

# 手动创建 Invocation

为指定计划立即创建一次交付记录。

<a id="接口"></a>

## 接口

**POST** `/agents/automations/{automation_id}/invocations`

为指定计划创建一次独立交付记录，不改变原计划，不消费 once 的定时触发机会；暂停期间也可以调用。每次请求都会产生新的 invocation，不提供自动去重。

POST`/agents/automations/{automation_id}/invocations`

<a id="路径参数"></a>

## 路径参数

`automation_id`string必填

Automation ID

本接口没有请求体和 Query 参数。

<a id="请求示例"></a>

## 请求示例

<a id="code-block"></a>

```bash
curl -sS -X POST "$BASE_URL/agents/automations/auto_xxx/invocations" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "OpenAI-Beta: agents=v1"
```

<a id="响应字段"></a>

## 响应字段

返回 Invocation 对象。字段说明见 [Automations](../application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-automation.md#h-oa-automation-invocation-object)。

`id`string

Invocation ID，`ainv_` 前缀

`object`string

固定为 `agent.automation.invocation`

`automation_id`string

所属 Automation ID

`created_at`integer

创建时间，Unix 秒

`source`object

触发来源；手动为 `manual`，定时为 `automation`

`scheduled_at`integer / null

计划触发时间，Unix 秒；手动为 `null`

`session_id`string / null

目标或新建的 Session

`status`string

Invocation 状态：`queued`、`completed`、`failed` 或 `skipped`

`skip_reason`string / null

跳过原因

`error`object / null

交付错误，包含 `code` 和 `message`

<a id="响应示例"></a>

## 响应示例

<a id="code-block-2"></a>

```json
{
  "id": "ainv_xxx",
  "object": "agent.automation.invocation",
  "automation_id": "auto_xxx",
  "created_at": 1796000060,
  "source": {"type": "manual"},
  "scheduled_at": null,
  "session_id": "sess_xxx",
  "status": "completed",
  "skip_reason": null,
  "error": null
}
```

手动触发返回的 `status` 可能已经是 `completed` 或 `failed`，按返回对象和后续查询结果处理。

<a id="错误码"></a>

## 错误码

| HTTP 状态码 | 错误类型 / 错误码 | 说明 |
| --- | --- | --- |
| `404` | `not_found_error` / `not_found_error` | Automation 不存在或不可见 |
| `409` | `conflict_error` / `conflict_error` | 生命周期或并发冲突 |
