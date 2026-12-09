---
source_url: https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-list
---

# 列出 Automations

分页列出当前工作空间的计划，可按目标 Session 筛选。

<a id="接口"></a>

## 接口

**GET** `/agents/automations`

成功返回 `200` 和列表信封。列表按 `after` 游标分页，不使用 `page` 或 `next_page`。

GET`/agents/automations`

<a id="查询参数"></a>

## 查询参数

`limit`integer可选

每页数量，默认 20，范围 1–100

`order`string可选

排序方向，`asc` 或 `desc`，默认 `desc`

`after`string可选

上一页最后一条资源 ID；不包含游标项

`session_id`string可选

筛选 `existing_session` 目标，也包括 Agent 创建的计划

`after` 必须指向当前可见集合中的有效资源；失效游标可能返回 `404`。

<a id="请求示例"></a>

## 请求示例

<a id="code-block"></a>

```bash
curl -sS "$BASE_URL/agents/automations?limit=20&order=desc" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "OpenAI-Beta: agents=v1"
```

按 Session 筛选：

<a id="code-block-2"></a>

```bash
curl -sS "$BASE_URL/agents/automations?session_id=sess_xxx&limit=20&order=desc" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "OpenAI-Beta: agents=v1"
```

`has_more` 为 `true` 时，将上一页的 `last_id` 作为 `after`，沿用相同的 `session_id` 和 `order`。

<a id="响应字段"></a>

## 响应字段

`object`string可选

固定为 `list`

`data`array可选

Automation 对象列表

`first_id`string / null可选

当页首条资源 ID，空页为 `null`

`last_id`string / null可选

当页末条资源 ID，空页为 `null`

`has_more`boolean可选

是否还有下一页

Automation 对象字段见 [Automations](../application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-automation.md#h-oa-automation-object)。

<a id="响应示例"></a>

## 响应示例

<a id="code-block-3"></a>

```json
{
  "object": "list",
  "data": [
    {
      "id": "auto_xxx",
      "object": "agent.automation",
      "type": "periodic",
      "created_at": 1796000000,
      "name": "每日项目进展",
      "expression": "0 9 * * *",
      "timezone": "Asia/Shanghai",
      "target": {
        "type": "existing_session",
        "session_id": "sess_xxx",
        "instructions": "汇总项目进展。"
      },
      "metadata": {},
      "created_by": {"type": "developer"},
      "pause_reason": null,
      "status": "active"
    }
  ],
  "first_id": "auto_xxx",
  "last_id": "auto_xxx",
  "has_more": false
}
```

<a id="错误码"></a>

## 错误码

| HTTP 状态码 | 错误类型 / 错误码 | 说明 |
| --- | --- | --- |
| `400` | `invalid_request_error` / `invalid_request_error` | `limit`、`order` 或 `session_id` 不合法 |
| `404` | `not_found_error` / `not_found_error` | `after` 游标不存在或不可见 |
