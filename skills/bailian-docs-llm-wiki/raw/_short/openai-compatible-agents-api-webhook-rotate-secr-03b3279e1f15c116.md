---
source_url: https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-webhook-rotate-secret
---

# 轮换签名密钥

为 Webhook 端点生成新的签名密钥，可选择保留旧密钥 24 小时。

<a id="接口"></a>

<a id="h-oa-webhook-rotate-api"></a>

## 接口

成功返回 `200`。

`$WEBHOOK_ENDPOINT_ID` 为端点 ID，请替换为实际值。API Key 的获取方式见[认证](../application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-authentication.md)。

POST`/webhook_endpoints/{webhook_endpoint_id}/rotate_secret`

<a id="路径参数"></a>

<a id="h-oa-webhook-rotate-path"></a>

## 路径参数

`webhook_endpoint_id`string必填

端点 ID

<a id="请求体"></a>

<a id="h-oa-webhook-rotate-body"></a>

## 请求体

`keep_old_secret_active_for_24_hours`boolean可选

默认 `false`；是否将轮换前的密钥保留为 24 小时内有效的旧密钥。省略请求体、空对象或 `false` 会立即作废旧密钥。每个端点最多保留一把当前密钥和一把有效旧密钥；连续轮换会替换旧密钥

<a id="响应字段"></a>

<a id="h-oa-webhook-rotate-response"></a>

## 响应字段

返回端点对象和新的 `signing_secret`。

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

`signing_secret`string

新的完整验签密钥；仅在轮换成功时返回。`webhook-signature` 可能包含两个签名，用新密钥验证新通知；不要将多把密钥拼成一个字符串

<a id="请求示例"></a>

<a id="h-oa-webhook-rotate-example"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -sS -X POST "https://{workspace_id}.cn-beijing.maas.aliyuncs.com/compatible-api/v1/webhook_endpoints/$WEBHOOK_ENDPOINT_ID/rotate_secret" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"keep_old_secret_active_for_24_hours": true}'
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

endpoint = client.webhooks.rotate_secret(
    os.environ["WEBHOOK_ENDPOINT_ID"],
    keep_old_secret_active_for_24_hours=True,
)
print(endpoint.signing_secret)
```

<a id="响应示例"></a>

<a id="h-oa-webhook-rotate-response-example"></a>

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
  "updated_at": 1796180600,
  "signing_secret_hint": "whsec_...New=",
  "signing_secret": "whsec_demo_signing_secretNew="
}
```

<a id="错误"></a>

<a id="h-oa-webhook-rotate-errors"></a>

## 错误

| HTTP 状态 | 错误类型 / 错误码 | 说明 |
| --- | --- | --- |
| `400` | `invalid_request_error` / `invalid_type` | `keep_old_secret_active_for_24_hours` 不是布尔值 |
| `404` | `invalid_request_error` | 端点不存在或属于其他工作空间 |
