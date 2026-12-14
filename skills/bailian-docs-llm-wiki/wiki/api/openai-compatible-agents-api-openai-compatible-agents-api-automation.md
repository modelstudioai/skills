# openai compatible agents api openai compatible agents api automation

OpenAI Compatible Agents API 的 Automations 功能允许开发者创建周期性或一次性计划，并在触发时向指定的 Session 交付输入。该机制支持通过 API 直接管理自动化任务，也允许 Agent 在运行时动态创建和管理自身的定时任务，从而实现复杂的异步工作流编排。

## 核心概念与对象模型

Automations 系统主要由两个核心对象构成：**Automation**（计划配置）和 **Invocation**（执行记录）。

### Automation 对象
代表一个具体的调度计划，包含以下关键字段：
*   `id`: 以 `auto_` 为前缀的唯一标识符。
*   `type`: 计划类型，分为 `periodic`（周期）和 `once`（一次性）。
*   `status`: 当前状态，包括 `active`、`paused` 和 `completed`。
*   `target`: 定义任务交付的目标，可以是已有的 Session (`existing_session`) 或新建的 Session (`new_session`)。
*   `expression` / `timezone`: 仅用于 `periodic` 类型，分别表示五字段 Cron 表达式和 IANA 时区。
*   `run_at`: 仅用于 `once` 类型，表示未来的 Unix 秒时间戳。

详细的状态流转和字段定义请参考 [Automations 概览](../../raw/_short/openai-compatible-agents-api-automation-overview-3690a0b95ccb23c1.md)。

### Invocation 对象
代表一次具体的触发尝试，无论是由定时器自动触发还是手动调用。
*   `id`: 以 `ainv_` 为前缀。
*   `source`: 触发来源，标记为 `manual`（手动）或 `automation`（定时）。
*   `status`: 交付状态，包括 `queued`、`completed`、`failed` 和 `skipped`。
*   `session_id`: 实际接收输入的 Session ID。

> **注意**：`invocation.status=completed` 仅表示 Session 已接受输入，并不代表模型推理已完成。开发者需通过关联的 `session_id` 查询 Session 的事件流来获取最终执行结果。

## 关键参数与配置

### 计划类型约束
*   **Periodic**: 必须提供 `expression` (Cron) 和 `timezone`。不支持 `run_at`。
*   **Once**: 必须提供 `run_at` (未来时间的 Unix 秒)。不支持 `expression` 或 `timezone`。

### Target 配置
Target 决定了任务执行的环境和上下文：

1.  **Existing Session**:
    *   `type`: `existing_session`
    *   `session_id`: 目标 Session ID。
    *   `instructions`: 每次触发时注入的通知内容。
    *   *限制*: 通知作为 Automations 输入，不会出现在公开的 User 消息列表中。

2.  **New Session**:
    *   `type`: `new_session`
    *   `agent_id` 或 `agent`: 二选一。若使用内联 `agent` 配置，必须显式指定 `model`。
    *   `environment`: 运行环境，支持 `none` 和 `openai_hosted`。**注意**：`self_hosted` 目前不支持。
    *   `input`: 初始消息数组，至少包含一段非空文本或图片 URL。

关于如何构建合法的请求体及示例代码，请参阅 [创建 Automation](../../raw/_short/openai-compatible-agents-api-automation-create-6778b0159373b8dc.md)。

## 使用方式

所有接口均需携带 Header: `Authorization: Bearer <API_KEY>` 和 `OpenAI-Beta: agents=v1`。

### 1. 生命周期管理

| 操作 | HTTP 方法 | 端点 | 说明 |
| :--- | :--- | :--- | :--- |
| **创建** | POST | `/agents/automations` | 返回 `201`。相同请求再次提交会创建新计划，无幂等性。 |
| **列出** | GET | `/agents/automations` | 支持游标分页 (`after`, `limit`) 和按 `session_id` 筛选。 |
| **获取** | GET | `/agents/automations/{id}` | 返回完整 Automation 对象。 |
| **更新** | POST | `/agents/automations/{id}` | 仅修改提供的顶层字段。`target` 和 `metadata` 整体替换。不能切换 `target.type`。 |
| **删除** | DELETE | `/agents/automations/{id}` | 停止后续触发，但不删除目标 Session，也不取消已交付的任务。 |
| **暂停** | POST | `/agents/automations/{id}/pause` | 暂停定时触发，但允许手动创建 Invocation。 |
| **恢复** | POST | `/agents/automations/{id}/resume` | 恢复定时触发。对于 `once` 类型，要求 `run_at` 仍在将来。 |

更多 CRUD 细节可参考 [列出 Automations](../../raw/_short/openai-compatible-agents-api-automation-list-d09341108e70ed9d.md) 和 [更新 Automation](../../raw/_short/openai-compatible-agents-api-automation-update-20d469cfc54e68ac.md)。

### 2. 手动触发 (Invocations)

即使计划处于 `paused` 状态，也可以立即触发一次执行：

```bash
curl -sS -X POST "$BASE_URL/agents/automations/auto_xxx/invocations" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "OpenAI-Beta: agents=v1"
```

此操作创建一个新的 Invocation 记录，不影响原计划的调度逻辑。详见 [手动创建 Invocation](../../raw/_short/openai-compatible-agents-api-automation-invocati-423bb3cf7874c23f.md)。

### 3. Agent 自主管理

如果在 Agent 配置中声明了 `{"tools":[{"type":"automations"}]}`，模型可以在当前 Session 范围内自主创建、更新或删除计划。
*   Agent 创建的计划固定指向当前 Session (`existing_session`)。
*   `created_by` 字段将标记为 `{"type":"agent", ...}`，包含源 Session ID 和 Tool Call ID。

## 限制与注意事项

1.  **配额限制**：每个创建者 UID 在所有工作空间中默认最多拥有 **1,000** 个生效（`active` 且未删除）的 Automation。达到上限后，创建或恢复操作将返回 `429 rate_limit_exceeded`。暂停、完成或删除会释放额度。
2.  **不可变性**：
    *   `type` (`periodic` vs `once`) 创建后不可修改。
    *   `target.type` (`existing_session` vs `new_session`) 更新时不可切换。
    *   已产生定时 Invocation 的 `once` 计划，其 `run_at` 不可再修改（返回 `409`）。
3.  **错误处理**：
    *   `400`: 参数非法、缺少必填项或未知字段。
    *   `404`: 资源不存在或不可见（包括无效的游标）。
    *   `409`: 并发冲突、对已完成的一次性计划进行修改、或恢复已过期的 `once` 计划。
    *   `500`: 内部服务错误。
4.  **数据一致性**：删除 Automation 不会级联删除相关的 Session 或历史 Invocation 记录，但这些资源将无法通过公开接口查询。

## 来源文档

- [Automations](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-automation.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation)
- [Automations 概览](../../raw/_short/openai-compatible-agents-api-automation-overview-3690a0b95ccb23c1.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-overview)
- [创建 Automation](../../raw/_short/openai-compatible-agents-api-automation-create-6778b0159373b8dc.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-create)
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


