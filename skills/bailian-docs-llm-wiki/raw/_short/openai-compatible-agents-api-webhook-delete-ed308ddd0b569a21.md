---
source_url: https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-webhook-delete
---

# 删除 Webhook

删除指定的 Webhook 端点；删除后该地址可以复用。

<a id="接口"></a>

<a id="h-oa-webhook-delete-api"></a>

## 接口

成功返回 `200`。

`$WEBHOOK_ENDPOINT_ID` 为端点 ID，请替换为实际值。API Key 的获取方式见[认证](../application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-authentication.md)。

DELETE`/webhook_endpoints/{webhook_endpoint_id}`

<a id="路径参数"></a>

<a id="h-oa-webhook-delete-path"></a>

## 路径参数

`webhook_endpoint_id`string必填

端点 ID

<a id="响应字段"></a>

<a id="h-oa-webhook-delete-response"></a>

## 响应字段

`id`string

被删除的端点 ID

`object`string

固定为 `webhook_endpoint.deleted`

`deleted`boolean

固定为 `true`

<a id="请求示例"></a>

<a id="h-oa-webhook-delete-example"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -sS -X DELETE "https://{workspace_id}.cn-beijing.maas.aliyuncs.com/compatible-api/v1/webhook_endpoints/$WEBHOOK_ENDPOINT_ID" \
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

result = client.webhooks.delete(os.environ["WEBHOOK_ENDPOINT_ID"])
print(result.deleted)
```

<a id="响应示例"></a>

<a id="h-oa-webhook-delete-response-example"></a>

## 响应示例

<a id="code-block"></a>

```json
{
  "id": "whe_example",
  "object": "webhook_endpoint.deleted",
  "deleted": true
}
```

> **说明**
>
> 删除后，查询、更新、轮换、测试及重复删除返回 `404`。未发出的投递停止；已经发出的 HTTP 请求无法撤回。

<a id="错误"></a>

<a id="h-oa-webhook-delete-errors"></a>

## 错误

| HTTP 状态 | 错误类型 / 错误码 | 说明 |
| --- | --- | --- |
| `404` | `invalid_request_error` | 端点不存在、已删除或属于其他工作空间 |
