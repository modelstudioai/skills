# managed agents api deployment api

Deployment API 用于将 Agent 绑定到部署配置，并通过定时（cron）或手动方式触发执行。它提供部署的创建、查询、更新、归档，以及暂停/恢复、手动触发和执行记录（Deployment Run）查询等完整生命周期管理能力。所有接口基于 REST 风格，通过 Bearer Token 鉴权，适用于需要周期性运行 Agent 任务的自动化场景。

## 功能概览

根据 [Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api.md)，本组 API 覆盖两类资源：

- **Deployment**：部署配置本身，绑定 Agent、Environment、触发方式与初始事件。
- **Deployment Run**：一次具体执行记录，包含运行状态、关联 Session 与错误信息。

| 操作 | 方法与路径 |
| --- | --- |
| 创建 Deployment | `POST /deployments` |
| 获取 Deployment | `GET /deployments/{deployment_id}` |
| 列出 Deployment | `GET /deployments` |
| 更新 Deployment | `POST /deployments/{deployment_id}` |
| 归档 Deployment | `POST /deployments/{deployment_id}/archive` |
| 触发 Run | `POST /deployments/{deployment_id}/run` |
| 暂停 Deployment | `POST /deployments/{deployment_id}/pause` |
| 恢复 Deployment | `POST /deployments/{deployment_id}/unpause` |
| 获取 Run | `GET /deployment_runs/{deployment_run_id}` |
| 列出 Runs | `GET /deployments/{deployment_id}/runs` |

> **注意**：更新使用 `POST /deployments/{deployment_id}`（非 PATCH/PUT）；获取单条 Run 的路径是 `/deployment_runs/{id}`，而列出 Runs 走 `/deployments/{id}/runs`，两者前缀不同，接入时勿混淆。

## 前提与鉴权

调用前需完成 Endpoint 与鉴权配置（详见各文档引用的「API 总览与认证」）。请求统一携带：

```bash
-H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

Base URL 由环境变量 `$AGENTSTUDIO_URL` 提供。

## 关键参数

### 创建 Deployment

参见 [创建 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-create.md)，核心请求体字段：

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `name` | string | 是 | 名称，最长 256 字符 |
| `agent` | object | 是 | 关联 Agent，含 `id` 与 `version`（锁定版本快照） |
| `initial_events` | array\<object\> | 是 | 触发时发送给 Agent 的初始事件，1–50 项 |
| `description` | string | 否 | 用途描述 |
| `environment_id` | string | 否 | 关联 Environment ID |
| `schedule` | object | 否 | 定时触发配置；不传则为手动触发 |
| `resources` | array\<object\> | 否 | 挂载文件资源列表 |
| `vault_ids` | array\<string\> | 否 | 关联 Vault ID 列表 |
| `metadata` | object | 否 | 业务自定义键值对 |

`schedule` 采用 cron 表达式，示例结构：

```json
{
  "type": "cron",
  "expression": "0 9 * * 1-5",
  "timezone": "Asia/Shanghai"
}
```

响应中 `schedule` 额外返回 `last_run_at` 与 `next_run_at`（下次触发时间）。

### 更新 Deployment

[更新 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-update.md) 的所有字段均为可选，仅传需要修改的字段。特别注意：

- `schedule` 传 `null` 会**清除定时触发**，转为手动触发。
- `environment_id` 支持传 `null`。

### 列出与分页

[列出 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-list.md) 支持的筛选参数：

- `agent_id`：按 Agent 筛选
- `keyword`：按 ID 或名称模糊搜索
- `status`：`active` 或 `paused`
- `include_archived`：是否包含已归档，默认 `false`
- `created_at[gte]` / `created_at[lte]`：创建时间范围（RFC 3339）
- `limit`：每页数量，最大 100，默认 20
- `page`：分页游标

分页统一采用游标模式：响应含 `data` 数组与 `next_page`，无更多数据时 `next_page` 为 `null`。列出 Runs 仅支持 `limit` 与 `page`。

## 使用方式

### 创建并定时触发

```bash
curl -X POST "$AGENTSTUDIO_URL/deployments" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "每日订单汇总",
    "agent": { "id": "agent_xxx", "version": 12 },
    "environment_id": "env_xxx",
    "schedule": {
      "type": "cron",
      "expression": "0 9 * * 1-5",
      "timezone": "Asia/Shanghai"
    },
    "initial_events": [
      {
        "type": "message",
        "role": "user",
        "content": [{ "type": "text", "text": "汇总昨日订单数据" }]
      }
    ]
  }'
```

### 手动触发一次执行

```bash
curl -X POST "$AGENTSTUDIO_URL/deployments/depl_xxx/run" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

返回 Deployment Run 对象，`trigger_source` 为 `manual`（定时触发时为 `schedule`）。Run 关键字段：

- `session_id`：异步 Session 创建完成前为 `null`
- `status`：`running` / `succeeded` / `failed`
- `error`：仅失败时返回
- `started_at` / `finished_at`：ISO 8601 时间戳，未结束时 `finished_at` 为 `null`

### 暂停与恢复

- 暂停：`POST /deployments/{id}/pause`，停止定时触发，`status` 变为 `paused`，`schedule.next_run_at` 置为 `null`，返回 `paused_reason`。
- 恢复：`POST /deployments/{id}/unpause`，恢复为 `active`。

### 归档

`POST /deployments/{id}/archive` 幂等操作，成功后 `archived_at` 被填充。归档后不可再更新、暂停或恢复。

## 状态与生命周期

- Deployment 状态：`active`、`paused`；归档通过 `archived_at` 标识。
- Run 状态：`running`、`succeeded`、`failed`。
- 归档为终态：更新、暂停、恢复对已归档 Deployment 均返回 `409 DEPLOYMENT_STATE_CONFLICT`。

## 限制与注意事项

- `name` 最长 256 字符；`initial_events` 数量限制 1–50 项。
- 分页 `limit` 最大 100，默认 20。
- 并发触发同一 Deployment 会返回 `409 DEPLOYMENT_TRIGGER_CONFLICT`（见触发 Run 接口）。
- 排查问题时请附带响应中的 `request_id`。

常见错误码：

| 状态码 | 错误码 | 场景 |
| --- | --- | --- |
| 400 | `InvalidParameter` | 参数缺失或非法 |
| 401 | `InvalidApiKey` | API Key 无效 |
| 404 | `DEPLOYMENT_NOT_FOUND` | Deployment 不存在 |
| 404 | `DEPLOYMENT_RUN_NOT_FOUND` | Run 不存在 |
| 409 | `DEPLOYMENT_STATE_CONFLICT` | 对已归档资源执行更新/暂停/恢复 |
| 409 | `DEPLOYMENT_TRIGGER_CONFLICT` | 并发触发冲突 |

> **注意**：原始文档中 `schedule` 与 `paused_reason` 的结构存在不一致。创建/获取/更新/暂停接口使用 `schedule.type=cron` + `expression` + `timezone`，且 `paused_reason` 为 object（如 `{"type":"manual"}`）；而 [归档 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-archive.md) 与恢复接口的示例却使用 `schedule.cron` 简写形式，并将 `paused_reason` 标注为 `string | null`。建议以创建/获取接口的完整结构（`type`/`expression`/`timezone`、`paused_reason` 为 object）为准，归档/恢复文档中的简写示例可能为过时写法。

## 来源文档

- [Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-api)
- [创建 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-create.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-create)
- [获取 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-get.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-get)
- [列出 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-list.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-list)
- [更新 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-update.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-update)
- [归档 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-archive)
- [触发 Deployment Run](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-run.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-run)
- [暂停 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-pause.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-pause)
- [恢复 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-unpause.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-unpause)
- [获取 Deployment Run](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-get-run.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-get-run)
- [列出 Deployment Runs](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-list-runs.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-list-runs)


