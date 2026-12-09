---
source_url: https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation
---

# Automations

创建周期或一次性计划，并在触发时向 Session 交付输入。

-   [创建 Automation](../../_short/openai-compatible-agents-api-automation-create-6778b0159373b8dc.md)
-   [列出 Automations](../../_short/openai-compatible-agents-api-automation-list-d09341108e70ed9d.md)
-   [获取 Automation](../../_short/openai-compatible-agents-api-automation-get-ed009437c5419078.md)
-   [更新 Automation](../../_short/openai-compatible-agents-api-automation-update-20d469cfc54e68ac.md)
-   [删除 Automation](../../_short/openai-compatible-agents-api-automation-delete-71e59a2250cb673c.md)
-   [暂停 Automation](../../_short/openai-compatible-agents-api-automation-pause-a5f9cecb48d0d07b.md)
-   [恢复 Automation](../../_short/openai-compatible-agents-api-automation-resume-b5c66feab023e67c.md)
-   [Invocations](../../_short/openai-compatible-agents-api-automation-invocati-197fac8227ec25f9.md)

Automation 保存周期或一次性计划。`periodic` 使用五字段 cron 和 IANA 时区；`once` 使用将来的 Unix 秒时间戳。计划只保存配置，不会在创建时立即执行。

`target` 为 `existing_session` 时，每次触发向已有 Session 发送通知；为 `new_session` 时，每次触发创建一个新 Session。计划保存成功不代表未来交付或模型执行一定成功。

<a id="状态"></a>

<a id="h-oa-automation-status"></a>

## 状态

| 对象 | 状态 | 含义 |
| --- | --- | --- |
| periodic Automation | `active`、`paused` | 启用或暂停后续定时触发 |
| once Automation | `active`、`paused`、`completed` | `completed` 表示一次性计划已消费，不代表模型完成 |
| invocation | `queued` | 等待交付，或尚未获得交付终态 |
| invocation | `completed` | Session 已接受输入或通知；模型可能仍在执行 |
| invocation | `failed` | 交付失败或交付未确认 |
| invocation | `skipped` | 本次触发被跳过，公开原因为 `pending_delivery` |

`invocation.status=completed` 只表示 Session 已接受任务。读取 `session_id` 后，通过 Session 的事件流、Turn 和 Item 获取执行进展及最终结果。

<a id="配额"></a>

<a id="h-oa-automation-quota"></a>

## 配额

每个创建者 UID 在全部工作空间合计默认最多有 1,000 个生效的 Automation。只统计状态为 `active` 且未删除的计划；暂停、完成和删除会释放额度。达到上限后，创建或恢复返回 `429 rate_limit_exceeded`。

<a id="automation-对象"></a>

<a id="h-oa-automation-object"></a>

## Automation 对象

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `id` | string | Automation ID，`auto_` 前缀 |
| `object` | string | 固定为 `agent.automation` |
| `type` | string | `periodic` 或 `once` |
| `created_at` | integer | 创建时间，Unix 秒 |
| `name` | string | 展示名称 |
| `metadata` | object | 字符串元数据 |
| `created_by` | object | API 创建为 `{"type":"developer"}`；Agent 工具创建为 `{"type":"agent","session_id":"...","tool_call_id":"..."}` |
| `target` | object | 保存的公开目标配置 |
| `status` | string | Automation 状态 |
| `pause_reason` | string / null | 暂停原因，例如 `target_session_failed` |
| `expression`、`timezone` | string | 仅 `periodic` 返回 |
| `run_at` | integer | 仅 `once` 返回 |

<a id="invocation-对象"></a>

<a id="h-oa-automation-invocation-object"></a>

## Invocation 对象

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `id` | string | Invocation ID，`ainv_` 前缀 |
| `object` | string | 固定为 `agent.automation.invocation` |
| `automation_id` | string | 所属 Automation ID |
| `created_at` | integer | 创建时间，Unix 秒 |
| `source` | object | 手动触发为 `{"type":"manual"}`；定时触发为 `{"type":"automation","automation":{...}}` |
| `scheduled_at` | integer / null | 计划触发时间，手动触发为 `null` |
| `session_id` | string / null | 目标或新建的 Session |
| `status` | string | Invocation 状态 |
| `skip_reason` | string / null | 跳过原因，例如 `pending_delivery` |
| `error` | object / null | 交付错误，包含 `code` 和 `message` |

<a id="agent-使用-automations-工具"></a>

<a id="h-oa-automation-agent-tool"></a>

## Agent 使用 automations 工具

Agent 配置中声明 `{"tools":[{"type":"automations"}]}` 后，模型可以在当前 Session 范围内创建、获取、列出、更新、暂停、恢复和删除计划。工具创建的计划固定为当前 Session 的 `existing_session` 目标，`created_by` 返回 `type=agent`、`session_id` 和 `tool_call_id`。

<a id="错误码"></a>

## 错误码

| HTTP 状态码 | 错误类型 / 错误码 | 说明 |
| --- | --- | --- |
| `400` | `invalid_request_error` / `invalid_json`、`missing_required_parameter`、`unknown_parameter`、`invalid_type`、`invalid_value` | 请求不合法、缺少字段或字段不支持 |
| `404` | `not_found_error` / `not_found_error` | Automation、Session 或 Invocation 不存在或不可见 |
| `404` | `invalid_request_error` / `model_not_found` | 模型不存在或不可用 |
| `409` | `conflict_error` / `conflict_error` | 已完成的 once 修改，或并发冲突 |
| `429` | `rate_limit_error` / `rate_limit_exceeded` | 生效的 Automation 达到配额 |
| `500` | `server_error` / `server_error` | 内部或下游错误 |
