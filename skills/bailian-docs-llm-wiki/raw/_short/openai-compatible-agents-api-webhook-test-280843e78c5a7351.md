---
source_url: https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-webhook-test
---

# 发送测试通知

向 Webhook 端点发送一条指定类型的测试通知。

<a id="接口"></a>

<a id="h-oa-webhook-test-api"></a>

## 接口

成功返回 `200`。

`$WEBHOOK_ENDPOINT_ID` 为端点 ID，请替换为实际值。API Key 的获取方式见[认证](../application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-authentication.md)。

POST`/webhook_endpoints/{webhook_endpoint_id}/test`

<a id="路径参数"></a>

<a id="h-oa-webhook-test-path"></a>

## 路径参数

`webhook_endpoint_id`string必填

端点 ID

<a id="请求体"></a>

<a id="h-oa-webhook-test-body"></a>

## 请求体

`event_type`string必填

要发送的事件类型，必须属于支持的事件类型

> **说明**
>
> 测试通知与端点订阅无关，不创建真实 Session 或 Environment，也不参与连续失败计数。

<a id="响应字段"></a>

<a id="h-oa-webhook-test-response"></a>

## 响应字段

`object`string

固定为 `webhook_endpoint.test`

`webhook_endpoint_id`string

端点 ID

`event_type`string

本次发送的事件类型

`status_code`integer

接收端返回的 HTTP 状态码。管理接口返回 `200` 表示测试请求完成，实际响应看该字段；例如接收端返回 `401` 时，管理接口仍返回 `200`，`status_code=401`。无法取得 HTTP 响应时返回 `500` 和 `server_error`

`success`boolean

固定为 `true`；表示测试请求已完成

<a id="请求示例"></a>

<a id="h-oa-webhook-test-example"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -sS -X POST "https://{workspace_id}.cn-beijing.maas.aliyuncs.com/compatible-api/v1/webhook_endpoints/$WEBHOOK_ENDPOINT_ID/test" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"event_type": "agent.session.created"}'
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

result = client.webhooks.test(
    os.environ["WEBHOOK_ENDPOINT_ID"],
    event_type="agent.session.created",
)
print(result.status_code, result.success)
```

<a id="响应示例"></a>

<a id="h-oa-webhook-test-response-example"></a>

## 响应示例

<a id="code-block"></a>

```json
{
  "object": "webhook_endpoint.test",
  "webhook_endpoint_id": "whe_example",
  "event_type": "agent.session.created",
  "status_code": 200,
  "success": true
}
```

<a id="错误"></a>

<a id="h-oa-webhook-test-errors"></a>

## 错误

| HTTP 状态 | 错误类型 / 错误码 | 说明 |
| --- | --- | --- |
| `400` | `invalid_request_error` / `missing_required_parameter` | 缺少 `event_type` |
| `400` | `invalid_request_error` / `invalid_value` | 事件类型不支持 |
| `500` | `server_error` | 无法取得目标 HTTP 响应 |
| `404` | `invalid_request_error` | 端点不存在或属于其他工作空间 |
