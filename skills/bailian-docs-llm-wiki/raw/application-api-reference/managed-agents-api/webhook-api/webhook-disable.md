---
source_url: https://help.aliyun.com/zh/model-studio/webhook-disable
---

# 禁用 Webhook

手动禁用 Webhook。请求体为空。禁用后不再投递新的事件，已产生但尚未投递的事件会被取消。

<a id="前提"></a>

<a id="h-disable-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../managed-agents-api-overview.md)。

<a id="接口"></a>

<a id="h-disable-endpoint"></a>

## 接口

POST`/webhook_endpoints/{id}/disable`

<a id="路径参数"></a>

<a id="h-disable-path"></a>

## 路径参数

`id`string必填

Webhook ID，格式 wep\_<ULID>

<a id="请求示例"></a>

<a id="h-disable-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X POST "$AGENTSTUDIO_URL/webhook_endpoints/wep_01JXX7YQGPRPV1BZXA35QE7WDP/disable" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="响应字段"></a>

<a id="h-disable-dto"></a>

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

禁用后为 DISABLED

`disabled_reason`string | null

手动禁用为 MANUAL

`consecutive_fail`integer

返回禁用完成时的当前值

`last_success_at`string | null

返回禁用完成时的当前值

`last_failure_at`string | null

返回禁用完成时的当前值

`created_at`string

创建时间，ISO 8601

`updated_at`string

最近更新时间，ISO 8601

`request_id`string

本次请求的唯一标识，排查问题时附带

<a id="响应示例"></a>

<a id="h-disable-resp"></a>

## 响应示例

<a id="code-block"></a>

```json
{
  "id": "wep_01JXX7YQGPRPV1BZXA35QE7WDP",
  "description": "生产环境会话事件",
  "url": "https://example.com/managedagent/webhooks",
  "events": [
    "session.status_idled"
  ],
  "status": "DISABLED",
  "disabled_reason": "MANUAL",
  "consecutive_fail": 2,
  "last_success_at": "2026-08-06T10:05:00Z",
  "last_failure_at": "2026-08-06T10:10:00Z",
  "created_at": "2026-08-06T10:00:00Z",
  "updated_at": "2026-08-06T10:25:00Z",
  "request_id": "8e1d16e4"
}
```

<a id="错误码"></a>

<a id="h-disable-err"></a>

## 错误码

| 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 404 | `11800001` | webhook not found |
