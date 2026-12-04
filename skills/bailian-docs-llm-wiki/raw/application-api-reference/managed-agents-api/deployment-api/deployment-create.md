---
source_url: https://help.aliyun.com/zh/model-studio/deployment-create
---

# 创建 Deployment

创建一个新的部署，绑定 Agent 并配置触发方式。

<a id="前提"></a>

<a id="h-create-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../managed-agents-api-overview.md)。

<a id="接口"></a>

<a id="h-create-endpoint"></a>

## 接口

POST`/deployments`

<a id="请求体"></a>

<a id="h-create-req"></a>

## 请求体

`name`string必填

Deployment 名称，最长 256 字符

`description`string可选

部署用途描述

`agent`object必填

关联的 Agent

`environment_id`string可选

关联的 Environment ID

`schedule`object可选

定时触发配置；不传则为手动触发

`initial_events`array<object>必填

触发时发送给 Agent 的初始事件列表，1-50 项

`resources`array<object>可选

挂载文件资源列表

`vault_ids`array<string>可选

关联的 Vault ID 列表

`metadata`object可选

业务自定义键值对

<a id="请求示例"></a>

<a id="h-create-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X POST "$AGENTSTUDIO_URL/deployments" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "每日订单汇总",
    "agent": {
      "id": "agent_xxx",
      "version": 12
    },
    "environment_id": "env_xxx",
    "schedule": {
      "type": "cron",
      "expression": "0 9 * * 1-5",
      "timezone": "Asia/Shanghai"
    },
    "initial_events": [
      {
        "type": "message",
        "role": "user",
        "content": [
          {
            "type": "text",
            "text": "汇总昨日订单数据"
          }
        ]
      }
    ]
  }'
```

<a id="响应字段"></a>

<a id="h-create-dto"></a>

## 响应字段

`id`string

Deployment ID

`type`string

固定值 deployment

`name`string

Deployment 名称

`description`string

部署用途描述

`agent`object

关联的 Agent

`environment_id`string

关联的 Environment ID

`schedule`object

定时触发配置；不传则为手动触发

`initial_events`array<object>

触发时发送给 Agent 的初始事件列表，1-50 项

`resources`array<object>

挂载文件资源列表

`vault_ids`array<string>

关联的 Vault ID 列表

`metadata`object

业务自定义键值对

`status`string

资源状态

`paused_reason`object | null

暂停原因，仅暂停状态时返回

`archived_at`string | null

归档时间；未归档时为 null

`created_at`string

创建时间，ISO 8601

`updated_at`string

最近更新时间，ISO 8601

`request_id`string

本次请求的唯一标识，排查问题时附带

<a id="响应示例"></a>

<a id="h-create-resp"></a>

## 响应示例

<a id="code-block"></a>

```json
{
  "id": "depl_xxx",
  "type": "deployment",
  "name": "每日订单汇总",
  "status": "active",
  "agent": {
    "id": "agent_xxx",
    "version": 12
  },
  "environment_id": "env_xxx",
  "schedule": {
    "type": "cron",
    "expression": "0 9 * * 1-5",
    "timezone": "Asia/Shanghai",
    "last_run_at": null,
    "next_run_at": "2026-07-28T01:00:00Z"
  },
  "initial_events": [
    {
      "type": "message",
      "role": "user",
      "content": [
        {
          "type": "text",
          "text": "汇总昨日订单数据"
        }
      ]
    }
  ],
  "resources": [],
  "vault_ids": [],
  "metadata": {},
  "paused_reason": null,
  "archived_at": null,
  "created_at": "2026-07-28T01:00:00Z",
  "updated_at": "2026-07-28T01:00:00Z",
  "request_id": "req_xxx"
}
```

<a id="错误码"></a>

<a id="h-create-err"></a>

## 错误码

| 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | `InvalidParameter` | Required parameter missing or invalid. |
| 401 | `InvalidApiKey` | Invalid API-key provided. |
