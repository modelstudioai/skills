---
source_url: https://help.aliyun.com/zh/model-studio/deployment-list
---

# 列出 Deployment

分页查询 Deployment 列表，支持按 Agent、状态、关键词等条件筛选。

<a id="前提"></a>

<a id="h-list-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../managed-agents-api-overview.md)。

<a id="接口"></a>

<a id="h-list-endpoint"></a>

## 接口

GET`/deployments`

<a id="查询参数"></a>

<a id="h-list-query"></a>

## 查询参数

`agent_id`string可选

按 Agent ID 筛选

`keyword`string可选

按 ID 或名称模糊搜索

`status`string可选

按状态筛选：`active` 或 `paused`

`include_archived`boolean可选

是否包含已归档的 Deployment，默认 `false`

`limit`integer可选

每页返回数量，最大 100，默认 `20`

`page`string可选

分页游标

`created_at[gte]`string可选

创建时间下界，RFC 3339

`created_at[lte]`string可选

创建时间上界，RFC 3339

<a id="请求示例"></a>

<a id="h-list-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl "$AGENTSTUDIO_URL/deployments?agent_id=agent_xxx&keyword=data&status=active&include_archived=true&limit=20" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="响应字段"></a>

<a id="h-list-dto"></a>

## 响应字段

`data`array<object>

部署对象数组

`data[].id`string

Deployment ID

`data[].type`string

固定为 `deployment`

`data[].name`string

Deployment 名称

`data[].description`string

Deployment 用途说明

`data[].agent`object

关联 Agent 在锁定版本的快照

`data[].environment_id`string

关联 Environment ID

`data[].schedule`object

定时触发配置

`data[].initial_events`array<object>

触发时发送给 Agent 的初始事件

`data[].resources`array<object>

挂载的文件资源

`data[].vault_ids`array<string>

关联 Vault ID 列表

`data[].metadata`object

业务自定义键值对

`data[].status`string

Deployment 状态：`active` 或 `paused`

`data[].paused_reason`object | null

暂停原因；仅状态为 `paused` 时返回

`data[].archived_at`string | null

归档时间，未归档时为 `null`

`data[].created_at`string

创建时间，ISO 8601

`data[].updated_at`string

最近更新时间，ISO 8601

`data[].request_id`string

请求唯一标识

`next_page`string | null

下一页游标；无更多数据时为 `null`

<a id="响应示例"></a>

<a id="h-list-resp"></a>

## 响应示例

响应包含 `data`（部署对象数组）与 `next_page`（下一页游标，无更多数据时为 `null`）。

<a id="code-block"></a>

```json
{
  "data": [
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
      "initial_events": [],
      "resources": [],
      "vault_ids": [],
      "metadata": {},
      "paused_reason": null,
      "archived_at": null,
      "created_at": "2026-07-28T01:00:00Z",
      "updated_at": "2026-07-28T01:00:00Z",
      "request_id": "req_xxx"
    }
  ],
  "next_page": null
}
```

<a id="错误码"></a>

<a id="h-list-err"></a>

## 错误码

| 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | `InvalidParameter` | Required parameter missing or invalid. |
| 401 | `InvalidApiKey` | Invalid API-key provided. |
