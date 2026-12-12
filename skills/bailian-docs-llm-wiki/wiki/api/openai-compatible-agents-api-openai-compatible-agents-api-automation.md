# openai compatible agents api openai compatible agents api automation

Automations 是 OpenAI 兼容 Agents API 中的计划任务能力：保存一个周期（`periodic`）或一次性（`once`）计划，触发时把输入交付给已有 Session 或新建 Session。每次交付产生一条 Invocation 记录，用于追踪交付结果；模型的实际执行进展需通过 Session 的事件流、Turn 和 Item 读取。本文汇总接口清单、关键参数、状态语义与配额限制，接口总入口见 [Automations](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-automation.md)。

## 能力范围

- **两种计划类型**：`periodic`（五字段 cron + IANA 时区）、`once`（未来时间的 Unix 秒时间戳）。`type` 创建后不可修改。
- **两种交付目标**：
  - `existing_session`：向当前工作空间中已存在且有权限的 Session 交付 `instructions` 通知；
  - `new_session`：每次触发新建 Session，需指定 Agent（`agent_id` 或内联 `agent`）、`environment` 和初始 `input`。
- **生命周期管理**：创建、列出、获取、更新、删除、暂停、恢复。
- **交付记录（Invocations）**：手动触发、分页列出、单条获取。
- **Agent 工具**：Agent 配置中声明 `{"tools":[{"type":"automations"}]}` 后，模型可在当前 Session 范围内创建/获取/列出/更新/暂停/恢复/删除计划；工具创建的计划固定为当前 Session 的 `existing_session` 目标，`created_by` 返回 `type=agent` 及 `session_id`、`tool_call_id`。

## 接口清单

所有请求需带 `Authorization: Bearer $DASHSCOPE_API_KEY` 和 `OpenAI-Beta: agents=v1`。

| 操作 | 方法与路径 | 成功状态 |
| --- | --- | --- |
| 创建 Automation | `POST /agents/automations` | `201` + Automation 对象 |
| 列出 Automations | `GET /agents/automations` | `200` + list 信封 |
| 获取 Automation | `GET /agents/automations/{automation_id}` | `200` |
| 更新 Automation | `POST /agents/automations/{automation_id}` | `200` |
| 删除 Automation | `DELETE /agents/automations/{automation_id}` | `200` + `agent.automation.deleted` |
| 暂停 | `POST /agents/automations/{automation_id}/pause` | `200`，`status=paused` |
| 恢复 | `POST /agents/automations/{automation_id}/resume` | `200`，`status=active` |
| 手动创建 Invocation | `POST /agents/automations/{automation_id}/invocations` | Invocation 对象 |
| 列出 Invocations | `GET /agents/automations/{automation_id}/invocations` | `200` + list 信封 |
| 获取 Invocation | `GET /agents/automations/{automation_id}/invocations/{invocation_id}` | `200` |

注意：更新使用 `POST`（非 PATCH/PUT）；暂停、恢复、手动触发均无请求体和 Query 参数。

## 关键参数

### 创建请求体

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `type` | string | 必填，`periodic` / `once`，创建后不可改 |
| `name` | string | 必填，1–256 字符 |
| `target` | object | 必填，交付目标 |
| `metadata` | object | 可选，字符串键值对；省略返回 `{}`，不接受 `null` |
| `expression` | string | `periodic` 必填，五字段 cron（分 时 日 月 星期），1–256 字符 |
| `timezone` | string | `periodic` 必填，IANA 时区，如 `Asia/Shanghai` |
| `run_at` | integer | `once` 必填，未来时间的 Unix **秒**（不能用毫秒） |

`periodic` 不接收 `run_at`；`once` 不接收 `expression`/`timezone`；未知字段会被拒绝（创建与更新均如此）。

### target：existing_session

- `target.type` = `existing_session`
- `target.session_id`：当前工作空间中可见的 Session
- `target.instructions`：每次交付的通知内容

创建时校验 Session 可见性，但触发时目标可能已被删除或失败。该通知作为 Automations 输入，**不会**作为普通 user 消息出现在公开消息列表中。

### target：new_session

- `target.type` = `new_session`
- `target.agent_id` 与 `target.agent` **必须且只能提供一个**；内联 `agent` 必须显式填写 `model`
- `target.environment`：必填，支持 `none`、`openai_hosted`；**不支持 `self_hosted`**
- `target.input`：必填数组，最多 16,384 条；至少含一段非空文本或一个非空图片 URL；每条 `role` 固定 `user`，`content[].type` 为 `input_text` 或 `input_image`
- `target.vault_ids`：可选，省略或 `null` 返回 `[]`
- `target.metadata`：可选，省略或 `null` 返回 `{}`

### 更新语义

只修改请求中提供的顶层字段；`target` 和 `metadata` **整体替换**，不做嵌套合并（`metadata: {}` 即清空）。`target` 必须保持原 `target.type`，不能在 `existing_session` 与 `new_session` 之间切换。不得传入 `type`、`status`、`created_by`。`expression`/`timezone` 仅 `periodic` 可改；`run_at` 仅尚未产生定时 invocation 的 `once` 可改且必须在未来。Agent 工具创建的计划更新后必须仍指向其创建 Session。详见 [更新 Automation](../../raw/_short/openai-compatible-agents-api-automation-update-20d469cfc54e68ac.md)。

### 分页参数

列表接口使用游标分页，**不支持 `page` / `next_page`**：

- `limit`：默认 20，范围 1–100
- `order`：`asc` / `desc`，默认 `desc`
- `after`：上一页 `last_id`，不含游标项；失效游标可能返回 `404`
- Automations 列表额外支持 `session_id`（筛选 `existing_session` 目标，含 Agent 创建的计划）；Invocations 列表**只支持** `limit`、`order`、`after`

翻页时保持相同的 `order`（及 `session_id` / `automation_id`），`has_more=true` 时把 `last_id` 作为 `after`。

## 使用方式

周期计划 + 已有 Session（详见 [创建 Automation](../../raw/_short/openai-compatible-agents-api-automation-create-6778b0159373b8dc.md)）：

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

周期计划 + 每次新建 Session：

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
      "agent": {"model": "<your-model>", "instructions": "简洁输出项目报告。"},
      "environment": {"type": "none"},
      "input": [
        {"role": "user", "content": [{"type": "input_text", "text": "生成今日项目报告。"}]}
      ]
    }
  }'
```

> **注意**：原始创建文档示例中的模型名为 `qwen3.8-max`，与百炼常见模型命名不一致，疑为笔误。请以控制台/模型列表中实际可用的模型 ID 为准；模型不存在或不可用会返回 `404 invalid_request_error / model_not_found`。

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

一次性计划把 `type` 改为 `once`，用 `run_at`（未来 Unix 秒）替换 `expression`/`timezone`。手动补触发一次：

```bash
curl -sS -X POST "$BASE_URL/agents/automations/auto_xxx/invocations" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "OpenAI-Beta: agents=v1"
```

## 对象与状态语义

### Automation 对象（`object=agent.automation`，ID 前缀 `auto_`）

`id`、`object`、`type`、`created_at`（Unix 秒）、`name`、`metadata`、`created_by`、`target`、`status`、`pause_reason`；`expression`/`timezone` 仅 `periodic` 返回，`run_at` 仅 `once` 返回。`created_by`：API 创建为 `{"type":"developer"}`，Agent 工具创建为 `{"type":"agent","session_id":"...","tool_call_id":"..."}`。`pause_reason` 例如 `target_session_failed`。

### Invocation 对象（`object=agent.automation.invocation`，ID 前缀 `ainv_`）

`id`、`object`、`automation_id`、`created_at`、`source`、`scheduled_at`、`session_id`、`status`、`skip_reason`、`error`。`source` 手动为 `{"type":"manual"}`（此时 `scheduled_at=null`），定时为 `{"type":"automation","automation":{...}}`。

### 状态

| 对象 | 状态 | 含义 |
| --- | --- | --- |
| periodic Automation | `active` / `paused` | 启用或暂停后续定时触发 |
| once Automation | `active` / `paused` / `completed` | `completed` 表示一次性计划已消费，**不代表模型完成** |
| invocation | `queued` | 等待交付，或尚未获得交付终态 |
| invocation | `completed` | Session 已接受输入或通知；模型可能仍在执行 |
| invocation | `failed` | 交付失败或交付未确认 |
| invocation | `skipped` | 本次触发被跳过，公开原因为 `pending_delivery` |

> **注意**：`invocation.status=completed` 仅表示 Session 已接受任务，不等于推理完成。请取 `session_id` 后通过 Session 的事件流、Turn、Item 获取执行进展与最终结果。另外，[Automations 概览](../../raw/_short/openai-compatible-agents-api-automation-overview-3690a0b95ccb23c1.md) 的状态表按类型区分（periodic 只有 `active`/`paused`），而各接口的响应字段说明统一列出 `active`/`paused`/`completed`，实际取值应以计划类型为准。

## 配额与限制

- **配额**：每个创建者 UID 在全部工作空间合计默认最多 1,000 个生效 Automation，仅统计 `active` 且未删除的计划；暂停、完成、删除会释放额度。超限时创建或恢复返回 `429 rate_limit_exceeded`。
- **无幂等**：创建 Automation 与手动创建 Invocation 均不提供请求级幂等/去重，重复提交会产生新资源。
- **创建不立即执行**：创建成功仅保存 `active` 计划，不会立即启动 Session。
- **暂停/删除的边界**：暂停只停后续定时触发，不停止正在执行的 Session，暂停期间仍可手动创建 invocation；删除停止后续触发，但不删除目标 Session，也不等于取消已交付的 Agent 推理。删除后计划及其 invocation 不再可通过公开接口查询（`GET` 返回 `404`）。
- **once 的时间约束**：已产生定时 invocation 后修改 `run_at` 返回 `409`；已 `completed` 的 once 不可暂停/恢复/修改（`409`）；尚未产生定时 invocation 的 once 恢复时要求 `run_at` 仍在未来，可先更新为未来时间再恢复。
- **手动 invocation** 不改变原计划、不消费 once 的定时触发机会；返回的 `status` 可能已是 `completed` 或 `failed`。
- **列表语义**：Invocations 列表只列出已创建的交付记录，不枚举未来的计划时间。
- **HTTP 与业务状态解耦**：获取 Invocation 返回 `200` 只代表读取成功，正文中的 `failed` 不会变成 HTTP 500。

## 错误码

| HTTP | 错误类型 / 错误码 | 典型场景 |
| --- | --- | --- |
| `400` | `invalid_request_error` / `invalid_json`、`missing_required_parameter`、`unknown_parameter`、`invalid_type`、`invalid_value` | 请求不合法、缺字段、未知字段、cron/时间格式错误、切换 target 类型、分页参数不合法 |
| `404` | `not_found_error` / `not_found_error` | Automation / Session / Invocation 不存在或不可见、归属不匹配、`after` 游标失效 |
| `404` | `invalid_request_error` / `model_not_found` | 模型不存在或不可用 |
| `409` | `conflict_error` / `conflict_error` | 已消费 once 的状态或时间修改、生命周期冲突、并发冲突 |
| `429` | `rate_limit_error` / `rate_limit_exceeded` | 生效 Automation 达到配额 |
| `500` | `server_error` / `server_error` | 内部或下游错误 |

> **注意**：概览中配额段落写作 `429 rate_limit_exceeded`，而错误码表明确错误类型为 `rate_limit_error`、错误码为 `rate_limit_exceeded`；解析时应读取 `error.type` 与 `error.code` 两个字段。此外，创建接口文档的 `400` 错误码列表比概览简略（仅 `invalid_request_error`、`invalid_value`），实际可能返回概览中列出的细分错误码，客户端不要对错误码做穷举式硬编码。

## 排查建议

1. 计划未触发：先 `GET` 计划确认 `status` 与 `pause_reason`（如 `target_session_failed`），再列出 Invocations 查看 `status`、`skip_reason`、`error`。
2. 出现 `skipped` + `pending_delivery`：上一次交付尚未确认，本次触发被跳过，属预期行为。
3. 创建/恢复报 `429`：清理或暂停不再需要的 `active` 计划以释放配额。
4. 更新报 `400`：检查是否切换了 `target.type`、传入了 `type`/`status`/`created_by`，或 `target`/`metadata` 未整体提供。

更多细节参见 [Invocations](../../raw/_short/openai-compatible-agents-api-automation-invocati-197fac8227ec25f9.md)、[暂停 Automation](../../raw/_short/openai-compatible-agents-api-automation-pause-a5f9cecb48d0d07b.md) 与 [恢复 Automation](../../raw/_short/openai-compatible-agents-api-automation-resume-b5c66feab023e67c.md)。

## 来源文档

- [Automations](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-automation.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation)
- [Automations 概览](../../raw/_short/openai-compatible-agents-api-automation-overview-3690a0b95ccb23c1.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-overview)
- [创建 Automation](../../raw/_short/openai-compatible-agents-api-automation-create-6778b0159373b8dc.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-create)
- [获取 Automation](../../raw/_short/openai-compatible-agents-api-automation-get-ed009437c5419078.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-get)
- [列出 Automations](../../raw/_short/openai-compatible-agents-api-automation-list-d09341108e70ed9d.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-list)
- [更新 Automation](../../raw/_short/openai-compatible-agents-api-automation-update-20d469cfc54e68ac.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-update)
- [删除 Automation](../../raw/_short/openai-compatible-agents-api-automation-delete-71e59a2250cb673c.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-delete)
- [恢复 Automation](../../raw/_short/openai-compatible-agents-api-automation-resume-b5c66feab023e67c.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-resume)
- [Invocations](../../raw/_short/openai-compatible-agents-api-automation-invocati-197fac8227ec25f9.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-invocation)
- [手动创建 Invocation](../../raw/_short/openai-compatible-agents-api-automation-invocati-423bb3cf7874c23f.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-invocation-create)
- [列出 Invocations](../../raw/_short/openai-compatible-agents-api-automation-invocati-e60d97b75ef16118.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-invocation-list)
- [获取 Invocation](../../raw/_short/openai-compatible-agents-api-automation-invocati-4b7c475d78010b02.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-invocation-get)
- [暂停 Automation](../../raw/_short/openai-compatible-agents-api-automation-pause-a5f9cecb48d0d07b.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-pause)


