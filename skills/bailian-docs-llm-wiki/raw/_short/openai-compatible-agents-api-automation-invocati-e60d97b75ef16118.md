---
source_url: https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-invocation-list
---

# 列出 Invocations

分页列出指定 Automation 的交付记录。

<a id="接口"></a>

## 接口

**GET** `/agents/automations/{automation_id}/invocations`

列出指定计划已经创建的交付记录，不枚举未来的计划时间。

GET`/agents/automations/{automation_id}/invocations`

<a id="路径参数"></a>

## 路径参数

`automation_id`string必填

Automation ID

<a id="查询参数"></a>

## 查询参数

`limit`integer可选

每页数量，默认 20，范围 1–100

`order`string可选

排序方向，`asc` 或 `desc`，默认 `desc`

`after`string可选

上一页最后一条资源 ID；不包含游标项

只支持上述三个查询参数。翻页时沿用相同的 `automation_id` 和 `order`，将上一页的 `last_id`（`ainv_` 开头）作为 `after`。

<a id="请求示例"></a>

## 请求示例

<a id="code-block"></a>

```bash
curl -sS "$BASE_URL/agents/automations/auto_xxx/invocations?limit=20&order=desc" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "OpenAI-Beta: agents=v1"
```

<a id="响应字段"></a>

## 响应字段

`object`string可选

固定为 `list`

`data`array可选

Invocation 对象列表

`first_id`string / null可选

当页首条资源 ID

`last_id`string / null可选

当页末条资源 ID

`has_more`boolean可选

是否还有下一页

Invocation 对象字段见 [Automations](../application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-automation.md#h-oa-automation-invocation-object)。

<a id="响应示例"></a>

## 响应示例

<a id="code-block-2"></a>

```json
{
  "object": "list",
  "data": [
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
  ],
  "first_id": "ainv_xxx",
  "last_id": "ainv_xxx",
  "has_more": false
}
```

<a id="错误码"></a>

## 错误码

| HTTP 状态码 | 错误类型 / 错误码 | 说明 |
| --- | --- | --- |
| `400` | `invalid_request_error` / `invalid_request_error` | 查询参数不合法 |
| `404` | `not_found_error` / `not_found_error` | Automation 或游标不存在、不可见 |
