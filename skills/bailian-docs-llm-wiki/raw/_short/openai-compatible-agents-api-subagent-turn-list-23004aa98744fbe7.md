---
source_url: https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-subagent-turn-list
---

# 列出 Subagent 的 Turn

分页查询指定子 Agent 的 Turn 列表，核对状态、时间边界和 Token 用量。

<a id="接口"></a>

<a id="h-oa-subagent-turn-list-endpoint"></a>

## 接口

返回指定子 Agent 的 Turn 列表。成功返回 `200`。查询不启动或恢复子 Agent，也不创建资源。

GET`/agents/sessions/{session_id}/subagents/{subagent_id}/turns`

<a id="路径参数"></a>

<a id="h-oa-subagent-turn-list-path"></a>

## 路径参数

`session_id`string必填

Session ID，例如 `sess_xxx`

`subagent_id`string必填

稳定的子 Agent ID，例如 `subagent_xxx`

路径上下级必须匹配。子 Agent 不属于该 Session 时不返回数据。

<a id="查询参数"></a>

<a id="h-oa-subagent-turn-list-query"></a>

## 查询参数

`limit`integer可选

每页数量，范围 1–100，默认 20

`order`string可选

排序方向，`asc` 或 `desc`，默认 `desc`

`after`string可选

上一页的 `last_id`；结果不包含游标项

`before` 会被忽略，不用于反向分页。使用 `order` 和 `after` 翻页。

<a id="请求示例"></a>

<a id="h-oa-subagent-turn-list-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl --get "$BASE_URL/agents/sessions/sess_xxx/subagents/subagent_xxx/turns" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  --data-urlencode "limit=20" \
  --data-urlencode "order=asc"
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
turns = client.beta.agents.sessions.subagents.turns.list(
    "subagent_xxx",
    session_id="sess_xxx",
    limit=20,
    order="asc",
)
for turn in turns.data:
    print(turn.id, turn.status)
```

<a id="响应字段"></a>

<a id="h-oa-subagent-turn-list-response"></a>

## 响应字段

列表信封： `usage` 包含 `input_tokens`、`input_tokens_details.cached_tokens`、`output_tokens`、`output_tokens_details.reasoning_tokens` 和 `total_tokens`。相关计数不齐时，整个 `usage` 为 `null`。

`object`string

列表对象类型，固定为 `list`

`data`array<Turn>

当页 Turn；空时为 `[]`

`first_id`string / null

当页首项 ID。空页为 `null`

`last_id`string / null

当页末项 ID。空页为 `null`。后续 `after` 使用该值

`started_at`integer / null

开始时间，Unix 秒；未到边界时为 `null`

`completed_at`integer / null

完成时间，Unix 秒；未到边界时为 `null`

<a id="响应示例"></a>

<a id="h-oa-subagent-turn-list-resp"></a>

## 响应示例

<a id="code-block"></a>

```json
{
  "object": "list",
  "data": [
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
  ],
  "first_id": "turn_xxx",
  "last_id": "turn_xxx",
  "has_more": false
}
```

<a id="code-block-2"></a>

```json
{
  "object": "list",
  "data": [],
  "first_id": null,
  "last_id": null,
  "has_more": false
}
```

<a id="错误码"></a>

<a id="h-oa-subagent-turn-list-errors"></a>

## 错误码

| HTTP 状态码 | 错误类型 / 错误码 | 解决方案 |
| --- | --- | --- |
| `400` | `invalid_request_error` / `invalid_request_error` | 按查询参数说明修正 `limit`、`order`；使用本集合上一页返回的 `last_id` 作为 `after` |
| `404` | `not_found_error` / `not_found_error` | 确认 Session、Subagent 存在且属于同一工作空间，并使用匹配的路径层级 |
| `502` | `server_error` / `agents_api_upstream_unavailable` | 稍后重试；持续失败时提交工单并提供响应头中的 `x-request-id` |
