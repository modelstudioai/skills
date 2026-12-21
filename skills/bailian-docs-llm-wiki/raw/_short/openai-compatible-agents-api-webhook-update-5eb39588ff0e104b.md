---
source_url: https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-webhook-update
---

# 更新 Webhook

更新 Webhook 端点的名称、回调地址或订阅事件。

<a id="接口"></a>

<a id="h-oa-webhook-update-api"></a>

## 接口

成功返回 `200`。

`$WEBHOOK_ENDPOINT_ID` 为端点 ID，请替换为实际值。API Key 的获取方式见[认证](../application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-authentication.md)。

POST`/webhook_endpoints/{webhook_endpoint_id}`

<a id="路径参数"></a>

<a id="h-oa-webhook-update-path"></a>

## 路径参数

`webhook_endpoint_id`string必填

端点 ID

<a id="请求体"></a>

<a id="h-oa-webhook-update-body"></a>

## 请求体

`name`string可选

端点名称，1～256 个字符

`url`string可选

接收通知的 HTTPS 地址，最长 2048 个字符，必须以小写 `https://` 开头；URL 变更对后续发送尝试生效

`event_types`array<string>可选

订阅的事件类型；提供时完整替换原数组，不是增量追加；订阅变更不影响已经建立的事件

> **说明**
>
> 省略字段保留原值；显式 `null` 返回 `400`。请求体可以为空对象 `{}`。暂停的端点执行任意合法更新后会清零连续失败次数并恢复通知，空更新同样有效；轮换和测试不会恢复暂停。
>
> 无实际配置变化时保留原对象和 `updated_at`。

<a id="响应字段"></a>

<a id="h-oa-webhook-update-response"></a>

## 响应字段

返回更新后的端点对象，不包含 `signing_secret`。

`id`string

端点 ID，格式 `whe_<ULID>`

`object`string

固定为 `webhook_endpoint`

`name`string

端点名称

`url`string

接收通知的 HTTPS 地址

`event_types`array<string>

订阅的事件类型

`created_at`integer

创建时间，Unix 秒

`updated_at`integer

最近一次配置或密钥变更时间，Unix 秒

`signing_secret_hint`string 或 null

密钥提示，格式为 `whsec_...` 加完整密钥最后四个字符

<a id="请求示例"></a>

<a id="h-oa-webhook-update-example"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -sS -X POST "https://{workspace_id}.cn-beijing.maas.aliyuncs.com/compatible-api/v1/webhook_endpoints/$WEBHOOK_ENDPOINT_ID" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "event_types": [
      "agent.session.created",
      "agent.session.idle"
    ]
  }'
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

endpoint = client.webhooks.update(
    os.environ["WEBHOOK_ENDPOINT_ID"],
    event_types=["agent.session.created", "agent.session.idle"],
)
print(endpoint.updated_at)
```

<a id="响应示例"></a>

<a id="h-oa-webhook-update-response-example"></a>

## 响应示例

<a id="code-block"></a>

```json
{
  "id": "whe_example",
  "object": "webhook_endpoint",
  "name": "Agent 事件通知",
  "url": "https://example.com/webhooks/agents",
  "event_types": ["agent.session.created", "agent.session.idle"],
  "created_at": 1796180400,
  "updated_at": 1796180500,
  "signing_secret_hint": "whsec_...Gts="
}
```

<a id="错误"></a>

<a id="h-oa-webhook-update-errors"></a>

## 错误

| HTTP 状态 | 错误类型 / 错误码 | 说明 |
| --- | --- | --- |
| `400` | `invalid_request_error` / `invalid_value` | 字段值不合法或事件类型不支持 |
| `400` | `invalid_request_error` / `invalid_type` | 显式传 `null` 或字段类型错误 |
| `400` | `invalid_request_error` / `unknown_parameter` | 请求体包含未知字段 |
| `404` | `invalid_request_error` | 端点不存在或属于其他工作空间 |
