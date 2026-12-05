# managed agents api deployment api

Deployment API 用于将 Agent 绑定到可管理的部署中，并配置定时或手动触发方式。每次触发会生成一个 Deployment Run，记录执行来源、关联会话和运行状态；开发者可通过 API 完成部署的创建、查询、更新、归档、暂停/恢复及执行记录查询。

## 核心概念与能力

根据 [Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api.md)，Deployment 的核心模型如下：

- **Agent 绑定**：每个 Deployment 关联一个 Agent（含 `id` 和锁定 `version`）。
- **触发方式**：不传 `schedule` 为手动触发；传入 cron 表达式为定时触发。
- **状态管理**：`status` 取值为 `active` 或 `paused`；是否归档由 `archived_at` 时间戳表示。暂停仅停止定时触发但保留配置，归档后不可再触发。
- **执行记录**：每次触发产生一个 Deployment Run，包含触发来源（`manual` / `schedule`）、关联 Session、运行状态（`running` / `succeeded` / `failed`）等信息。

### 操作端点一览

| 操作 | 方法与端点 | 说明 |
| --- | --- | --- |
| 创建 | `POST /deployments` | 绑定 Agent 并配置触发方式 |
| 获取 | `GET /deployments/{deployment_id}` | 查询单个部署详情 |
| 列出 | `GET /deployments` | 分页查询，支持多条件筛选 |
| 更新 | `POST /deployments/{deployment_id}` | 更新配置；`schedule` 传 null 清除定时 |
| 归档 | `POST /deployments/{deployment_id}/archive` | 幂等操作，归档后不可触发 |
| 触发执行 | `POST /deployments/{deployment_id}/run` | 手动触发一次执行 |
| 暂停 | `POST /deployments/{deployment_id}/pause` | 停止定时触发 |
| 恢复 | `POST /deployments/{deployment_id}/unpause` | 恢复为活跃状态 |
| 获取执行记录 | `GET /deployment_runs/{deployment_run_id}` | 单次 Run 详情 |
| 列出执行记录 | `GET /deployments/{deployment_id}/runs` | 分页列出 Run |

## 关键参数

### 创建请求体

详见 [创建 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-create.md)。

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `name` | string | 是 | 名称，最长 256 字符 |
| `agent` | object | 是 | 关联 Agent，含 `id` 和 `version` |
| `initial_events` | array\<object\> | 是 | 触发时发送的初始事件，1–50 项 |
| `description` | string | 否 | 用途描述 |
| `environment_id` | string | 否 | 关联 Environment ID |
| `schedule` | object | 否 | 定时触发配置；不传则手动触发 |
| `resources` | array\<object\> | 否 | 挂载文件资源列表 |
| `vault_ids` | array\<string\> | 否 | 关联 Vault ID 列表 |
| `metadata` | object | 否 | 业务自定义键值对 |

`schedule` 对象结构：

```json
{
  "type": "cron",
  "expression": "0 9 * * 1-5",
  "timezone": "Asia/Shanghai"
}
```

响应中额外返回 `last_run_at` 和 `next_run_at` 字段。

### 列表查询参数

| 参数 | 说明 |
| --- | --- |
| `agent_id` | 按 Agent ID 筛选 |
| `keyword` | 按 ID 或名称模糊搜索 |
| `status` | `active` 或 `paused` |
| `include_archived` | 是否包含已归档，默认 `false` |
| `limit` | 每页数量，最大 100，默认 20 |
| `page` | 分页游标 |
| `created_at[gte]` / `created_at[lte]` | 创建时间范围，RFC 3339 |

### 更新请求体

所有字段均为可选，仅传需要修改的字段。`schedule` 传 `null` 可清除定时触发，切换为手动模式。`environment_id` 同样支持传 `null` 解除关联。

## 使用方式

### 前提

所有接口需已完成 Endpoint 与鉴权配置，请求头携带 `Authorization: Bearer $DASHSCOPE_API_KEY`。

### 创建定时部署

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
    "initial_events": [{
      "type": "message",
      "role": "user",
      "content": [{ "type": "text", "text": "汇总昨日订单数据" }]
    }]
  }'
```

### 手动触发执行

```bash
curl -X POST "$AGENTSTUDIO_URL/deployments/depl_xxx/run" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

响应返回 Deployment Run 对象，`session_id` 在异步会话创建完成前为 `null`，需轮询 [获取 Deployment Run](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-get-run.md) 接口获取最终状态。

### 暂停与恢复

```bash
# 暂停
curl -X POST "$AGENTSTUDIO_URL/deployments/depl_xxx/pause" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"

# 恢复
curl -X POST "$AGENTSTUDIO_URL/deployments/depl_xxx/unpause" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

暂停后 `schedule.next_run_at` 变为 `null`，`paused_reason` 返回暂停原因对象（如 `{"type": "manual"}`）。

### 查询执行记录

```bash
curl "$AGENTSTUDIO_URL/deployments/depl_xxx/runs?limit=20" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

Run 状态流转：`running` → `succeeded` / `failed`。失败时 `error` 字段返回错误详情。

## 限制和注意事项

- **初始事件数量**：`initial_events` 限制 1–50 项。
- **名称长度**：`name` 最长 256 字符。
- **分页上限**：`limit` 最大 100，默认 20。
- **归档不可逆**：归档后的 Deployment 不可更新、暂停、恢复或触发，相关操作返回 `409 DEPLOYMENT_STATE_CONFLICT`。
- **并发触发冲突**：同一 Deployment 并发触发时返回 `409 DEPLOYMENT_TRIGGER_CONFLICT`。
- **归档操作幂等**：重复归档不会报错。

> **注意**：[归档 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-archive.md) 和 [恢复 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-unpause.md) 的响应示例中，`schedule` 使用了 `{"cron": "0 9 * * *"}` 格式，而创建、获取、列出等接口的文档统一使用 `{"type": "cron", "expression": "...", "timezone": "..."}` 结构。开发时应以创建接口定义的 `type` + `expression` + `timezone` 结构为准，归档/恢复示例中的简写格式可能为文档遗留问题。

> **注意**：`paused_reason` 字段在不同文档中类型描述不一致——创建、获取、列出、更新接口标注为 `object | null`，而归档和恢复接口标注为 `string | null`。从暂停接口的响应示例来看，实际返回的是对象（如 `{"type": "manual"}`），建议按 `object | null` 处理。

## 来源文档

- [创建 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-create.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-create)
- [Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-api)
- [获取 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-get.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-get)
- [列出 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-list.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-list)
- [更新 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-update.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-update)
- [触发 Deployment Run](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-run.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-run)
- [归档 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-archive)
- [暂停 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-pause.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-pause)
- [恢复 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-unpause.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-unpause)
- [列出 Deployment Runs](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-list-runs.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-list-runs)
- [获取 Deployment Run](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-get-run.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-get-run)


