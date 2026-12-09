# openai compatible agents api openai compatible agents api automation

Automations 是百炼 OpenAI 兼容 Agents API 中的计划调度能力，用于保存周期（cron）或一次性（Unix 时间戳）计划，并在触发时向 Session 交付输入。它只负责"按时把输入送进 Session"，不保证模型执行成功；执行结果需要通过 Session 的事件流、Turn 和 Item 读取。本文汇总 Automation 与 Invocation 的对象结构、全部端点、关键参数与限制。

## 核心概念

- **Automation**：保存的计划配置，ID 前缀 `auto_`，`object` 固定为 `agent.automation`。创建成功仅表示配置已保存，不会立即启动 Session。
- **Invocation**：一次交付记录，ID 前缀 `ainv_`，`object` 固定为 `agent.automation.invocation`。记录交付状态，不记录模型输出。
- **target**：交付目标，两种形态——`existing_session`（向已有 Session 发送通知）和 `new_session`（每次触发新建 Session）。

详见 [Automations](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-automation.md)。

### 计划类型

| type | 调度字段 | 说明 |
| --- | --- | --- |
| `periodic` | `expression` + `timezone` | 五字段 cron（分、时、日、月、星期），IANA 时区如 `Asia/Shanghai` |
| `once` | `run_at` | 将来时间的 Unix **秒**时间戳，不接受毫秒 |

`type` 创建后不可修改；`periodic` 不接收 `run_at`，`once` 不接收 `expression` / `timezone`。未知字段会被拒绝。

### 状态机

| 对象 | 状态 | 含义 |
| --- | --- | --- |
| periodic Automation | `active` / `paused` | 启用或暂停后续定时触发 |
| once Automation | `active` / `paused` / `completed` | `completed` 表示一次性计划已消费，不代表模型完成 |
| invocation | `queued` | 等待交付，或尚未获得交付终态 |
| invocation | `completed` | Session 已接受输入或通知，模型可能仍在执行 |
| invocation | `failed` | 交付失败或交付未确认 |
| invocation | `skipped` | 本次触发被跳过，公开原因为 `pending_delivery` |

> **注意**：`invocation.status=completed` 只代表 Session 接受了任务，不能用它、Session idle 或连接关闭代替 Turn 的终态。必须读取 `session_id` 后通过 Session 事件流判断最终结果，参见 [Invocations](../../raw/_short/openai-compatible-agents-api-automation-invocati-197fac8227ec25f9.md)。

## 端点总览

所有请求需携带 `Authorization: Bearer $DASHSCOPE_API_KEY` 和 `OpenAI-Beta: agents=v1` 头。

| 操作 | 方法与路径 | 成功码 |
| --- | --- | --- |
| 创建 | `POST /agents/automations` | `201` |
| 列出 | `GET /agents/automations` | `200` |
| 获取 | `GET /agents/automations/{automation_id}` | `200` |
| 更新 | `POST /agents/automations/{automation_id}` | `200` |
| 删除 | `DELETE /agents/automations/{automation_id}` | `200` |
| 暂停 | `POST /agents/automations/{automation_id}/pause` | `200` |
| 恢复 | `POST /agents/automations/{automation_id}/resume` | `200` |
| 手动触发 | `POST /agents/automations/{automation_id}/invocations` | — |
| 列出交付记录 | `GET /agents/automations/{automation_id}/invocations` | `200` |
| 获取交付记录 | `GET /agents/automations/{automation_id}/invocations/{invocation_id}` | `200` |

> **注意**：更新使用 `POST` 而非 `PATCH`/`PUT`，与常见 REST 习惯不同；且只修改请求中提供的顶层字段，`target` 和 `metadata` 为**整体替换**，不做嵌套合并。

## 关键参数

### 创建请求体

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `type` | string | 是 | `periodic` / `once`，创建后不可改 |
| `name` | string | 是 | 展示名称，1–256 字符 |
| `target` | object | 是 | 交付目标 |
| `metadata` | object | 否 | 字符串键值对；省略返回 `{}`，不接受 `null` |
| `expression` | string | 条件 | 仅 `periodic`，1–256 字符 |
| `timezone` | string | 条件 | 仅 `periodic`，IANA 时区 |
| `run_at` | integer | 条件 | 仅 `once`，将来的 Unix 秒 |

完整字段约束见 [创建 Automation](../../raw/_short/openai-compatible-agents-api-automation-create-6778b0159373b8dc.md)。

### target：existing_session

```json
{
  "type": "existing_session",
  "session_id": "sess_xxx",
  "instructions": "汇总项目进展，并列出需要关注的问题。"
}
```

三个字段均必填。创建时校验 Session 可见性，但触发时仍可能因目标被删除或失败而交付失败。通知作为 Automations 输入投递，**不会**作为普通 user 消息出现在公开消息列表中。

### target：new_session

| 字段 | 必填 | 说明 |
| --- | --- | --- |
| `agent_id` | 二选一 | 已保存的 Agent ID |
| `agent` | 二选一 | 内联 Agent 配置，必须显式填写 `model` |
| `environment` | 是 | 支持 `none`、`openai_hosted`；不支持 `self_hosted` |
| `input` | 是 | 初始消息数组，最多 16,384 条 |
| `vault_ids` | 否 | 省略或 `null` 返回 `[]` |
| `metadata` | 否 | 省略或 `null` 返回 `{}` |

`agent_id` 与 `agent` 必须且只能提供一个。`input` 中每条消息 `role` 固定为 `user`，`content[].type` 为 `input_text` 或 `input_image`，且至少包含一段非空文本或一个非空图片 URL。

### Automation 对象主要字段

`id`、`object`、`type`、`created_at`（Unix 秒）、`name`、`metadata`、`created_by`、`target`、`status`、`pause_reason`（如 `target_session_failed`），以及按类型返回的 `expression`/`timezone` 或 `run_at`。

`created_by` 区分来源：API 创建为 `{"type":"developer"}`；Agent 工具创建为 `{"type":"agent","session_id":"...","tool_call_id":"..."}`。

### Invocation 对象主要字段

`id`、`object`、`automation_id`、`created_at`、`source`（`manual` 或 `automation`）、`scheduled_at`（手动触发为 `null`）、`session_id`、`status`、`skip_reason`、`error`（含 `code` 和 `message`）。

## 使用方式

### 周期计划通知已有 Session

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

### 周期计划每次新建 Session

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
      "agent": {"model": "qwen3.8-max", "instructions": "简洁输出项目报告。"},
      "environment": {"type": "none"},
      "input": [
        {"role": "user", "content": [{"type": "input_text", "text": "生成今日项目报告。"}]}
      ]
    }
  }'
```

> **注意**：上述示例中的模型名 `qwen3.8-max` 直接取自原始文档，与百炼常见模型命名（如 `qwen3-max`）不一致，疑为文档笔误。实际调用请以控制台可用模型列表为准，模型不存在会返回 `404 model_not_found`。

### Python SDK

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

### 分页遍历

列表接口使用 `after` 游标分页，**不支持** `page` / `next_page`。查询参数：`limit`（默认 20，范围 1–100）、`order`（`asc`/`desc`，默认 `desc`）、`after`（上一页 `last_id`）。列出 Automations 额外支持 `session_id` 筛选（含 Agent 创建的计划）；列出 Invocations 只支持这三个通用参数。

响应信封为 `{object: "list", data, first_id, last_id, has_more}`。`has_more=true` 时把 `last_id` 作为 `after`，并沿用相同的 `order` 和筛选条件。失效游标可能返回 `404`，参见 [列出 Automations](../../raw/_short/openai-compatible-agents-api-automation-list-d09341108e70ed9d.md)。

### 手动触发

`POST /agents/automations/{id}/invocations` 无请求体，立即产生一条独立交付记录：不改变原计划、不消费 `once` 的定时触发机会、暂停期间也可调用。返回的 `status` 可能已经是 `completed` 或 `failed`。用法见 [手动创建 Invocation](../../raw/_short/openai-compatible-agents-api-automation-invocati-423bb3cf7874c23f.md)。

### Agent 内置 automations 工具

在 Agent 配置中声明 `{"tools":[{"type":"automations"}]}` 后，模型可在当前 Session 范围内创建、获取、列出、更新、暂停、恢复和删除计划。工具创建的计划固定为当前 Session 的 `existing_session` 目标，且更新后必须仍指向其创建 Session。

## 生命周期操作要点

- **更新**：不得传入 `type`、`status`、`created_by`；`target.type` 不可切换。`once` 只有在尚未产生定时 invocation 时才能改 `run_at`，否则返回 `409`。规则见 [更新 Automation](../../raw/_short/openai-compatible-agents-api-automation-update-20d469cfc54e68ac.md)。
- **暂停**：停止后续定时触发，不停止正在执行的 Session，暂停期间仍可手动创建 invocation。已 `completed` 的 `once` 返回 `409`。
- **恢复**：尚未产生定时 invocation 的 `once`，要求 `run_at` 仍在将来；可先更新为将来时间再恢复。恢复可能因配额触发 `429`，见 [恢复 Automation](../../raw/_short/openai-compatible-agents-api-automation-resume-b5c66feab023e67c.md)。
- **删除**：返回 `{"id": "...", "object": "agent.automation.deleted", "deleted": true}`。不删除目标 Session，也不等于取消已交付的 Agent 推理；删除后计划及其 invocation 不再可通过公开接口查询。

## 限制与注意事项

### 配额

每个创建者 UID 在**全部工作空间合计**默认最多 1,000 个生效 Automation。只统计 `active` 且未删除的计划；暂停、完成、删除都会释放额度。达到上限后创建或恢复返回 `429 rate_limit_exceeded`。

### 幂等性

创建 Automation 和手动创建 Invocation 都**不提供请求级幂等或自动去重**，相同请求重复提交会产生新资源。重试逻辑需自行做去重控制。

### 交付可靠性

计划保存成功 ≠ 未来交付成功 ≠ 模型执行成功。三层状态需分别确认：Automation `status` → Invocation `status` → Session Turn 终态。

### 错误码

| HTTP | 错误类型 / 错误码 | 典型场景 |
| --- | --- | --- |
| `400` | `invalid_request_error` / `invalid_json`、`missing_required_parameter`、`unknown_parameter`、`invalid_type`、`invalid_value` | 请求不合法、缺字段、字段不支持、切换 target 类型 |
| `404` | `not_found_error` / `not_found_error` | Automation / Session / Invocation 不存在、不可见、归属不匹配、游标失效 |
| `404` | `invalid_request_error` / `model_not_found` | 模型不存在或不可用 |
| `409` | `conflict_error` / `conflict_error` | 已完成 `once` 的状态或时间修改、并发冲突 |
| `429` | `rate_limit_error` / `rate_limit_exceeded` | 生效 Automation 达到配额 |
| `500` | `server_error` / `server_error` | 内部或下游错误 |

> **注意**：查询 Invocation 时 HTTP `200` 只表示读取成功，正文中的 `status=failed` 不会把请求变成 HTTP 5xx；错误处理需同时检查 HTTP 状态码和响应体的 `status` / `error` 字段。

## 来源文档

- [Automations](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-automation.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation)
- [创建 Automation](../../raw/_short/openai-compatible-agents-api-automation-create-6778b0159373b8dc.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-create)
- [列出 Automations](../../raw/_short/openai-compatible-agents-api-automation-list-d09341108e70ed9d.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-list)
- [删除 Automation](../../raw/_short/openai-compatible-agents-api-automation-delete-71e59a2250cb673c.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-delete)
- [获取 Automation](../../raw/_short/openai-compatible-agents-api-automation-get-ed009437c5419078.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-get)
- [更新 Automation](../../raw/_short/openai-compatible-agents-api-automation-update-20d469cfc54e68ac.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-update)
- [暂停 Automation](../../raw/_short/openai-compatible-agents-api-automation-pause-a5f9cecb48d0d07b.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-pause)
- [恢复 Automation](../../raw/_short/openai-compatible-agents-api-automation-resume-b5c66feab023e67c.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-resume)
- [Invocations](../../raw/_short/openai-compatible-agents-api-automation-invocati-197fac8227ec25f9.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-invocation)
- [手动创建 Invocation](../../raw/_short/openai-compatible-agents-api-automation-invocati-423bb3cf7874c23f.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-invocation-create)
- [获取 Invocation](../../raw/_short/openai-compatible-agents-api-automation-invocati-4b7c475d78010b02.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-invocation-get)
- [列出 Invocations](../../raw/_short/openai-compatible-agents-api-automation-invocati-e60d97b75ef16118.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-invocation-list)


