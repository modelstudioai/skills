---
source_url: https://help.aliyun.com/zh/model-studio/webhook-create
---

# 创建 Webhook

创建一个 Webhook endpoint，订阅具名事件并投递到指定回调地址。Signing Secret 只在本次响应返回，后续查询不再返回。每个 Workspace 最多创建 20 个 Webhook。

<a id="前提"></a>

<a id="h-create-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../managed-agents-api-overview.md)。

<a id="接口"></a>

<a id="h-create-endpoint"></a>

## 接口

POST`/webhook_endpoints`

<a id="请求体"></a>

<a id="h-create-req"></a>

## 请求体

`url`string必填

回调地址；允许 HTTP 或 HTTPS，端口不限，可用域名或公网 IP；私网、回环、链路本地和保留地址会被拒绝

`events`array<string>必填

可订阅的具名事件类型数组，不支持通配订阅

`description`string可选

描述，最长 256 个字符

<a id="请求示例"></a>

<a id="h-create-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X POST "$AGENTSTUDIO_URL/webhook_endpoints" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "description": "生产环境会话事件",
    "url": "https://example.com/managedagent/webhooks",
    "events": [
      "session.updated",
      "session.status_idled",
      "session.thread_terminated"
    ]
  }'
```

<a id="响应字段"></a>

<a id="h-create-dto"></a>

## 响应字段

`id`string

Webhook ID，格式 wep\_<ULID>

`description`string | null

描述

`url`string

回调地址

`events`array<string>

订阅的具名事件类型

`status`string

Webhook 状态

`disabled_reason`string | null

禁用原因，未禁用时为 null

`consecutive_fail`integer

当前连续失败数，新建时为 0

`last_success_at`string | null

最近成功投递时间，新建时为 null

`last_failure_at`string | null

最近失败投递时间，新建时为 null

`signing_secret`string

验签密钥，格式 whsec\_ 加标准 Base64 文本。仅在创建和重置成功响应返回

`created_at`string

创建时间，ISO 8601

`updated_at`string

最近更新时间，ISO 8601

`request_id`string

本次请求的唯一标识

<a id="响应示例"></a>

<a id="h-create-resp"></a>

## 响应示例

<a id="code-block"></a>

```json
{
  "id": "wep_01JXX7YQGPRPV1BZXA35QE7WDP",
  "description": "生产环境会话事件",
  "url": "https://example.com/managedagent/webhooks",
  "events": [
    "session.updated",
    "session.status_idled",
    "session.thread_terminated"
  ],
  "status": "ACTIVE",
  "disabled_reason": null,
  "consecutive_fail": 0,
  "last_success_at": null,
  "last_failure_at": null,
  "signing_secret": "whsec_xxx",
  "created_at": "2026-08-06T10:00:00Z",
  "updated_at": "2026-08-06T10:00:00Z",
  "request_id": "8e1d16e4"
}
```

<a id="错误码"></a>

<a id="h-create-err"></a>

## 错误码

| 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | `11800016` | invalid webhook request |
| 401 | `InvalidApiKey` | Invalid API-key provided. |
