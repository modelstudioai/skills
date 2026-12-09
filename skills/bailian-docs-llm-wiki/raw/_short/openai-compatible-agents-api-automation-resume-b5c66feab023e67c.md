---
source_url: https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-resume
---

# 恢复 Automation

恢复计划的后续定时触发。

<a id="接口"></a>

## 接口

**POST** `/agents/automations/{automation_id}/resume`

恢复后续定时触发。尚未产生定时 invocation 的 once，恢复时要求 `run_at` 仍在将来；可以先更新为将来的时间再恢复。

POST`/agents/automations/{automation_id}/resume`

<a id="路径参数"></a>

## 路径参数

`automation_id`string必填

Automation ID

本接口没有请求体和 Query 参数。已 `completed` 的 once 不可恢复，返回 `409`。

<a id="请求示例"></a>

## 请求示例

<a id="code-block"></a>

```bash
curl -sS -X POST "$BASE_URL/agents/automations/auto_xxx/resume" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "OpenAI-Beta: agents=v1"
```

<a id="响应字段"></a>

## 响应字段

返回完整 Automation 对象，`status` 为 `active`。字段说明见 [Automations](../application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-automation.md#h-oa-automation-object)。

`id`string

Automation ID，`auto_` 前缀

`object`string

固定为 `agent.automation`

`type`string

`periodic` 或 `once`

`created_at`integer

创建时间，Unix 秒

`name`string

展示名称

`metadata`object

字符串元数据

`created_by`object

创建者信息，包含 `type`；Agent 工具创建时含 `session_id` 和 `tool_call_id`

`target`object

保存的公开目标配置

`status`string

Automation 状态：`active`、`paused` 或 `completed`

`pause_reason`string / null

暂停原因

`expression`string

cron 表达式，仅 `periodic`

`timezone`string

IANA 时区，仅 `periodic`

`run_at`integer

一次性计划时间，Unix 秒，仅 `once`

<a id="响应示例"></a>

## 响应示例

<a id="code-block-2"></a>

```json
{
  "id": "auto_xxx",
  "object": "agent.automation",
  "type": "periodic",
  "created_at": 1796000000,
  "name": "每日项目进展",
  "expression": "0 9 * * *",
  "timezone": "Asia/Shanghai",
  "target": {
    "type": "existing_session",
    "session_id": "sess_xxx",
    "instructions": "汇总项目进展。"
  },
  "metadata": {},
  "created_by": {"type": "developer"},
  "pause_reason": null,
  "status": "active"
}
```

<a id="错误码"></a>

## 错误码

| HTTP 状态码 | 错误类型 / 错误码 | 说明 |
| --- | --- | --- |
| `404` | `not_found_error` / `not_found_error` | Automation 不存在或不可见 |
| `409` | `conflict_error` / `conflict_error` | once 已完成或 `run_at` 已过期 |
| `429` | `rate_limit_error` / `rate_limit_exceeded` | 恢复后生效数量达到配额 |
