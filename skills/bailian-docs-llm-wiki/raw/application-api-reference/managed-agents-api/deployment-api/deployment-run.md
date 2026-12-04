---
source_url: https://help.aliyun.com/zh/model-studio/deployment-run
---

# 触发 Deployment Run

手动触发一次 Deployment 执行。

<a id="前提"></a>

<a id="h-run-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../managed-agents-api-overview.md)。

<a id="接口"></a>

<a id="h-run-endpoint"></a>

## 接口

POST`/deployments/{deployment_id}/run`

<a id="路径参数"></a>

<a id="h-run-path"></a>

## 路径参数

`deployment_id`string必填

Deployment ID

<a id="请求示例"></a>

<a id="h-run-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X POST "$AGENTSTUDIO_URL/deployments/depl_xxx/run" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="响应字段"></a>

<a id="h-run-dto"></a>

## 响应字段

`id`string

Deployment Run ID

`type`string

固定值 deployment\_run

`deployment_id`string

Deployment ID

`agent`object

关联的 Agent

`session_id`string | null

异步 Session 创建完成前为 null

`trigger_source`string

触发来源，例如 manual 或 schedule

`status`string

资源状态

`error`object | null

错误信息，仅运行失败时返回

`started_at`string

ISO 8601 时间戳

`finished_at`string | null

运行结束时间；未结束时为 null

`request_id`string

本次请求的唯一标识，排查问题时附带

<a id="响应示例"></a>

<a id="h-run-resp"></a>

## 响应示例

<a id="code-block"></a>

```json
{
  "id": "drun_xxx",
  "type": "deployment_run",
  "deployment_id": "depl_xxx",
  "agent": {
    "id": "agent_xxx",
    "version": 13
  },
  "session_id": null,
  "trigger_source": "manual",
  "status": "running",
  "error": null,
  "started_at": "2026-07-28T02:00:00Z",
  "finished_at": null,
  "request_id": "req_xxx"
}
```

<a id="错误码"></a>

<a id="h-run-err"></a>

## 错误码

| 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | `InvalidParameter` | Required parameter missing or invalid. |
| 401 | `InvalidApiKey` | Invalid API-key provided. |
| 409 | `DEPLOYMENT_TRIGGER_CONFLICT` | Concurrent trigger conflict. |
