---
source_url: https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-webhook-list
---

# 列出 Webhook

分页列出当前工作空间的 Webhook 端点。

<a id="接口"></a>

<a id="h-oa-webhook-list-api"></a>

## 接口

成功返回 `200`。

API Key 的获取方式见[认证](../application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-authentication.md)。

GET`/webhook_endpoints`

<a id="查询参数"></a>

<a id="h-oa-webhook-list-query"></a>

## 查询参数

`limit`integer可选

每页数量，默认 20，范围 1～100

`after`string可选

上一页最后一个端点 ID；首次不传

<a id="响应字段"></a>

<a id="h-oa-webhook-list-response"></a>

## 响应字段

`object`string

固定为 `list`

`data`array

端点对象列表，按创建时间从新到旧返回；字段见[创建 Webhook](openai-compatible-agents-api-webhook-create-62f05769719e7ab7.md#h-oa-webhook-create-response)，不包含 `signing_secret`

`first_id`string 或 null

当前页第一个端点 ID；空列表为 `null`

`last_id`string 或 null

当前页最后一个端点 ID；空列表为 `null`

`has_more`boolean

是否还有下一页；为 `true` 时，将 `last_id` 作为下一页的 `after`

<a id="请求示例"></a>

<a id="h-oa-webhook-list-example"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -sS "https://{workspace_id}.cn-beijing.maas.aliyuncs.com/compatible-api/v1/webhook_endpoints?limit=20" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    base_url="https://{workspace_id}.cn-beijing.maas.aliyuncs.com/compatible-api/v1",
)

page = client.webhooks.list(limit=20)
for endpoint in page.data:
    print(endpoint.id, endpoint.name)
```

<a id="响应示例"></a>

<a id="h-oa-webhook-list-response-example"></a>

## 响应示例

<a id="code-block"></a>

```json
{
  "object": "list",
  "data": [
    {
      "id": "whe_example",
      "object": "webhook_endpoint",
      "name": "Agent 事件通知",
      "url": "https://example.com/webhooks/agents",
      "event_types": ["agent.session.created", "agent.session.idle"],
      "created_at": 1796180400,
      "updated_at": 1796180400,
      "signing_secret_hint": "whsec_...Gts="
    }
  ],
  "first_id": "whe_example",
  "last_id": "whe_example",
  "has_more": false
}
```

<a id="错误"></a>

<a id="h-oa-webhook-list-errors"></a>

## 错误

| HTTP 状态 | 错误类型 / 错误码 | 说明 |
| --- | --- | --- |
| `400` | `invalid_request_error` / `integer_below_min_value` | `limit` 小于 1 |
| `400` | `invalid_request_error` / `integer_above_max_value` | `limit` 大于 100 |
| `400` | `invalid_request_error` / `invalid_type` | `limit` 不是整数 |
| `404` | `invalid_request_error` | `after` 游标无效、已删除或当前工作空间不可见 |
