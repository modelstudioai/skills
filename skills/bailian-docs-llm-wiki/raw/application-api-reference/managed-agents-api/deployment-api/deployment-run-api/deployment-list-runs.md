---
source_url: https://help.aliyun.com/zh/model-studio/deployment-list-runs
---

# 列出 Deployment Runs

分页列出指定 Deployment 的执行记录。

<a id="前提"></a>

<a id="h-list-runs-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../../managed-agents-api-overview.md)。

<a id="接口"></a>

<a id="h-list-runs-endpoint"></a>

## 接口

GET`/deployments/{deployment_id}/runs`

<a id="路径参数"></a>

<a id="h-list-runs-path"></a>

## 路径参数

`deployment_id`string必填

Deployment ID

<a id="查询参数"></a>

<a id="h-list-runs-query"></a>

## 查询参数

`limit`integer可选

分页大小，最大 100，默认 `20`

`page`string可选

分页游标

<a id="请求示例"></a>

<a id="h-list-runs-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl "$AGENTSTUDIO_URL/deployments/depl_xxx/runs?limit=20" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="响应字段"></a>

<a id="h-list-runs-dto"></a>

## 响应字段

`data`array<object>

部署执行对象数组

`data[].id`string

Deployment Run ID

`data[].type`string

固定为 `deployment_run`

`data[].deployment_id`string

关联 Deployment ID

`data[].agent`object

关联 Agent；包含 `id` 和 `version`

`data[].session_id`string | null

Session ID；异步会话创建完成前为 `null`

`data[].trigger_source`string

触发来源：`manual` 或 `schedule`

`data[].status`string

运行状态：`running`、`succeeded` 或 `failed`

`data[].error`object | null

错误信息；仅运行失败时返回

`data[].started_at`string

运行开始时间，ISO 8601

`data[].finished_at`string | null

运行结束时间，ISO 8601；运行中为 `null`

`data[].request_id`string

请求唯一标识

`next_page`string | null

下一页游标；无更多数据时为 `null`

<a id="响应示例"></a>

<a id="h-list-runs-resp"></a>

## 响应示例

响应包含 `data`（部署执行对象数组）与 `next_page`（下一页游标，无更多数据时为 `null`）。

<a id="code-block"></a>

```json
{
  "data": [
    {
      "id": "drun_xxx",
      "type": "deployment_run",
      "deployment_id": "depl_xxx",
      "agent": {
        "id": "agent_xxx",
        "version": 13
      },
      "session_id": "sesn_xxx",
      "trigger_source": "schedule",
      "status": "succeeded",
      "error": null,
      "started_at": "2026-07-28T01:00:00Z",
      "finished_at": "2026-07-28T01:05:00Z",
      "request_id": "req_xxx"
    }
  ],
  "next_page": null
}
```

<a id="错误码"></a>

<a id="h-list-runs-err"></a>

## 错误码

| 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | `InvalidParameter` | Required parameter missing or invalid. |
| 401 | `InvalidApiKey` | Invalid API-key provided. |
