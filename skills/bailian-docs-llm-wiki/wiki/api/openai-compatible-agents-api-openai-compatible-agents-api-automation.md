# openai compatible agents api openai compatible agents api automation

Automations 是百炼 OpenAI 兼容 Agents API 中的计划调度资源，用于创建周期（cron）或一次性计划，在触发时向指定 Session 交付输入。每次触发产生一条 Invocation 交付记录，开发者可通过 REST 接口或 OpenAI Python SDK 管理计划的完整生命周期（创建、查询、更新、暂停、恢复、删除），并追踪交付结果。

## 核心概念与对象模型

### Automation 对象

Automation 表示一个调度计划，ID 以 `auto_` 为前缀，`object` 固定为 `agent.automation`。关键字段如下（详见 [Automations 概览](../../raw/_short/openai-compatible-agents-api-automation-overview-3690a0b95ccb23c1.md)）：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `id` | string | `auto_` 前缀 |
| `type` | string | `periodic`（周期）或 `once`（一次性），创建后不可修改 |
| `name` | string | 展示名称，1–256 字符 |
| `status` | string | `active` / `paused` / `completed`（仅 once） |
| `expression` / `timezone` | string | 五字段 cron（分、时、日、月、星期）+ IANA 时区，仅 `periodic` |
| `run_at` | integer | 未来时间的 Unix **秒**时间戳，仅 `once` |
| `target` | object | 交付目标配置 |
| `metadata` | object | 字符串键值对，不接受 `null` |
| `created_by` | object | API 创建为 `{"type":"developer"}`；Agent 工具创建含 `session_id` 和 `tool_call_id` |
| `pause_reason` | string / null | 暂停原因，如 `target_session_failed` |

### 状态语义

- **periodic**：`active` ↔ `paused`，无终态。
- **once**：`completed` 表示定时触发机会已消费，**不代表模型执行完成**。
- **Invocation**：`queued`（等待交付）、`completed`（Session 已接受输入）、`failed`（交付失败或未确认）、`skipped`（跳过，公开原因为 `pending_delivery`）。

> **注意**：`invocation.status=completed` 只表示 Session 已接受任务，模型可能仍在执行。需读取返回的 `session_id`，通过 Session 的事件流、Turn 和 Item 获取实际执行进展与最终结果。同理，[获取 Invocation](../../raw/_short/openai-compatible-agents-api-automation-invocati-4b7c475d78010b02.md) 返回 HTTP 200 且正文 `status=failed` 时，不会将查询请求变为 HTTP 500——HTTP 状态码与交付状态是两个维度。

## 交付目标（target）

创建时必须指定两种目标之一，更新时不能切换类型：

### existing_session：通知已有 Session

```json
{
  "type": "existing_session",
  "session_id": "sess_xxx",
  "instructions": "汇总项目进展，并列出需要关注的问题。"
}
```

- 创建时校验 Session 可见性；触发时仍可能因目标被删除而交付失败。
- 通知作为 Automations 输入交付，**不会作为普通 user 消息出现在公开消息列表中**。

### new_session：每次触发新建 Session

- `agent_id`（已保存 Agent）与 `agent`（内联配置，必须显式填写 `model`）**二选一**。
- `environment` 必填，支持 `none` 和 `openai_hosted`；不支持 `self_hosted`。
- `input` 为初始消息数组，最多 16,384 条，至少包含一段非空文本或非空图片 URL；每条消息 `role` 固定为 `user`，`content[].type` 为 `input_text` 或 `input_image`。
- 可选 `vault_ids`、`metadata`。

## API 端点一览

所有请求需携带 `Authorization: Bearer $DASHSCOPE_API_KEY` 和 `OpenAI-Beta: agents=v1` 头。

| 操作 | 方法与路径 | 说明 |
| --- | --- | --- |
| 创建 | `POST /agents/automations` | 返回 201，初始状态 `active`，不立即启动 Session |
| 列出 | `GET /agents/automations` | 游标分页，可按 `session_id` 筛选 |
| 获取 | `GET /agents/automations/{id}` | 删除后不可读取 |
| 更新 | `POST /agents/automations/{id}` | 部分更新，`target`/`metadata` 整体替换 |
| 删除 | `DELETE /agents/automations/{id}` | 停止后续触发，返回 `deleted: true` |
| 暂停 | `POST /agents/automations/{id}/pause` | 不停止正在执行的 Session |
| 恢复 | `POST /agents/automations/{id}/resume` | 恢复定时触发 |
| 手动触发 | `POST /agents/automations/{id}/invocations` | 立即创建一次交付，无请求体 |
| 列出交付 | `GET /agents/automations/{id}/invocations` | 仅列已创建的记录，不枚举未来时间 |
| 获取交付 | `GET /agents/automations/{id}/invocations/{inv_id}` | invocation 必须归属该 Automation |

### 创建示例

周期计划通知已有 Session（详见 [创建 Automation](../../raw/_short/openai-compatible-agents-api-automation-create-6778b0159373b8dc.md)）：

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

使用 OpenAI Python SDK：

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

一次性计划改用 `"type": "once"` 并提供未来的 `run_at`（Unix 秒），不接收 `expression`/`timezone`；`periodic` 则不接收 `run_at`。

### 分页规则

列表接口统一使用游标分页（`limit` 默认 20、范围 1–100；`order` 默认 `desc`；`after` 传上一页 `last_id`），**不使用 `page` 或 `next_page`**。`has_more=true` 时沿用相同筛选条件继续翻页；失效游标可能返回 404。列出 Automations 时 `session_id` 筛选也涵盖 Agent 工具创建的计划。

## Agent 内置 automations 工具

在 Agent 配置中声明 `{"tools":[{"type":"automations"}]}` 后，模型可在当前 Session 范围内自主创建和管理计划。约束：

- 工具创建的计划固定指向当前 Session 的 `existing_session` 目标。
- `created_by` 返回 `type=agent` 及 `session_id`、`tool_call_id`。
- 此类计划更新后必须仍指向其创建 Session。

## 限制与注意事项

1. **配额**：每个创建者 UID 跨全部工作空间合计默认最多 1,000 个生效（`active` 且未删除）的 Automation。暂停、完成、删除释放额度；超限后创建或恢复返回 `429 rate_limit_exceeded`。
2. **无幂等**：创建 Automation 和手动创建 Invocation 均不提供请求级去重，重复提交会产生新资源。
3. **更新语义**：只修改提供的顶层字段；`target` 和 `metadata` 整体替换而非嵌套合并（`metadata: {}` 清空）；不得传入 `type`、`status`、`created_by`；未知字段会被拒绝。
4. **once 的时间约束**：`run_at` 仅在尚未产生定时 invocation 时可修改且必须在未来，否则返回 409；恢复未触发的 once 同样要求 `run_at` 仍在将来（可先更新再恢复）；已 `completed` 的 once 不可暂停或恢复（409）。
5. **暂停 ≠ 停止**：暂停只阻止后续定时触发，不停止正在执行的 Session，且暂停期间仍可手动创建 invocation（见 [暂停 Automation](../../raw/_short/openai-compatible-agents-api-automation-pause-a5f9cecb48d0d07b.md)）。手动触发也不消费 once 的定时机会。
6. **删除边界**：删除计划不会删除目标 Session，也不等于取消已交付的 Agent 推理；删除后计划及其 invocation 不再可通过公开接口查询。
7. **时间单位**：所有时间戳均为 Unix 秒，`run_at` 不能使用毫秒。

## 常见错误码

| HTTP | 错误码 | 典型场景 |
| --- | --- | --- |
| 400 | `invalid_request_error`、`invalid_value`、`unknown_parameter` 等 | 参数不合法、cron 格式错误、切换 target 类型 |
| 404 | `not_found_error` | 资源不存在/不可见、游标失效、invocation 归属不匹配 |
| 404 | `model_not_found` | 内联 agent 的模型不存在或不可用 |
| 409 | `conflict_error` | 已消费 once 的状态/时间修改、并发冲突 |
| 429 | `rate_limit_exceeded` | 生效 Automation 达到配额 |
| 500 | `server_error` | 内部或下游错误 |

## 来源文档

- [创建 Automation](../../raw/_short/openai-compatible-agents-api-automation-create-6778b0159373b8dc.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-create)
- [列出 Automations](../../raw/_short/openai-compatible-agents-api-automation-list-d09341108e70ed9d.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-list)
- [获取 Automation](../../raw/_short/openai-compatible-agents-api-automation-get-ed009437c5419078.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-get)
- [更新 Automation](../../raw/_short/openai-compatible-agents-api-automation-update-20d469cfc54e68ac.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-update)
- [删除 Automation](../../raw/_short/openai-compatible-agents-api-automation-delete-71e59a2250cb673c.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-delete)
- [暂停 Automation](../../raw/_short/openai-compatible-agents-api-automation-pause-a5f9cecb48d0d07b.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-pause)
- [恢复 Automation](../../raw/_short/openai-compatible-agents-api-automation-resume-b5c66feab023e67c.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-resume)
- [Invocations](../../raw/_short/openai-compatible-agents-api-automation-invocati-197fac8227ec25f9.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-invocation)
- [手动创建 Invocation](../../raw/_short/openai-compatible-agents-api-automation-invocati-423bb3cf7874c23f.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-invocation-create)
- [获取 Invocation](../../raw/_short/openai-compatible-agents-api-automation-invocati-4b7c475d78010b02.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-invocation-get)
- [Automations](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-automation.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation)
- [Automations 概览](../../raw/_short/openai-compatible-agents-api-automation-overview-3690a0b95ccb23c1.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-overview)
- [列出 Invocations](../../raw/_short/openai-compatible-agents-api-automation-invocati-e60d97b75ef16118.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-invocation-list)


