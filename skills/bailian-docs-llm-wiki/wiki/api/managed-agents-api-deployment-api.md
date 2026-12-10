# managed agents api deployment api

Deployment API 用于将已发布的 Agent 绑定到可重复执行的部署配置上，支持 cron 定时触发与手动触发两种模式。接口覆盖 Deployment 的创建、查询、更新、归档、暂停/恢复，以及执行（Deployment Run）的手动触发与记录查询。所有接口基于 `$AGENTSTUDIO_URL`，使用 `Authorization: Bearer $DASHSCOPE_API_KEY` 鉴权，调用前需完成 Endpoint 与鉴权配置。

## 功能概览

| 操作 | 方法与路径 | 说明 |
| --- | --- | --- |
| 创建 Deployment | `POST /deployments` | 绑定 Agent 并配置触发方式 |
| 获取 Deployment | `GET /deployments/{deployment_id}` | 单个部署详情 |
| 列出 Deployment | `GET /deployments` | 分页 + 条件筛选 |
| 更新 Deployment | `POST /deployments/{deployment_id}` | 部分字段更新 |
| 归档 Deployment | `POST /deployments/{deployment_id}/archive` | 幂等操作 |
| 触发执行 | `POST /deployments/{deployment_id}/run` | 手动触发一次 Run |
| 暂停 | `POST /deployments/{deployment_id}/pause` | 停止定时触发 |
| 恢复 | `POST /deployments/{deployment_id}/unpause` | 恢复为 active |
| 获取 Run | `GET /deployment_runs/{deployment_run_id}` | 单次执行详情 |
| 列出 Runs | `GET /deployments/{deployment_id}/runs` | 分页执行记录 |

完整接口清单见 [Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api.md)。注意更新接口使用 **POST** 而非 PUT/PATCH；Run 的单条查询走独立资源路径 `/deployment_runs/{id}`，而列表查询挂在 `/deployments/{id}/runs` 下。

## 关键参数

### 创建请求体

参见 [创建 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-create.md)。

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `name` | string | 是 | 最长 256 字符 |
| `description` | string | 否 | 用途描述 |
| `agent` | object | 是 | `{ "id": "agent_xxx", "version": 12 }`，锁定版本快照 |
| `environment_id` | string | 否 | 关联 Environment |
| `schedule` | object | 否 | 不传即为手动触发 |
| `initial_events` | array\<object\> | 是 | 触发时发给 Agent 的初始事件，**1–50 项** |
| `resources` | array\<object\> | 否 | 挂载文件资源 |
| `vault_ids` | array\<string\> | 否 | 关联 Vault |
| `metadata` | object | 否 | 业务自定义键值对 |

`schedule` 结构：`type`（如 `cron`）、`expression`（cron 表达式）、`timezone`（如 `Asia/Shanghai`）；响应中额外返回只读的 `last_run_at`、`next_run_at`。

`initial_events` 采用消息事件结构：

```json
{
  "type": "message",
  "role": "user",
  "content": [{ "type": "text", "text": "汇总昨日订单数据" }]
}
```

### 更新语义

[更新 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-update.md) 中所有字段可选，未传字段保持不变。两个字段支持显式置空：

- `schedule: null` —— 清除定时触发，退化为纯手动触发；
- `environment_id: null` —— 解除 Environment 关联。

已归档的 Deployment 不可更新，返回 `409 DEPLOYMENT_STATE_CONFLICT`。

### 列表筛选与分页

[列出 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-list.md) 支持：`agent_id`、`keyword`（按 ID 或名称模糊搜索）、`status`（`active` / `paused`）、`include_archived`（默认 `false`）、`created_at[gte]` / `created_at[lte]`（RFC 3339）。

分页统一为游标式：`limit` 最大 100、默认 20；请求传 `page`，响应返回 `next_page`，为 `null` 表示无更多数据。列出 Runs 仅支持 `limit` 与 `page`。

## 使用方式

创建一个工作日每天 9 点执行的部署：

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
      { "type": "message", "role": "user",
        "content": [{ "type": "text", "text": "汇总昨日订单数据" }] }
    ]
  }'
```

手动触发并轮询执行结果：

```bash
# 触发，返回 drun_xxx，status=running
curl -X POST "$AGENTSTUDIO_URL/deployments/depl_xxx/run" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"

# 轮询直到 status 变为 succeeded / failed
curl "$AGENTSTUDIO_URL/deployment_runs/drun_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

Run 对象关键字段（见 [获取 Deployment Run](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-get-run.md)）：

- `trigger_source`：`manual` 或 `schedule`；
- `status`：`running` / `succeeded` / `failed`；
- `session_id`：异步 Session 创建完成前为 `null`，之后可用其追踪会话；
- `error`：仅失败时非空；`finished_at`：运行中为 `null`。

暂停后 `status` 固定为 `paused`，`schedule.next_run_at` 置为 `null`，`paused_reason` 返回如 `{"type": "manual"}`；恢复后回到 `active` 并重新计算下次触发时间。

## 状态与错误码

Deployment 状态：`active`、`paused`；归档通过 `archived_at` 时间戳标记（非独立 status 值），列表默认不含已归档项。

| 状态码 | 错误码 | 触发场景 |
| --- | --- | --- |
| 400 | `InvalidParameter` | 参数缺失或非法 |
| 401 | `InvalidApiKey` | API Key 无效 |
| 404 | `DEPLOYMENT_NOT_FOUND` | 获取不存在的 Deployment |
| 404 | `DEPLOYMENT_RUN_NOT_FOUND` | 获取不存在的 Run |
| 409 | `DEPLOYMENT_STATE_CONFLICT` | 更新 / 暂停 / 恢复已归档的 Deployment |
| 409 | `DEPLOYMENT_TRIGGER_CONFLICT` | 并发触发冲突 |

所有响应均带 `request_id`，排查问题时请附带。

## 限制和注意事项

- `initial_events` 数量必须在 1–50 之间；`name` 上限 256 字符；分页 `limit` 上限 100。
- 归档为幂等操作，但归档后不可更新、暂停或恢复；归档不会删除历史 Run 记录。
- 同一 Deployment 存在并发触发保护，重复触发可能返回 `409 DEPLOYMENT_TRIGGER_CONFLICT`，客户端应做退避重试。
- 触发接口立即返回 `running` 状态的 Run，`session_id` 为异步填充，不要以 `session_id` 是否存在判断执行是否开始。
- Agent 以 `{id, version}` 形式锁定版本快照，Agent 后续发版不会自动影响已有 Deployment，需要显式更新 `agent` 字段。

> **注意**：`schedule` 字段在不同文档中示例不一致。[创建 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-create.md)、获取、列出、暂停等接口使用 `{type, expression, timezone}` 结构，而 [归档 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-archive.md) 与 [恢复 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-unpause.md) 的响应示例使用了旧式 `{"cron": "0 9 * * *"}`。请以创建接口的结构为准，旧式示例疑为过时内容。

> **注意**：`paused_reason` 的类型标注存在冲突：创建/获取/更新/列出文档标为 `object | null`（暂停接口示例为 `{"type": "manual"}`），而归档与恢复文档标为 `string | null`。建议按 object 解析并做好兼容处理。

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


