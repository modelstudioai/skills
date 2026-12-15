# managed agents api deployment api

Managed Agents API 的 Deployment（部署）模块用于将 Agent 绑定到特定的运行环境并配置触发策略，支持定时调度与手动执行两种模式。通过该 API，开发者可以创建、更新、暂停或归档部署实例，并查询每次执行的详细状态与结果，实现 Agent 任务的自动化运维与管理。

## 核心功能与接口概览

Deployment API 提供了一套完整的生命周期管理接口，主要涵盖以下操作：

*   **资源管理**：创建、获取、列出、更新和归档 Deployment。
*   **状态控制**：暂停（Pause）和恢复（Unpause）正在运行的部署。
*   **执行触发**：手动触发一次执行（Run），系统也会根据配置的 `schedule` 自动触发。
*   **记录查询**：获取单次执行详情及分页列出历史执行记录。

所有接口均基于 RESTful 风格设计，需配合有效的 Endpoint 与鉴权配置使用。详细的认证方式请参考 [API 总览与认证](../../raw/application-api-reference/managed-agents-api-overview.md)。

## 关键参数说明

在创建或更新 Deployment 时，以下参数对行为有决定性影响：

### 1. 基础配置
*   **name** (string, 必填): Deployment 名称，最长 256 字符。
*   **agent** (object, 必填): 关联的 Agent 对象，包含 `id` 和 `version`。注意，Deployment 会锁定特定版本的 Agent，后续 Agent 版本更新不会自动同步到已存在的 Deployment，除非显式更新。
*   **environment_id** (string, 可选): 指定运行环境的 ID。若未指定，可能使用默认环境或报错（视具体平台配置而定）。

### 2. 触发机制
*   **schedule** (object, 可选): 定时触发配置。
    *   若传入此字段，Deployment 将按照 Cron 表达式自动执行。
    *   若为 `null` 或不传，则为纯手动触发模式。
    *   典型结构：`{"type": "cron", "expression": "0 9 * * 1-5", "timezone": "Asia/Shanghai"}`。
*   **initial_events** (array<object>, 必填): 触发时发送给 Agent 的初始事件列表，限制 1-50 项。这定义了 Agent 启动时的“第一句话”或初始任务上下文。

### 3. 资源与安全
*   **resources** (array<object>, 可选): 挂载的文件资源列表，允许 Agent 访问特定数据文件。
*   **vault_ids** (array<string>, 可选): 关联的 Vault ID 列表，用于安全地注入密钥或敏感配置。

> **注意**：在部分文档示例中，`paused_reason` 字段类型描述存在差异。在 [创建 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-create.md) 和 [获取 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-get.md) 中定义为 `object | null`，而在 [恢复 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-unpause.md) 中定义为 `string | null`。建议以实际 API 响应为准，通常它是一个包含原因类型的对象（如 `{"type": "manual"}`）。

## 使用方式与最佳实践

### 创建与配置
使用 `POST /deployments` 创建新部署。确保 `agent.version` 指向你希望锁定的稳定版本。如果希望实现每日自动报表生成，务必配置正确的 `schedule` 和 `initial_events`。

```bash
curl -X POST "$AGENTSTUDIO_URL/deployments" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "每日订单汇总",
    "agent": {"id": "agent_xxx", "version": 12},
    "schedule": {
      "type": "cron",
      "expression": "0 9 * * 1-5",
      "timezone": "Asia/Shanghai"
    },
    "initial_events": [
      {"type": "message", "role": "user", "content": [{"type": "text", "text": "汇总昨日订单数据"}]}
    ]
  }'
```

### 执行监控
每次触发（无论是手动还是定时）都会生成一个 `Deployment Run`。
*   **手动触发**：调用 `POST /deployments/{deployment_id}/run`。
*   **查询状态**：通过 `GET /deployment_runs/{deployment_run_id}` 获取单次执行详情，或通过 `GET /deployments/{deployment_id}/runs` 分页查看历史记录。
*   **关键字段**：关注 `status` (`running`, `succeeded`, `failed`) 和 `error` 字段以便排查问题。

### 生命周期管理
*   **暂停**：调用 `POST /deployments/{deployment_id}/pause` 停止定时触发。此时 `schedule.next_run_at` 将变为 `null`。
*   **恢复**：调用 `POST /deployments/{deployment_id}/unpause` 重新激活定时任务。
*   **归档**：调用 `POST /deployments/{deployment_id}/archive` 标记为不再使用。归档后的 Deployment 无法被更新、暂停或恢复，但保留历史运行记录以供审计。

## 限制与注意事项

1.  **状态冲突**：
    *   不能对已归档（Archived）的 Deployment 进行更新、暂停或恢复操作，否则会返回 `409 DEPLOYMENT_STATE_CONFLICT` 错误。
    *   并发触发可能导致 `409 DEPLOYMENT_TRIGGER_CONFLICT`，建议在业务层做幂等处理或避免短时间内重复手动触发同一部署。

2.  **分页限制**：
    *   列出 Deployment 或 Runs 时，`limit` 最大值为 100，默认为 20。必须使用 `next_page` 游标进行翻页，不支持传统的 offset 分页。

3.  **时间格式**：
    *   所有时间戳字段（如 `created_at`, `started_at`）均采用 ISO 8601 格式。
    *   查询参数中的时间范围过滤（`created_at[gte]` 等）建议使用 RFC 3339 格式。

4.  **Agent 版本锁定**：
    *   Deployment 创建后，绑定的 Agent 版本即固定。若需升级 Agent 逻辑，必须通过 `POST /deployments/{deployment_id}` 更新接口显式修改 `agent.version` 字段。

## 来源文档

- [创建 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-create.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-create)
- [获取 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-get.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-get)
- [列出 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-list.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-list)
- [Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-api)
- [获取 Deployment Run](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-get-run.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-get-run)
- [列出 Deployment Runs](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-list-runs.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-list-runs)
- [恢复 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-unpause.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-unpause)
- [暂停 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-pause.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-pause)
- [更新 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-update.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-update)
- [归档 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-archive)
- [触发 Deployment Run](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-run.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-run)


