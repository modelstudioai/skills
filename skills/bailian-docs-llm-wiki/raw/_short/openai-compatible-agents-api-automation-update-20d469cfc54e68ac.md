---
source_url: https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-update
---

# 更新 Automation

更新计划的名称、元数据、目标或调度配置。

<a id="接口"></a>

## 接口

**POST** `/agents/automations/{automation_id}`

只修改请求中提供的顶层字段。`target` 和 `metadata` 整体替换，不做嵌套合并；省略的字段保持不变。

POST`/agents/automations/{automation_id}`

<a id="路径参数"></a>

## 路径参数

`automation_id`string必填

Automation ID

<a id="请求体"></a>

## 请求体

`name`string可选

展示名称，1–256 字符

`metadata`object可选

整体替换，`{}` 清空；不接受 `null`

`target`object可选

完整的新目标；必须保持原 `target.type`，不能切换 existing\_session 和 new\_session

`expression、timezone`string可选

仅 `periodic` 可修改

`run_at`integer可选

仅尚未产生定时 invocation 的 `once` 可修改，且必须在未来

不得传入创建时的 `type`、`status` 或 `created_by`。Agent 工具创建的计划更新后必须仍指向其创建 Session。已产生一次性定时 invocation 后修改 `run_at` 返回 `409`。

<a id="请求示例"></a>

## 请求示例

<a id="code-block"></a>

```bash
curl -sS -X POST "$BASE_URL/agents/automations/auto_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "OpenAI-Beta: agents=v1" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "每日上午项目进展",
    "expression": "0 10 * * *"
  }'
```

<a id="响应字段"></a>

## 响应字段

返回完整 Automation 对象，字段说明见 [Automations](../application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-automation.md#h-oa-automation-object)。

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
  "name": "每日上午项目进展",
  "expression": "0 10 * * *",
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
| `400` | `invalid_request_error` / `invalid_request_error` | 字段不合法或切换了目标类型 |
| `404` | `not_found_error` / `not_found_error` | Automation 不存在或不可见 |
| `409` | `conflict_error` / `conflict_error` | 已消费 once 的状态或时间修改，或并发冲突 |
