---
source_url: https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-delete
---

# 删除 Automation

删除计划并停止后续触发。

<a id="接口"></a>

## 接口

**DELETE** `/agents/automations/{automation_id}`

删除计划，停止后续触发。删除计划不会删除目标 Session，也不等于取消已经交付的 Agent 推理。

DELETE`/agents/automations/{automation_id}`

<a id="路径参数"></a>

## 路径参数

`automation_id`string必填

Automation ID

本接口没有请求体和 Query 参数。

<a id="请求示例"></a>

## 请求示例

<a id="code-block"></a>

```bash
curl -sS -X DELETE "$BASE_URL/agents/automations/auto_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "OpenAI-Beta: agents=v1"
```

<a id="响应字段字段"></a>

## 响应字段字段

`id`string可选

被删除的 Automation ID

`object`string可选

固定为 `agent.automation.deleted`

`deleted`boolean可选

成功时为 `true`

`id`string

被删除的 Automation ID

`object`string

固定为 `agent.automation.deleted`

`deleted`boolean

成功时为 `true`

<a id="响应示例"></a>

## 响应示例

<a id="code-block-2"></a>

```json
{
  "id": "auto_xxx",
  "object": "agent.automation.deleted",
  "deleted": true
}
```

删除后，计划及其 invocation 不再通过公开资源接口查询。

<a id="错误码"></a>

## 错误码

| HTTP 状态码 | 错误类型 / 错误码 | 说明 |
| --- | --- | --- |
| `404` | `not_found_error` / `not_found_error` | Automation 不存在或不可见 |
