# openai compatible agents api openai compatible agents api automation

Automations 是 OpenAI 兼容 Agents API 中的定时计划资源，用于按 cron 周期或指定时间点向 Session 交付输入，支持「通知已有 Session」和「每次新建 Session」两种目标。每次触发（定时或手动）都会生成一条 Invocation 交付记录，用于追踪交付结果。本文汇总计划类型、状态机、关键参数、全部接口及配额与限制，接口定义详见 [Automations](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-automation.md)。

## 功能与接口一览

所有请求需携带 `Authorization: Bearer $DASHSCOPE_API_KEY` 与 `OpenAI-Beta: agents=v1`。

| 操作 | 方法与路径 | 说明 |
| --- | --- | --- |
| 创建计划 | `POST /agents/automations` | 返回 `201` + Automation 对象，不立即启动 Session |
| 列出计划 | `GET /agents/automations` | 游标分页，可按 `session_id` 筛选 |
| 获取计划 | `GET /agents/automations/{automation_id}` | 返回完整对象 |
| 更新计划 | `POST /agents/automations/{automation_id}` | 仅修改传入的顶层字段 |
| 删除计划 | `DELETE /agents/automations/{automation_id}` | 返回 `agent.automation.deleted` |
| 暂停 | `POST /agents/automations/{automation_id}/pause` | 停止后续定时触发 |
| 恢复 | `POST /agents/automations/{automation_id}/resume` | 恢复后续定时触发 |
| 手动触发 | `POST /agents/automations/{automation_id}/invocations` | 立即产生一次交付 |
| 列出交付 | `GET /agents/automations/{automation_id}/invocations` | 仅已创建的记录 |
| 获取交付 | `GET /agents/automations/{automation_id}/invocations/{invocation_id}` | 归属必须匹配 |

此外，Agent 配置中声明 `{"tools":[{"type":"automations"}]}` 后，模型可在当前 Session 范围内创建、获取、列出、更新、暂停、恢复和删除计划；工具创建的计划固定为当前 Session 的 `existing_session` 目标，`created_by` 为 `{"type":"agent","session_id":"...","tool_call_id":"..."}`。详见 [Automations 概览](../../raw/_short/openai-compatible-agents-api-automation-overview-3690a0b95ccb23c1.md)。

## 计划类型与状态

- `periodic`：由五字段 cron（分、时、日、月、星期）+ IANA 时区驱动，状态为 `active` / `paused`。
- `once`：由 `run_at`（未来时间的 Unix **秒**）驱动，状态为 `active` / `paused` / `completed`；`completed` 表示一次性计划已被消费，**不代表模型执行完成**。

Invocation 状态：

| 状态 | 含义 |
| --- | --- |
| `queued` | 等待交付，或尚未获得交付终态 |
| `completed` | Session 已接受输入或通知，模型可能仍在执行 |
| `failed` | 交付失败或交付未确认 |
| `skipped` | 本次触发被跳过，公开原因为 `pending_delivery` |

> **注意**：`invocation.status=completed` 只表示 Session 已接受任务。要获取执行进展与最终结果，需读取 `session_id`，再通过 Session 的事件流、Turn 和 Item 查询。

## 关键参数

### 创建请求体

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `type` | string | 是 | `periodic` / `once`，创建后不可修改 |
| `name` | string | 是 | 1–256 字符 |
| `target` | object | 是 | 交付目标，见下文 |
| `metadata` | object | 否 | 字符串键值对；省略返回 `{}`，不接受 `null` |
| `expression` | string | 条件 | 仅 `periodic`，五字段 cron，1–256 字符 |
| `timezone` | string | 条件 | 仅 `periodic`，如 `Asia/Shanghai` |
| `run_at` | integer | 条件 | 仅 `once`，未来的 Unix 秒，不能用毫秒 |

`periodic` 不接收 `run_at`；`once` 不接收 `expression` / `timezone`。创建和更新时未知字段一律拒绝。

### target：已有 Session

- `type` = `existing_session`
- `session_id`：当前工作空间中已存在且有权限访问的 Session
- `instructions`：每次交付的通知内容（必填）

通知作为 Automations 输入交付，**不会**作为普通 user 消息出现在公开消息列表中。创建时校验 Session 可见性，但触发时仍可能因目标被删除或失败而交付失败（可能触发自动暂停，`pause_reason=target_session_failed`）。

### target：新建 Session

- `type` = `new_session`
- `agent_id` 与 `agent` **必须且只能提供一个**；内联 `agent` 必须显式填写 `model`
- `environment`：必填，支持 `none` 和 `openai_hosted`，**不支持 `self_hosted`**
- `input`：必填数组，最多 16,384 条；至少包含一段非空文本或一个非空图片 URL；每条 `role` 固定为 `user`，`content[].type` 为 `input_text` 或 `input_image`
- `vault_ids`：可选，省略或 `null` 返回 `[]`
- `metadata`：可选，省略或 `null` 返回 `{}`

完整字段定义见 [创建 Automation](../../raw/_short/openai-compatible-agents-api-automation-create-6778b0159373b8dc.md)。

### 更新语义

- 只修改请求中提供的顶层字段；`target` 和 `metadata` **整体替换**，不做嵌套合并（`metadata: {}` 表示清空）。
- `target` 必须保持原 `target.type`，不能在 `existing_session` 与 `new_session` 之间切换。
- 不得传入 `type`、`status`、`created_by`。
- `expression` / `timezone` 仅 `periodic` 可改；`run_at` 仅「尚未产生定时 invocation」的 `once` 可改，且必须在未来，否则返回 `409`。
- Agent 工具创建的计划，更新后必须仍指向其创建 Session。

### 分页参数

`limit`（默认 20，范围 1–100）、`order`（`asc` / `desc`，默认 `desc`）、`after`（上一页 `last_id`，不含游标项）。列出 Automations 额外支持 `session_id` 筛选（含 Agent 创建的计划）；列出 Invocations **只支持上述三个参数**。翻页时沿用相同的 `order` 与筛选条件；失效游标可能返回 `404`。列表不使用 `page` / `next_page`。

## 使用方式

周期计划，通知已有 Session：

```bash
curl -sS -X POST "$BASE_URL/agents/automations" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "OpenAI-Beta: agents=v1" \
  -H "Content-Type: application/json" \
  -d '{
    "type": "periodic",
    "name": "每日项目进展",
    "expression": "0 9 * * *",
    "timezone": "Asia/Shanghai",
    "target": {
      "type": "existing_session",
      "session_id": "sess_xxx",
      "instructions": "汇总项目进展，并列出需要关注的问题。"
    }
  }'
```

周期计划，每次新建 Session：

```bash
curl -sS -X POST "$BASE_URL/agents/automations" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "OpenAI-Beta: agents=v1" \
  -H "Content-Type: application/json" \
  -d '{
    "type": "periodic",
    "name": "每日新建会话生成报告",
    "expression": "0 9 * * *",
    "timezone": "Asia/Shanghai",
    "target": {
      "type": "new_session",
      "agent": {"model": "<可用模型 ID>", "instructions": "简洁输出项目报告。"},
      "environment": {"type": "none"},
      "input": [
        {"role": "user", "content": [{"type": "input_text", "text": "生成今日项目报告。"}]}
      ]
    }
  }'
```

> **注意**：[创建 Automation](../../raw/_short/openai-compatible-agents-api-automation-create-6778b0159373b8dc.md) 的原始示例中 `model` 写作 `qwen3.8-max`，该名称与常见模型命名不符，疑为示例笔误。请以工作空间实际可用的模型 ID 为准，否则会返回 `404 invalid_request_error / model_not_found`。

一次性计划（`run_at` 为 Unix 秒）：

```bash
curl -sS -X POST "$BASE_URL/agents/automations" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "OpenAI-Beta: agents=v1" \
  -H "Content-Type: application/json" \
  -d '{
    "type": "once",
    "name": "一次性项目提醒",
    "run_at": 1893456000,
    "target": {
      "type": "existing_session",
      "session_id": "sess_xxx",
      "instructions": "汇总项目进展。"
    }
  }'
```

OpenAI Python SDK：

```python
automation = client.beta.agents.automations.create(
    type="periodic",
    name="每日项目进展",
    expression="0 9 * * *",
    timezone="Asia/Shanghai",
    target={
        "type": "existing_session",
        "session_id": "sess_xxx",
        "instructions": "汇总项目进展。",
    },
)
print(automation.id, automation.status)
```

生命周期操作与手动触发：

```bash
# 更新 cron
curl -sS -X POST "$BASE_URL/agents/automations/auto_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" -H "OpenAI-Beta: agents=v1" \
  -H "Content-Type: application/json" \
  -d '{"name":"每日上午项目进展","expression":"0 10 * * *"}'

# 暂停 / 恢复 / 删除
curl -sS -X POST "$BASE_URL/agents/automations/auto_xxx/pause"  -H "Authorization: Bearer $DASHSCOPE_API_KEY" -H "OpenAI-Beta: agents=v1"
curl -sS -X POST "$BASE_URL/agents/automations/auto_xxx/resume" -H "Authorization: Bearer $DASHSCOPE_API_KEY" -H "OpenAI-Beta: agents=v1"
curl -sS -X DELETE "$BASE_URL/agents/automations/auto_xxx"      -H "Authorization: Bearer $DASHSCOPE_API_KEY" -H "OpenAI-Beta: agents=v1"

# 立即触发一次交付，并查询记录
curl -sS -X POST "$BASE_URL/agents/automations/auto_xxx/invocations" -H "Authorization: Bearer $DASHSCOPE_API_KEY" -H "OpenAI-Beta: agents=v1"
curl -sS "$BASE_URL/agents/automations/auto_xxx/invocations?limit=20&order=desc" -H "Authorization: Bearer $DASHSCOPE_API_KEY" -H "OpenAI-Beta: agents=v1"
```

## 对象结构

Automation（`object=agent.automation`，ID 前缀 `auto_`）：`id`、`object`、`type`、`created_at`（Unix 秒）、`name`、`metadata`、`created_by`、`target`、`status`、`pause_reason`；`expression` / `timezone` 仅 `periodic` 返回，`run_at` 仅 `once` 返回。

Invocation（`object=agent.automation.invocation`，ID 前缀 `ainv_`）：`id`、`object`、`automation_id`、`created_at`、`source`（`{"type":"manual"}` 或 `{"type":"automation","automation":{...}}`）、`scheduled_at`（手动为 `null`）、`session_id`、`status`、`skip_reason`、`error`（含 `code` / `message`）。

删除响应：`{"id":"auto_xxx","object":"agent.automation.deleted","deleted":true}`。

> **注意**：[Automations 概览](../../raw/_short/openai-compatible-agents-api-automation-overview-3690a0b95ccb23c1.md) 的状态表限定 `periodic` 只有 `active` / `paused`，而各接口的「响应字段」统一把 `status` 描述为 `active` / `paused` / `completed`。实际以计划类型为准：`completed` 只出现在 `once` 上。

## 限制与注意事项

- **配额**：每个创建者 UID 在全部工作空间合计默认最多 1,000 个生效 Automation，只统计 `active` 且未删除的计划；暂停、完成、删除会释放额度。创建或恢复超限返回 `429 rate_limit_error / rate_limit_exceeded`。
- **无幂等**：创建 Automation 与手动创建 Invocation 都不提供请求级幂等/去重，重复提交会产生新资源。请在客户端自行做重试去重。
- **暂停语义**：暂停只停止后续定时触发，不停止正在执行的 Session；暂停期间仍可手动创建 invocation。已 `completed` 的 `once` 不可暂停或恢复，返回 `409`。
- **恢复语义**：尚未产生定时 invocation 的 `once`，恢复时要求 `run_at` 仍在将来；可先更新为未来时间再恢复，否则 `409`。
- **手动触发**：不改变原计划，不消费 `once` 的定时触发机会；返回的 `status` 可能已是 `completed` 或 `failed`，需按返回对象及后续查询处理。
- **删除语义**：删除计划不删除目标 Session，也不等于取消已交付的 Agent 推理；删除后计划及其 invocation 不再可通过公开接口查询（`404`）。
- **查询语义**：列出 Invocations 只返回已创建的记录，不枚举未来计划时间；获取 Invocation 时 HTTP `200` 仅代表读取成功，正文中的 `failed` 不会变成 HTTP 500。
- **环境限制**：`new_session` 的 `environment` 不支持 `self_hosted`。
- **可见性**：所有资源按工作空间隔离，不存在或不可见统一返回 `404 not_found_error`。

## 错误码

| HTTP | 错误类型 / 错误码 | 典型场景 |
| --- | --- | --- |
| `400` | `invalid_request_error` / `invalid_json`、`missing_required_parameter`、`unknown_parameter`、`invalid_type`、`invalid_value` | 请求不合法、缺字段、未知字段、cron 或时间格式错误、切换 target 类型、查询参数不合法 |
| `404` | `not_found_error` / `not_found_error` | Automation / Session / Invocation 不存在、不可见或归属不匹配；`after` 游标失效 |
| `404` | `invalid_request_error` / `model_not_found` | 模型不存在或不可用 |
| `409` | `conflict_error` / `conflict_error` | 已消费 `once` 的状态或时间修改、`run_at` 已过期、并发冲突 |
| `429` | `rate_limit_error` / `rate_limit_exceeded` | 生效 Automation 达到配额 |
| `500` | `server_error` / `server_error` | 内部或下游错误 |

> **注意**：模型不可用返回的是 `404` + `invalid_request_error / model_not_found`，与其他 `404` 的 `not_found_error` 类型不同；按错误码而非仅按 HTTP 状态码分支处理更稳妥。

## 来源文档

- [Automations](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-automation.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation)
- [Automations 概览](../../raw/_short/openai-compatible-agents-api-automation-overview-3690a0b95ccb23c1.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-overview)
- [创建 Automation](../../raw/_short/openai-compatible-agents-api-automation-create-6778b0159373b8dc.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-create)
- [更新 Automation](../../raw/_short/openai-compatible-agents-api-automation-update-20d469cfc54e68ac.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-update)
- [删除 Automation](../../raw/_short/openai-compatible-agents-api-automation-delete-71e59a2250cb673c.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-delete)
- [暂停 Automation](../../raw/_short/openai-compatible-agents-api-automation-pause-a5f9cecb48d0d07b.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-pause)
- [恢复 Automation](../../raw/_short/openai-compatible-agents-api-automation-resume-b5c66feab023e67c.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-resume)
- [Invocations](../../raw/_short/openai-compatible-agents-api-automation-invocati-197fac8227ec25f9.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-invocation)
- [手动创建 Invocation](../../raw/_short/openai-compatible-agents-api-automation-invocati-423bb3cf7874c23f.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-invocation-create)
- [列出 Invocations](../../raw/_short/openai-compatible-agents-api-automation-invocati-e60d97b75ef16118.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-invocation-list)
- [获取 Invocation](../../raw/_short/openai-compatible-agents-api-automation-invocati-4b7c475d78010b02.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-invocation-get)
- [列出 Automations](../../raw/_short/openai-compatible-agents-api-automation-list-d09341108e70ed9d.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-list)
- [获取 Automation](../../raw/_short/openai-compatible-agents-api-automation-get-ed009437c5419078.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-get)


