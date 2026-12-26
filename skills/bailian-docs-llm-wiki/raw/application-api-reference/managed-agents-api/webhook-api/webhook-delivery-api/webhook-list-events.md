---
source_url: https://help.aliyun.com/zh/model-studio/webhook-list-events
---

# 查询指定 Webhook 的事件

按 event\_id 倒序返回指定 Webhook 最近 7 天的投递事件，每个事件包含当前 Webhook 的 delivery 信息。没有匹配记录时返回空数组；Webhook 删除后，已有投递事件在 7 天保留期内仍可查询。

<a id="前提"></a>

<a id="h-list-events-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../../managed-agents-api-overview.md)。

<a id="接口"></a>

<a id="h-list-events-endpoint"></a>

## 接口

GET`/webhook_endpoints/{id}/events`

<a id="路径参数"></a>

<a id="h-list-events-path"></a>

## 路径参数

`id`string必填

Webhook ID，格式 wep\_<ULID>

<a id="查询参数"></a>

<a id="h-list-events-query"></a>

## 查询参数

`limit`integer可选

每页数量，默认 20，范围 1～100

`page`string可选

不透明分页游标；首页不传，后续传上一页返回的 next\_page

<a id="请求示例"></a>

<a id="h-list-events-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl "$AGENTSTUDIO_URL/webhook_endpoints/wep_01JXX7YQGPRPV1BZXA35QE7WDP/events?limit=20" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="响应字段"></a>

<a id="h-list-events-dto"></a>

## 响应字段

`data`array<object>

事件对象数组

`data[].type`string

固定为 `event`

`data[].id`string

事件 ID，格式 whe\_<ULID>；同一事件的所有投递尝试使用相同外层 id

`data[].created_at`string

事件创建时间，ISO 8601

`data[].data`object

事件载荷

`data[].data.id`string

资源标识；Thread 事件中为 Session 标识

`data[].data.type`string

事件类型

`data[].data.workspace_id`string

工作空间 ID

`data[].data.session_thread_id`string

Thread 事件中为具体 Thread 标识

`data[].delivery`object

当前 Webhook 的投递信息

`data[].delivery.webhook_id`string

Webhook ID

`data[].delivery.status`string

投递状态，如 `SUCCEEDED`

`data[].delivery.attempt_count`integer

投递尝试次数

`data[].delivery.delivery_at`string

投递开始时间，ISO 8601

`data[].delivery.finish_at`string

投递完成时间，ISO 8601

`data[].delivery.failure_reason`string | null

失败原因；成功时为 `null`

`next_page`string | null

下一页游标，末页为 null

`request_id`string

本次请求的唯一标识，排查问题时附带

<a id="响应示例"></a>

<a id="h-list-events-resp"></a>

## 响应示例

响应包含 `data`（Webhook对象数组）与 `next_page`（下一页游标，无更多数据时为 `null`）。

<a id="code-block"></a>

```json
{
  "data": [
    {
      "type": "event",
      "id": "whe_01JXX8JY9BBM4BK4C2P7K3M3ZR",
      "created_at": "2026-08-06T10:30:21.123Z",
      "data": {
        "id": "sesn_xxx",
        "type": "session.thread_idled",
        "workspace_id": "ws_xxx",
        "session_thread_id": "sthread_xxx"
      },
      "delivery": {
        "webhook_id": "wep_01JXX7YQGPRPV1BZXA35QE7WDP",
        "status": "SUCCEEDED",
        "attempt_count": 1,
        "delivery_at": "2026-08-06T10:30:21.450Z",
        "finish_at": "2026-08-06T10:30:21.780Z",
        "failure_reason": null
      }
    }
  ],
  "next_page": null,
  "request_id": "8e1d16e4"
}
```

<a id="错误码"></a>

<a id="h-list-events-err"></a>

## 错误码

| 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | `11800016` | invalid webhook event query |
