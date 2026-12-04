---
source_url: https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-subagent-get
---

# 获取 Subagent

获取单个子 Agent 的详情，查看父 Agent、公开指令和生命周期状态。

<a id="接口"></a>

<a id="h-oa-subagent-get-endpoint"></a>

## 接口

成功返回 `200`，响应体是单个 Subagent。查询不启动或恢复子 Agent，也不创建资源。

GET`/agents/sessions/{session_id}/subagents/{subagent_id}`

<a id="路径参数"></a>

<a id="h-oa-subagent-get-path"></a>

## 路径参数

`session_id`string必填

Session ID，例如 `sess_xxx`

`subagent_id`string必填

稳定的子 Agent ID，例如 `subagent_xxx`

路径上下级必须匹配。子 Agent 不属于该 Session，或跨工作空间时不会返回数据。

<a id="请求示例"></a>

<a id="h-oa-subagent-get-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl "$BASE_URL/agents/sessions/sess_xxx/subagents/subagent_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
subagent = client.beta.agents.sessions.subagents.retrieve(
    "subagent_xxx", session_id="sess_xxx"
)
print(subagent.status)
```

<a id="响应字段"></a>

<a id="h-oa-subagent-get-response"></a>

## 响应字段

`id`string

稳定的子 Agent ID

`object`string

Subagent 对象类型，固定为 `agent.session.subagent`

`session_id`string

所属 Session

`parent_agent_id`string

父 Agent

`name`string / null

展示名

`instructions`array / null

公开指令内容

`status`string

Subagent 状态：`active` 或 `closed`

`opened_at`integer

打开时间，Unix 秒

`closed_at`integer / null

关闭时间，Unix 秒；未关闭时为 `null`

`active` 可以空闲等待，不表示持续运行。`closed_at` 在未关闭时为 `null`。

<a id="响应示例"></a>

<a id="h-oa-subagent-get-resp"></a>

## 响应示例

<a id="code-block"></a>

```json
{
  "id": "subagent_xxx",
  "object": "agent.session.subagent",
  "session_id": "sess_xxx",
  "parent_agent_id": "agent_xxx",
  "name": "researcher",
  "instructions": null,
  "status": "active",
  "opened_at": 1794118835,
  "closed_at": null
}
```

<a id="错误码"></a>

<a id="h-oa-subagent-get-errors"></a>

## 错误码

| HTTP 状态码 | 错误类型 / 错误码 | 解决方案 |
| --- | --- | --- |
| `404` | `not_found_error` / `not_found_error` | 确认 Session、Subagent 存在且属于同一工作空间，并使用匹配的路径层级 |
| `502` | `server_error` / `agents_api_upstream_unavailable` | 稍后重试；持续失败时提交工单并提供响应头中的 `x-request-id` |
