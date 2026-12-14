# managed agents api deployment api

Managed Agents API 的 Deployment（部署）模块用于将 Agent 绑定到特定的运行环境，并配置触发方式（定时或手动）。通过该 API，开发者可以创建、更新、暂停、恢复及归档部署实例，同时查询执行记录以监控 Agent 的运行状态。

## 核心功能与接口概览

Deployment API 提供完整的生命周期管理，主要包含以下操作：
*   **资源管理**：创建、获取、列出、更新、归档 Deployment。
*   **状态控制**：暂停（停止定时触发）、恢复（重新激活）。
*   **执行控制**：手动触发一次运行、查询单次运行详情、列出历史运行记录。

详细接口列表参见 [Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api.md)。

## 关键参数说明

在创建或更新 Deployment 时，需重点关注以下字段配置：

| 参数 | 类型 | 必填 | 说明 |
| :--- | :--- | :--- | :--- |
| `name` | string | 是 | Deployment 名称，最长 256 字符。 |
| `agent` | object | 是 | 关联的 Agent 对象，通常包含 `id` 和 `version`。 |
| `initial_events` | array | 是 | 触发时发送给 Agent 的初始事件列表，1-50 项。 |
| `schedule` | object | 否 | 定时触发配置（如 Cron 表达式）。若不传则为手动触发模式。 |
| `environment_id` | string | 否 | 关联的运行环境 ID。 |
| `resources` | array | 否 | 挂载的文件资源列表。 |
| `vault_ids` | array | 否 | 关联的密钥库 Vault ID 列表。 |

> **注意**：关于 `paused_reason` 字段的数据类型存在文档不一致情况。在 [创建 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-create.md) 和 [获取 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-get.md) 中定义为 `object | null`，而在 [归档 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-archive.md) 和 [恢复 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-unpause.md) 中部分示例或定义显示为 `string | null`。建议开发时兼容处理，优先依据实际返回的 JSON 结构进行解析，通常表现为包含 `type` 字段的对象（如 `{"type": "manual"}`）。

## 使用方式

### 1. 创建 Deployment

通过 `POST /deployments` 创建新部署。支持配置 Cron 表达式实现定时任务。

```bash
curl -X POST "$AGENTSTUDIO_URL/deployments" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "每日订单汇总",
    "agent": {
      "id": "agent_xxx",
      "version": 12
    },
    "schedule": {
      "type": "cron",
      "expression": "0 9 * * 1-5",
      "timezone": "Asia/Shanghai"
    },
    "initial_events": [
      {
        "type": "message",
        "role": "user",
        "content": [
          {
            "type": "text",
            "text": "汇总昨日订单数据"
          }
        ]
      }
    ]
  }'
```

更多请求体细节请参考 [创建 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-create.md)。

### 2. 触发与监控执行

*   **手动触发**：调用 `POST /deployments/{deployment_id}/run` 立即执行一次。响应中的 `session_id` 可能在异步会话创建完成前为 `null`。
*   **查询运行状态**：通过 `GET /deployment_runs/{deployment_run_id}` 获取单次执行的详细信息，包括 `status`（running, succeeded, failed）和 `error` 信息。

### 3. 生命周期管理

*   **暂停/恢复**：使用 `POST /deployments/{deployment_id}/pause` 停止定时调度；使用 `POST /deployments/{deployment_id}/unpause` 恢复。
*   **归档**：使用 `POST /deployments/{deployment_id}/archive` 标记为已归档。归档后的 Deployment 不可再更新或触发。

## 限制与注意事项

1.  **前置条件**：所有接口调用前必须完成 Endpoint 配置与鉴权（Bearer Token），详见各文档中的“前提”章节。
2.  **分页限制**：列出 Deployment 或 Runs 时，`limit` 最大值为 100，默认值为 20。
3.  **状态冲突**：
    *   尝试更新、暂停或恢复一个已归档（archived）的 Deployment 会返回 `409 DEPLOYMENT_STATE_CONFLICT` 错误。
    *   并发触发同一个 Deployment 可能导致 `409 DEPLOYMENT_TRIGGER_CONFLICT` 错误。
4.  **时间格式**：所有时间戳字段（如 `created_at`, `next_run_at`）均遵循 ISO 8601 标准。

## 来源文档

- [创建 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-create.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-create)
- [Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-api)
- [获取 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-get.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-get)
- [列出 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-list.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-list)
- [更新 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-update.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-update)
- [归档 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-archive)
- [触发 Deployment Run](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-run.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-run)
- [暂停 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-pause.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-pause)
- [获取 Deployment Run](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-get-run.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-get-run)
- [恢复 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-unpause.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-unpause)
- [列出 Deployment Runs](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-list-runs.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-list-runs)


