# openai compatible agents api openai compatible agents api automation

Automations 是 OpenAI 兼容 Agents API 中的定时计划资源：创建 `periodic`（cron 周期）或 `once`（一次性）计划，到点时向指定 Session 交付一段输入，或新建 Session 执行任务。每次触发都会生成一条 Invocation（交付记录），交付成功与模型执行完成是两件独立的事。本文汇总计划与 Invocation 的接口、参数、状态语义、配额与错误码。

## 资源模型

| 资源 | ID 前缀 | `object` | 说明 |
| --- | --- | --- | --- |
| Automation | `auto_` | `agent.automation` | 计划本体，保存调度配置与交付目标 |
| Invocation | `ainv_` | `agent.automation.invocation` | 一次交付记录，含 `session_id`、`status` |
| 删除响应 | `auto_` | `agent.automation.deleted` | `{"id":..., "deleted": true}` |

计划类型与调度字段（详见 [Automations 概览](../../raw/_short/openai-compatible-agents-api-automation-overview-3690a0b95ccb23c1.md)）：

- `periodic`：必填 `expression`（五字段 cron：分 时 日 月 星期）+ `timezone`（IANA，如 `Asia/Shanghai`），不接收 `run_at`。
- `once`：必填 `run_at`（未来时间的 Unix **秒**，不能用毫秒），不接收 `expression` / `timezone`。
- `type` 创建后不可修改。

交付目标 `target` 有两种，创建后**不可互相切换**：

- `existing_session`：`session_id` + `instructions`。通知作为 Automations 输入交付，不会作为普通 user 消息出现在公开消息列表中。
- `new_session`：`agent_id` 与内联 `agent`（必须显式写 `model`）二选一且只能给一个；`environment` 必填（支持 `none`、`openai_hosted`，不支持 `self_hosted`）；`input` 必填，最多 16,384 条消息，`role` 固定 `user`，`content[].type` 为 `input_text` 或 `input_image`，至少含一段非空文本或一个非空图片 URL；可选 `vault_ids`、`metadata`。

Agent 侧也可自助管理计划：在 Agent 配置中声明 `{"tools":[{"type":"automations"}]}` 后，模型可在当前 Session 范围内创建/查询/更新/暂停/恢复/删除计划。工具创建的计划固定为当前 Session 的 `existing_session` 目标，`created_by` 返回 `type=agent` 及 `session_id`、`tool_call_id`；API 创建的为 `{"type":"developer"}`。

## 接口一览

所有请求需带 `Authorization: Bearer $DASHSCOPE_API_KEY` 与 `OpenAI-Beta: agents=v1`。

| 操作 | 方法与路径 | 成功码 |
| --- | --- | --- |
| 创建计划 | `POST /agents/automations` | 201 |
| 列出计划 | `GET /agents/automations` | 200 |
| 获取计划 | `GET /agents/automations/{automation_id}` | 200 |
| 更新计划 | `POST /agents/automations/{automation_id}` | 200 |
| 删除计划 | `DELETE /agents/automations/{automation_id}` | 200 |
| 暂停 / 恢复 | `POST .../{automation_id}/pause`、`.../resume` | 200 |
| 手动触发 | `POST /agents/automations/{automation_id}/invocations` | 200 |
| 列出交付记录 | `GET /agents/automations/{automation_id}/invocations` | 200 |
| 获取交付记录 | `GET .../{automation_id}/invocations/{invocation_id}` | 200 |

暂停、恢复、手动触发、获取、删除接口均无请求体和 Query 参数。

## 关键参数

### 创建（创建 Automation）

| 参数 | 类型 | 必填 | 约束 |
| --- | --- | --- | --- |
| `type` | string | 是 | `periodic` / `once`，不可改 |
| `name` | string | 是 | 1–256 字符 |
| `target` | object | 是 | 见上文两种目标 |
| `metadata` | object | 否 | 字符串键值对；省略返回 `{}`，不接受 `null` |
| `expression` | string | periodic 必填 | 五字段 cron，1–256 字符 |
| `timezone` | string | periodic 必填 | IANA 时区，1–256 字符 |
| `run_at` | integer | once 必填 | 未来 Unix 秒 |

创建成功即 `active`，但**不会立即启动 Session**；无请求级幂等，重复提交会创建新计划。未知字段会被拒绝。

### 更新（更新 Automation）

- 只修改请求中出现的顶层字段；`target` 与 `metadata` **整体替换**，不做嵌套合并（`metadata: {}` 即清空）。
- `target` 必须保持原 `target.type`；Agent 工具创建的计划更新后必须仍指向其创建 Session。
- `expression` / `timezone` 仅 `periodic` 可改；`run_at` 仅**尚未产生定时 invocation** 的 `once` 可改，且必须在未来，否则 `409`。
- 不得传入 `type`、`status`、`created_by`。

### 分页

列表接口统一使用游标分页，不使用 `page` / `next_page`：

- `limit`：默认 20，范围 1–100；`order`：`asc` / `desc`，默认 `desc`；`after`：上一页 `last_id`，不含游标项。
- 计划列表额外支持 `session_id`（筛选 `existing_session` 目标，含 Agent 创建的计划）；Invocation 列表**只支持** `limit`、`order`、`after`。
- 响应信封：`object=list`、`data`、`first_id`、`last_id`、`has_more`。`has_more=true` 时用 `last_id` 作为 `after`，并沿用相同的 `order` 与筛选条件。
- `after` 必须指向当前可见集合中的有效资源，失效游标返回 `404`。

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

周期计划，每次新建 Session（内联 Agent）：

```json
{
  "type": "periodic",
  "name": "每日新建会话生成报告",
  "expression": "0 9 * * *",
  "timezone": "Asia/Shanghai",
  "target": {
    "type": "new_session",
    "agent": {"model": "<your-model>", "instructions": "简洁输出项目报告。"},
    "environment": {"type": "none"},
    "input": [
      {"role": "user", "content": [{"type": "input_text", "text": "生成今日项目报告。"}]}
    ]
  }
}
```

> **注意**：[创建 Automation](../../raw/_short/openai-compatible-agents-api-automation-create-6778b0159373b8dc.md) 的示例中 `model` 写作 `qwen3.8-max`，该名称仅作占位示意，请替换为当前工作空间实际可用的模型 ID；模型不存在或不可用会返回 `404 model_not_found`。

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

手动触发一次并跟踪结果（[手动创建 Invocation](../../raw/_short/openai-compatible-agents-api-automation-invocati-423bb3cf7874c23f.md)）：

```bash
curl -sS -X POST "$BASE_URL/agents/automations/auto_xxx/invocations" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "OpenAI-Beta: agents/v1"
```

> **注意**：上一示例中的 Beta 头应为 `OpenAI-Beta: agents=v1`（等号），与其余接口保持一致。

手动触发不改变原计划、不消费 `once` 的定时触发机会，暂停期间也可调用；每次请求都产生新 invocation，无自动去重。返回的 `status` 可能已是 `completed` 或 `failed`。

## 状态与交付语义

| 对象 | 状态 | 含义 |
| --- | --- | --- |
| periodic Automation | `active` / `paused` | 启用或暂停后续定时触发 |
| once Automation | `active` / `paused` / `completed` | `completed` 表示一次性计划已消费，**不代表模型完成** |
| Invocation | `queued` | 等待交付，或尚未获得交付终态 |
| Invocation | `completed` | Session 已接受输入或通知，模型可能仍在执行 |
| Invocation | `failed` | 交付失败或交付未确认，见 `error.code` / `error.message` |
| Invocation | `skipped` | 本次触发被跳过，公开原因为 `pending_delivery` |

跟踪执行结果的正确姿势：读取 invocation 的 `session_id`，再通过 Session 的事件流、Turn 和 Item 获取进展与最终输出。Invocation 列表只列出**已创建**的交付记录，不枚举未来的计划时间。

生命周期操作要点：

- 暂停：只停后续定时触发，不停止正在执行的 Session；暂停期间仍可手动创建 invocation。已 `completed` 的 once 暂停返回 `409`。
- 恢复：尚未产生定时 invocation 的 once，要求 `run_at` 仍在将来，否则 `409`；可先更新为将来时间再恢复。已 `completed` 的 once 不可恢复。
- 删除：停止后续触发，但**不删除目标 Session**，也不等于取消已交付的 Agent 推理；删除后计划及其 invocation 不再通过公开接口查询（`GET` 返回 `404`）。
- 查询 invocation 时两个路径 ID 都必填且必须归属匹配；HTTP 200 只代表读取成功，正文中的 `failed` 不会变成 HTTP 500。

> **注意**：[Automations 概览](../../raw/_short/openai-compatible-agents-api-automation-overview-3690a0b95ccb23c1.md) 的状态表只给 periodic 列出 `active` / `paused`，而获取、更新、暂停、恢复等接口文档统一把 `status` 描述为 `active` / `paused` / `completed`。实现上应按类型区分：`completed` 只对 `once` 有意义，客户端仍建议对三种取值都做兼容处理。

## 配额与限制

- 每个创建者 UID 在**全部工作空间合计**默认最多 1,000 个生效 Automation；只统计 `active` 且未删除的计划，暂停、完成、删除都会释放额度。
- 达到上限后创建或恢复返回 `429 rate_limit_exceeded`。
- `name`、`expression`、`timezone` 均为 1–256 字符；`target.input` 最多 16,384 条消息。
- `run_at` 只接受 Unix 秒且必须在未来；`metadata` 不接受 `null`。
- `environment` 不支持 `self_hosted`；`agent_id` 与 `agent` 互斥且必选其一。
- 创建时校验目标 Session 可见性，但触发时目标仍可能已被删除或失败，导致交付 `failed`（计划可能带 `pause_reason=target_session_failed`）。

## 错误码

| HTTP | 错误类型 / 错误码 | 典型场景 |
| --- | --- | --- |
| 400 | `invalid_request_error` / `invalid_json`、`missing_required_parameter`、`unknown_parameter`、`invalid_type`、`invalid_value` | 请求不合法、缺字段、未知字段、切换 `target.type`、分页参数非法 |
| 404 | `not_found_error` / `not_found_error` | Automation / Session / Invocation 不存在或不可见、归属不匹配、`after` 游标失效 |
| 404 | `invalid_request_error` / `model_not_found` | 模型不存在或不可用 |
| 409 | `conflict_error` / `conflict_error` | 已消费 once 的状态或 `run_at` 修改、`run_at` 已过期、并发冲突 |
| 429 | `rate_limit_error` / `rate_limit_exceeded` | 生效 Automation 达到配额（创建、恢复） |
| 500 | `server_error` / `server_error` | 内部或下游错误 |

> **注意**：`model_not_found` 的 HTTP 状态码为 `404`，但错误类型是 `invalid_request_error` 而非 `not_found_error`；按 `error.code` 而非仅按 HTTP 码分支处理更稳妥。此外各接口文档的错误码表为子集（如列表接口未列 `429`），完整集合以概览为准。

## 来源文档

- [Automations 概览](../../raw/_short/openai-compatible-agents-api-automation-overview-3690a0b95ccb23c1.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-overview)
- [列出 Automations](../../raw/_short/openai-compatible-agents-api-automation-list-d09341108e70ed9d.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-list)
- [获取 Automation](../../raw/_short/openai-compatible-agents-api-automation-get-ed009437c5419078.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-get)
- [更新 Automation](../../raw/_short/openai-compatible-agents-api-automation-update-20d469cfc54e68ac.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-update)
- [删除 Automation](../../raw/_short/openai-compatible-agents-api-automation-delete-71e59a2250cb673c.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-delete)
- [暂停 Automation](../../raw/_short/openai-compatible-agents-api-automation-pause-a5f9cecb48d0d07b.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-pause)
- [恢复 Automation](../../raw/_short/openai-compatible-agents-api-automation-resume-b5c66feab023e67c.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-resume)
- [Invocations](../../raw/_short/openai-compatible-agents-api-automation-invocati-197fac8227ec25f9.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-invocation)
- [手动创建 Invocation](../../raw/_short/openai-compatible-agents-api-automation-invocati-423bb3cf7874c23f.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-invocation-create)
- [列出 Invocations](../../raw/_short/openai-compatible-agents-api-automation-invocati-e60d97b75ef16118.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-invocation-list)
- [获取 Invocation](../../raw/_short/openai-compatible-agents-api-automation-invocati-4b7c475d78010b02.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-invocation-get)
- [Automations](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-automation.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation)
- [创建 Automation](../../raw/_short/openai-compatible-agents-api-automation-create-6778b0159373b8dc.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-create)


