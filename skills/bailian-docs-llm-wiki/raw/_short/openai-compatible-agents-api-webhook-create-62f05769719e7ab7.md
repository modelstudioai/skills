---
source_url: https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-webhook-create
---

# 创建 Webhook

创建一个 Webhook 端点并订阅事件；创建成功时返回签名密钥。

<a id="接口"></a>

<a id="h-oa-webhook-create-api"></a>

## 接口

成功返回 `200`。

POST`/webhook_endpoints`

<a id="请求体"></a>

<a id="h-oa-webhook-create-body"></a>

## 请求体

`name`string必填

端点名称，1～256 个字符

`url`string必填

接收通知的 HTTPS 地址，最长 2048 个字符，必须以小写 `https://` 开头。同一工作空间内未删除端点的 URL 不能重复；删除端点后可以复用该地址。保存成功只表示配置已建立，实际发送前仍会执行域名解析和安全校验。

`event_types`array<string>必填

订阅的事件类型，非空数组。支持 `agent.session.created`、`agent.session.action_required`、`agent.session.in_progress`、`agent.session.idle`、`agent.session.failed`、`agent.environment.ready`、`agent.environment.failed`、`agent.environment.suspended`、`agent.environment.expired`

<a id="响应字段"></a>

<a id="h-oa-webhook-create-response"></a>

## 响应字段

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

完整验签密钥；仅在创建或轮换密钥成功时返回，请立即保存，后续查询不返回完整密钥

<a id="请求示例"></a>

<a id="h-oa-webhook-create-example"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -sS -X POST "https://{workspace_id}.cn-beijing.maas.aliyuncs.com/compatible-api/v1/webhook_endpoints" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Agent 事件通知",
    "url": "https://example.com/webhooks/agents",
    "event_types": [
      "agent.session.created",
      "agent.session.action_required",
      "agent.session.idle",
      "agent.session.failed"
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

endpoint = client.webhooks.create(
    name="Agent 事件通知",
    url="https://example.com/webhooks/agents",
    event_types=[
        "agent.session.created",
        "agent.session.action_required",
        "agent.session.idle",
        "agent.session.failed",
    ],
)
print(endpoint.id, endpoint.signing_secret)
```

API Key 的获取方式见[认证](../application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-authentication.md)。

<a id="响应示例"></a>

<a id="h-oa-webhook-create-response-example"></a>

## 响应示例

<a id="code-block"></a>

```json
{
  "id": "whe_example",
  "object": "webhook_endpoint",
  "name": "Agent 事件通知",
  "url": "https://example.com/webhooks/agents",
  "event_types": [
    "agent.session.created",
    "agent.session.action_required",
    "agent.session.idle",
    "agent.session.failed"
  ],
  "created_at": 1796180400,
  "updated_at": 1796180400,
  "signing_secret_hint": "whsec_...Gts=",
  "signing_secret": "whsec_demo_signing_secretGts="
}
```

<a id="错误"></a>

<a id="h-oa-webhook-create-errors"></a>

## 错误

| HTTP 状态 | 错误类型 / 错误码 | 说明 |
| --- | --- | --- |
| `400` | `invalid_request_error` / `missing_required_parameter` | 缺少必填字段 |
| `400` | `invalid_request_error` / `invalid_value` | URL 不是 HTTPS 或事件类型不支持 |
| `400` | `invalid_request_error` / `null` | URL 在当前工作空间内重复；`code` 和 `param` 为 `null` |
| `400` | `invalid_request_error` / `unknown_parameter` | 请求体包含未知字段 |
| `401` | `authentication_error` | API Key 无效或缺少认证信息 |
| `503` | `server_error` | 依赖不可用，稍后重试 |
