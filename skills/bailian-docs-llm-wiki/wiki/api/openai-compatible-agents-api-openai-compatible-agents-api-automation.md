# openai compatible agents api openai compatible agents api automation

Automations 是百炼 OpenAI 兼容 Agents API 中的计划调度能力，用于创建周期（cron）或一次性计划，在触发时向指定 Session 交付输入。每次触发产生一条 Invocation 交付记录，开发者可通过 REST 接口或 OpenAI SDK 管理计划的完整生命周期（创建、查询、更新、暂停、恢复、删除）。本文汇总各接口的参数、状态语义与配额限制，供集成开发参考。

## 功能概览

根据 [Automations](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-automation.md)，该模块包含以下能力：

| 能力 | 接口 |
| --- | --- |
| 创建计划 | `POST /agents/automations` |
| 列出计划 | `GET /agents/automations` |
| 获取计划 | `GET /agents/automations/{automation_id}` |
| 更新计划 | `POST /agents/automations/{automation_id}` |
| 删除计划 | `DELETE /agents/automations/{automation_id}` |
| 暂停 / 恢复 | `POST .../pause`、`POST .../resume` |
| 手动触发 | `POST /agents/automations/{automation_id}/invocations` |
| 列出 / 获取交付记录 | `GET .../invocations`、`GET .../invocations/{invocation_id}` |

两种计划类型：

- **periodic**：五字段 cron（分、时、日、月、星期）+ IANA 时区，如 `"0 9 * * *"` + `Asia/Shanghai`。
- **once**：`run_at` 指定未来时间的 Unix 秒时间戳（不接受毫秒），消费后进入 `completed`。

此外，Agent 配置中声明 `{"tools":[{"type":"automations"}]}` 后，模型可在当前 Session 范围内自行创建和管理计划；工具创建的计划固定指向当前 Session（`existing_session`），`created_by` 返回 `type=agent` 及 `session_id`、`tool_call_id`。

## 核心对象与关键参数

### Automation 对象

详见 [Automations 概览](../../raw/_short/openai-compatible-agents-api-automation-overview-3690a0b95ccb23c1.md)：

| 字段 | 说明 |
| --- | --- |
| `id` | `auto_` 前缀，按不透明字符串使用 |
| `object` | 固定 `agent.automation` |
| `type` | `periodic` / `once`，创建后不可修改 |
| `name` | 展示名称，1–256 字符 |
| `target` | 交付目标配置（见下） |
| `status` | `active` / `paused` / `completed`（仅 once） |
| `expression`、`timezone` | 仅 periodic 返回 |
| `run_at` | 仅 once 返回，Unix 秒 |
| `metadata` | 字符串键值对，省略返回 `{}`，不接受 `null` |
| `created_by` | API 创建为 `{"type":"developer"}`；Agent 工具创建含 session/tool_call 信息 |
| `pause_reason` | 暂停原因，如 `target_session_failed` |

### target 的两种形式

创建时的 `target` 配置（参见 [创建 Automation](../../raw/_short/openai-compatible-agents-api-automation-create-6778b0159373b8dc.md)）：

**existing_session**：向已有 Session 交付通知。

- `session_id`（必填）：当前工作空间中可见的 Session。
- `instructions`（必填）：每次交付的通知内容。通知作为 Automations 输入，不会以普通 user 消息出现在公开消息列表中。

**new_session**：每次触发新建 Session。

- `agent_id` 与内联 `agent` 二选一且必填其一；内联 `agent` 必须显式指定 `model`。
- `environment`（必填）：支持 `none` 和 `openai_hosted`，不支持 `self_hosted`。
- `input`（必填）：初始消息数组，最多 16,384 条，至少含一段非空文本或非空图片 URL；`role` 固定 `user`，`content[].type` 为 `input_text` 或 `input_image`。
- `vault_ids`、`metadata` 可选，省略或 `null` 分别归一化为 `[]` 和 `{}`。

### Invocation 对象

每次触发（定时或手动）生成一条交付记录，`id` 为 `ainv_` 前缀，关键字段：`source`（`manual` / `automation`）、`scheduled_at`（手动为 `null`）、`session_id`、`status`、`skip_reason`、`error`。

## 使用方式

所有请求需携带两个 Header：

```
Authorization: Bearer $DASHSCOPE_API_KEY
OpenAI-Beta: agents=v1
```

创建周期计划（通知已有 Session）：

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
      "instructions": "汇总项目进展。"
    }
  }'
```

成功返回 `201` 和完整 Automation 对象，不会立即启动 Session。也可用 OpenAI Python SDK：

```python
automation = client.beta.agents.automations.create(
    type="periodic",
    name="每日项目进展",
    expression="0 9 * * *",
    timezone="Asia/Shanghai",
    target={"type": "existing_session", "session_id": "sess_xxx",
            "instructions": "汇总项目进展。"},
)
```

手动触发一次交付（不消费 once 的定时机会，暂停期间也可调用）：

```bash
curl -sS -X POST "$BASE_URL/agents/automations/auto_xxx/invocations" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "OpenAI-Beta: agents=v1"
```

### 分页约定

列表接口统一使用游标分页（不使用 `page` / `next_page`）：

- `limit`：默认 20，范围 1–100；`order`：`asc` / `desc`，默认 `desc`。
- `has_more=true` 时，将上一页 `last_id` 作为 `after`，沿用相同的筛选与排序参数。
- 列出 Automations 额外支持 `session_id` 筛选（含 Agent 创建的计划）；列出 Invocations 仅支持上述三个参数。
- `after` 失效可能返回 `404`。

### 更新语义

[更新 Automation](../../raw/_short/openai-compatible-agents-api-automation-update-20d469cfc54e68ac.md) 只修改请求中提供的顶层字段；`target` 和 `metadata` **整体替换**，不做嵌套合并。约束：

- 不能切换 `target.type`（existing_session ↔ new_session）。
- 不得传入 `type`、`status`、`created_by`；未知字段会被拒绝。
- `run_at` 仅在尚未产生定时 invocation 的 once 上可改，且必须在未来，否则返回 `409`。
- Agent 工具创建的计划更新后必须仍指向其创建 Session。

## 状态语义与结果读取

> **注意**：`invocation.status=completed` 只表示 Session 已接受输入，**不代表模型执行完成**；once 的 `completed` 也只表示计划已消费。要获取执行进展和最终结果，需读取 invocation 的 `session_id`，再通过 Session 的事件流、Turn 和 Item 查询。同理，获取 Invocation 返回 HTTP `200` 仅表示读取成功，正文中的 `failed` 不会变成 HTTP 500。

Invocation 状态：`queued`（等待交付）、`completed`（已接受）、`failed`（交付失败或未确认）、`skipped`（本次触发被跳过，公开原因为 `pending_delivery`）。

## 限制和注意事项

- **配额**：每个创建者 UID 跨全部工作空间合计默认最多 1,000 个生效 Automation，只统计 `active` 且未删除的计划；暂停、完成、删除释放额度。创建或恢复超限返回 `429 rate_limit_exceeded`。
- **无幂等**：创建 Automation 和手动创建 Invocation 均不提供请求级去重，重复提交会产生新资源。
- **暂停 / 恢复**：暂停不停止正在执行的 Session，暂停期间仍可手动触发；已 `completed` 的 once 不可暂停或恢复（`409`）。恢复未触发的 once 要求 `run_at` 仍在未来，可先更新再恢复。
- **删除**：删除计划不会删除目标 Session，也不等于取消已交付的 Agent 推理；删除后计划及其 invocation 不再可通过公开接口查询。
- **交付可靠性**：创建时校验目标 Session 可见性，但触发时目标可能已被删除或失败，导致交付失败或计划被暂停（`pause_reason=target_session_failed`）。
- **常见错误码**：`400` 参数不合法 / 未知字段；`404` 资源不存在、不可见或 invocation 归属不匹配（模型不可用为 `invalid_request_error/model_not_found`）；`409` 已消费 once 的修改或并发冲突；`429` 配额；`500` 内部或下游错误。

## 来源文档

- [Automations](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-automation.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation)
- [Automations 概览](../../raw/_short/openai-compatible-agents-api-automation-overview-3690a0b95ccb23c1.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-overview)
- [列出 Automations](../../raw/_short/openai-compatible-agents-api-automation-list-d09341108e70ed9d.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-list)
- [更新 Automation](../../raw/_short/openai-compatible-agents-api-automation-update-20d469cfc54e68ac.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-update)
- [删除 Automation](../../raw/_short/openai-compatible-agents-api-automation-delete-71e59a2250cb673c.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-delete)
- [暂停 Automation](../../raw/_short/openai-compatible-agents-api-automation-pause-a5f9cecb48d0d07b.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-pause)
- [恢复 Automation](../../raw/_short/openai-compatible-agents-api-automation-resume-b5c66feab023e67c.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-resume)
- [Invocations](../../raw/_short/openai-compatible-agents-api-automation-invocati-197fac8227ec25f9.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-invocation)
- [手动创建 Invocation](../../raw/_short/openai-compatible-agents-api-automation-invocati-423bb3cf7874c23f.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-invocation-create)
- [列出 Invocations](../../raw/_short/openai-compatible-agents-api-automation-invocati-e60d97b75ef16118.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-invocation-list)
- [获取 Invocation](../../raw/_short/openai-compatible-agents-api-automation-invocati-4b7c475d78010b02.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-invocation-get)
- [创建 Automation](../../raw/_short/openai-compatible-agents-api-automation-create-6778b0159373b8dc.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-create)
- [获取 Automation](../../raw/_short/openai-compatible-agents-api-automation-get-ed009437c5419078.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-get)


