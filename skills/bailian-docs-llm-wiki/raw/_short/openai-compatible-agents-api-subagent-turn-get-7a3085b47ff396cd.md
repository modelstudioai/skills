---
source_url: https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-subagent-turn-get
---

# 获取 Subagent 的 Turn

获取指定子 Agent 的单个 Turn，查看状态、时间边界、错误和 Token 用量。

<a id="接口"></a>

<a id="h-oa-subagent-turn-get-endpoint"></a>

## 接口

成功返回 `200`，响应体是单个 Turn。查询不启动或恢复子 Agent，也不创建资源。

GET`/agents/sessions/{session_id}/subagents/{subagent_id}/turns/{turn_id}`

<a id="路径参数"></a>

<a id="h-oa-subagent-turn-get-path"></a>

## 路径参数

`session_id`string必填

Session ID，例如 `sess_xxx`

`subagent_id`string必填

稳定的子 Agent ID，例如 `subagent_xxx`

`turn_id`string必填

公开 Turn ID，例如 `turn_xxx`

路径上下级必须匹配。Turn 不属于该子 Agent 或该 Session 时不返回数据。

<a id="请求示例"></a>

<a id="h-oa-subagent-turn-get-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl "$BASE_URL/agents/sessions/sess_xxx/subagents/subagent_xxx/turns/turn_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
turn = client.beta.agents.sessions.subagents.turns.retrieve(
    "turn_xxx",
    session_id="sess_xxx",
    subagent_id="subagent_xxx",
)
print(turn.status)
```

<a id="响应字段"></a>

<a id="h-oa-subagent-turn-get-response"></a>

## 响应字段

`usage` 包含 `input_tokens`、`input_tokens_details.cached_tokens`、`output_tokens`、`output_tokens_details.reasoning_tokens` 和 `total_tokens`。相关计数不齐时，整个 `usage` 为 `null`。

`id`string

公开 Turn ID

`object`string

Turn 对象类型，固定为 `agent.session.turn`

`session_id`string

所属 Session

`agent_id`string

执行 Agent

`subagent_id`string / null

子 Agent Turn 为对应子 Agent ID

`status`string

Turn 状态：`in_progress`、`waiting`、`completed`、`failed`、`cancelled`

`created_at`integer

创建时间，Unix 秒

`started_at`integer / null

开始时间

`completed_at`integer / null

完成时间

`error`object / null

Turn 级错误。

`code`string

错误码

`message`string

错误说明

`usage`object / null

Token 用量。

`input_tokens`integer

输入 Token 数

`input_tokens_details`object

输入 Token 明细。

`cached_tokens`integer

命中缓存的输入 Token 数

`output_tokens`integer

输出 Token 数

`output_tokens_details`object

输出 Token 明细。

`reasoning_tokens`integer

推理 Token 数

`total_tokens`integer

总 Token 数

`waiting` 不是成功终态。`completed`、`failed`、`cancelled` 才是终态。Turn 的 `status` 包含 `queued`、`in_progress`、`completed`、`failed`、`cancelled`；新建 Turn 在开始执行前为 `queued`，可通过 Turns 列表、Turn 详情和 SSE 读取。

<a id="响应示例"></a>

<a id="h-oa-subagent-turn-get-resp"></a>

## 响应示例

<a id="code-block"></a>

```json
{
  "id": "turn_xxx",
  "object": "agent.session.turn",
  "session_id": "sess_xxx",
  "agent_id": "agent_xxx",
  "subagent_id": "subagent_xxx",
  "status": "completed",
  "created_at": 1794118835,
  "started_at": 1794118836,
  "completed_at": 1794118840,
  "error": null,
  "usage": {
    "input_tokens": 512,
    "input_tokens_details": {"cached_tokens": 0},
    "output_tokens": 128,
    "output_tokens_details": {"reasoning_tokens": 32},
    "total_tokens": 640
  }
}
```

<a id="错误码"></a>

<a id="h-oa-subagent-turn-get-errors"></a>

## 错误码

| HTTP 状态码 | 错误类型 / 错误码 | 解决方案 |
| --- | --- | --- |
| `404` | `not_found_error` / `not_found_error` | 确认 Session、Subagent、Turn 存在且属于同一工作空间，并使用匹配的路径层级 |
| `502` | `server_error` / `agents_api_upstream_unavailable` | 稍后重试；持续失败时提交工单并提供响应头中的 `x-request-id` |
