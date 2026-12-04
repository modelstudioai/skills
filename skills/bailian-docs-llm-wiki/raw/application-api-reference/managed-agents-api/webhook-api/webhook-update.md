---
source_url: https://help.aliyun.com/zh/model-studio/webhook-update
---

# 更新 Webhook

更新 Webhook 的描述、回调地址或订阅事件。字段缺省表示保持不变。

<a id="前提"></a>

<a id="h-update-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../managed-agents-api-overview.md)。

<a id="接口"></a>

<a id="h-update-endpoint"></a>

## 接口

PUT`/webhook_endpoints/{id}`

<a id="路径参数"></a>

<a id="h-update-path"></a>

## 路径参数

`id`string必填

Webhook ID，格式 wep\_<ULID>

<a id="请求体"></a>

<a id="h-update-req"></a>

## 请求体

`description`string | null可选

最长 256 个字符；null 或空字符串表示清空，字段缺省表示保持不变

`url`string可选

新回调地址；传入时重新校验，私网、回环、链路本地和保留地址会被拒绝

`events`array<string>可选

使用具名事件类型替换整个订阅列表；字段缺省表示保持不变

<a id="请求示例"></a>

<a id="h-update-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X PUT "$AGENTSTUDIO_URL/webhook_endpoints/wep_01JXX7YQGPRPV1BZXA35QE7WDP" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "description": "生产环境 Agent 与 Session 事件",
    "url": "https://example.com/managedagent/webhooks-v2",
    "events": [
      "agent.updated",
      "session.status_idled"
    ]
  }'
```

<a id="响应字段"></a>

<a id="h-update-dto"></a>

## 响应字段

`id`string

资源 ID

`description`string | null

用途描述

`url`string

Webhook 回调地址

`events`array<string>

订阅的事件类型列表

`status`string

资源状态

`disabled_reason`string | null

禁用原因

`consecutive_fail`integer

返回更新完成时的当前值

`last_success_at`string | null

返回更新完成时的当前值

`last_failure_at`string | null

返回更新完成时的当前值

`created_at`string

创建时间，ISO 8601

`updated_at`string

最近更新时间，ISO 8601

`request_id`string

本次请求的唯一标识，排查问题时附带

<a id="响应示例"></a>

<a id="h-update-resp"></a>

## 响应示例

<a id="code-block"></a>

```json
{
  "id": "wep_01JXX7YQGPRPV1BZXA35QE7WDP",
  "description": "生产环境 Agent 与 Session 事件",
  "url": "https://example.com/managedagent/webhooks-v2",
  "events": [
    "agent.updated",
    "session.status_idled"
  ],
  "status": "ACTIVE",
  "disabled_reason": null,
  "consecutive_fail": 2,
  "last_success_at": "2026-08-06T10:05:00Z",
  "last_failure_at": "2026-08-06T10:10:00Z",
  "created_at": "2026-08-06T10:00:00Z",
  "updated_at": "2026-08-06T10:15:00Z",
  "request_id": "8e1d16e4"
}
```

<a id="错误码"></a>

<a id="h-update-err"></a>

## 错误码

| 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | `11800016` | invalid webhook request |
| 404 | `11800001` | webhook not found |
