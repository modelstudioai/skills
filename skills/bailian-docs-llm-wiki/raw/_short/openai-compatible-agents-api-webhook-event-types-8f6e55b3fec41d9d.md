---
source_url: https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-webhook-event-types
---

# 查询事件类型

返回当前支持订阅的 Webhook 事件类型。

<a id="接口"></a>

<a id="h-oa-webhook-event-types-api"></a>

## 接口

成功返回 `200`。

API Key 的获取方式见[认证](../application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-authentication.md)。

GET`/webhook_event_types`

<a id="响应字段"></a>

<a id="h-oa-webhook-event-types-response"></a>

## 响应字段

`object`string

固定为 `list`

`data`array<string>

支持的事件类型列表

> **说明**
>
> 不需要请求体，也不使用分页参数。

<a id="请求示例"></a>

<a id="h-oa-webhook-event-types-example"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -sS "https://{workspace_id}.cn-beijing.maas.aliyuncs.com/compatible-api/v1/webhook_event_types" \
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

types = client.webhooks.event_types.list()
print(types.data)
```

<a id="响应示例"></a>

<a id="h-oa-webhook-event-types-response-example"></a>

## 响应示例

<a id="code-block"></a>

```json
{
  "object": "list",
  "data": [
    "agent.session.created",
    "agent.session.action_required",
    "agent.session.in_progress",
    "agent.session.idle",
    "agent.session.failed",
    "agent.environment.ready",
    "agent.environment.failed",
    "agent.environment.suspended",
    "agent.environment.expired"
  ]
}
```
