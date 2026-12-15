# openai compatible agents api openai compatible agents api automation

百炼平台的 OpenAI Compatible Agents API 提供了 Automations 功能，允许开发者创建周期性或一次性计划，并在触发时自动向指定 Session 交付输入指令。该机制支持通过 API 直接管理自动化任务，也允许 Agent 在运行时动态创建和管理自身的定时任务，从而实现复杂的异步工作流编排。

## 核心概念与对象模型

Automations 系统主要由两个核心对象构成：**Automation**（计划配置）和 **Invocation**（执行记录）。理解这两者的状态流转是正确使用 API 的关键。

### Automation 对象
Automation 代表一个具体的调度计划，ID 以 `auto_` 前缀开头。其关键字段包括：
*   **type**: `periodic`（周期）或 `once`（一次性）。
*   **status**: `active`（启用）、`paused`（暂停）或 `completed`（已完成，仅针对 once）。
*   **target**: 定义任务交付的目标，可以是已有的 Session (`existing_session`) 或新建的 Session (`new_session`)。
*   **schedule**: 对于 `periodic` 类型，使用五字段 cron 表达式 (`expression`) 和 IANA 时区 (`timezone`)；对于 `once` 类型，使用 Unix 秒时间戳 (`run_at`)。

详细的状态定义和对象字段说明请参考 [Automations 概览](../../raw/_short/openai-compatible-agents-api-automation-overview-3690a0b95ccb23c1.md)。

### Invocation 对象
每次计划触发（无论是定时还是手动）都会生成一个 Invocation 记录，ID 以 `ainv_` 前缀开头。它记录了交付的具体结果和关联的 Session ID。
*   **status**: `queued`（等待交付）、`completed`（Session 已接受输入）、`failed`（交付失败）或 `skipped`（被跳过）。
*   **注意**：`invocation.status=completed` 仅表示消息已成功投递给 Session，并不代表模型推理已结束。开发者需通过返回的 `session_id` 进一步查询 Session 的事件流来获取最终执行结果。

## 关键参数与配置

### 创建计划 (Create)
调用 `POST /agents/automations` 创建计划时，必须根据 `type` 提供正确的调度参数：
*   **Periodic**: 必填 `expression` (cron) 和 `timezone`。不支持 `run_at`。
*   **Once**: 必填 `run_at` (Unix 秒)。不支持 `expression` 或 `timezone`。

目标配置 (`target`) 决定了任务如何执行：
1.  **Existing Session**: 需指定 `session_id` 和 `instructions`。通知内容作为系统级输入注入，不会出现在普通用户消息列表中。
2.  **New Session**: 需指定 `agent_id` 或内联 `agent` 配置、`environment` 以及初始 `input` 消息数组。

具体请求体结构和示例代码见 [创建 Automation](../../raw/_short/openai-compatible-agents-api-automation-create-6778b0159373b8dc.md)。

### 更新限制 (Update)
调用 `POST /agents/automations/{id}` 更新计划时存在严格约束：
*   `target.type` 不可修改（不能在 existing 和 new session 之间切换）。
*   `type`、`status` 和 `created_by` 字段不可传入。
*   对于 `once` 类型，如果已经产生过定时 invocation，则无法再修改 `run_at`，否则返回 `409 Conflict`。

更多细节请参考 [更新 Automation](../../raw/_short/openai-compatible-agents-api-automation-update-20d469cfc54e68ac.md)。

## 使用方式

### 1. API 直接管理
开发者可以通过标准的 RESTful 接口对 Automations 进行全生命周期管理：
*   **列出**: `GET /agents/automations`，支持按 `session_id` 筛选，使用游标分页 (`after`, `limit`)。
*   **获取**: `GET /agents/automations/{id}`。
*   **删除**: `DELETE /agents/automations/{id}`。删除操作会停止后续触发，但不会取消已交付的任务或删除目标 Session。
*   **暂停/恢复**: `POST /agents/automations/{id}/pause` 和 `/resume`。暂停期间仍可手动创建 Invocation。

### 2. Agent 工具集成
Agent 可以在运行时自主管理自动化任务。只需在 Agent 配置中声明工具：
```json
{"tools": [{"type": "automations"}]}
```
当 Agent 使用该工具创建计划时：
*   新创建的 Automation 固定指向当前 Session (`existing_session`)。
*   `created_by` 字段将标记为 `{"type":"agent", "session_id":"...", "tool_call_id":"..."}`。
*   Agent 可以执行创建、列出、更新、暂停、恢复和删除等操作。

### 3. 手动触发 (Manual Invocation)
即使计划处于 `paused` 状态，也可以立即触发一次执行而不改变原计划配置：
```bash
curl -sS -X POST "$BASE_URL/agents/automations/auto_xxx/invocations" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "OpenAI-Beta: agents=v1"
```
此操作生成的 Invocation `source` 为 `manual`，且 `scheduled_at` 为 `null`。详见 [手动创建 Invocation](../../raw/_short/openai-compatible-agents-api-automation-invocati-423bb3cf7874c23f.md)。

## 限制与注意事项

### 配额限制
每个创建者 UID 在所有工作空间中默认最多拥有 **1,000** 个生效（`active` 且未删除）的 Automation。
*   达到上限后，创建或恢复操作将返回 `429 rate_limit_exceeded`。
*   暂停、完成（once）或删除操作会释放配额。

### 幂等性与去重
*   **创建不幂等**: 相同参数的多次 `POST /agents/automations` 请求会创建多个独立的 Automation 实例。
*   **Invocation 不去重**: 手动触发或定时触发均不提供自动去重机制，每次请求都会产生新的 Invocation 记录。

### 错误处理
常见 HTTP 错误码及含义：
*   `400`: 参数非法（如 cron 格式错误、缺少必填字段）。
*   `404`: 资源不存在或不可见（包括无效的游标 ID）。
*   `409`: 冲突（如尝试修改已完成的 once 计划，或并发更新冲突）。
*   `429`: 超出配额限制。

> **注意**：在查询 Invocation 列表或详情时，HTTP 状态码 `200` 仅代表读取成功。即使 Invocation 的实际业务状态为 `failed`，API 仍返回 `200 OK`，开发者需解析响应体中的 `status` 字段来判断执行结果。

## 来源文档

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
- [Automations](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-automation.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation)
- [列出 Invocations](../../raw/_short/openai-compatible-agents-api-automation-invocati-e60d97b75ef16118.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-invocation-list)
- [获取 Invocation](../../raw/_short/openai-compatible-agents-api-automation-invocati-4b7c475d78010b02.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-invocation-get)


