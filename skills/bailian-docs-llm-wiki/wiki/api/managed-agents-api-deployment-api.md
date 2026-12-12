# managed agents api deployment api

Deployment（部署）是 Managed Agents 中把 Agent 固化为可重复执行任务的资源对象：它绑定某个 Agent 的锁定版本，配置触发方式（定时 cron 或手动），并携带触发时发送给 Agent 的初始事件。Deployment API 覆盖部署的创建、查询、更新、归档，以及手动触发、暂停/恢复和执行记录（Deployment Run）查询。本文汇总各接口的路径、关键参数、数据结构与状态约束，供集成开发参考。

## 功能与接口总览

完整接口清单见 [Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api.md)。所有接口均需先完成 Endpoint 与鉴权配置（`$AGENTSTUDIO_URL` + `Authorization: Bearer $DASHSCOPE_API_KEY`）。

| 操作 | 方法与路径 |
| --- | --- |
| 创建 Deployment | `POST /deployments` |
| 获取 Deployment | `GET /deployments/{deployment_id}` |
| 列出 Deployment | `GET /deployments` |
| 更新 Deployment | `POST /deployments/{deployment_id}` |
| 归档 Deployment | `POST /deployments/{deployment_id}/archive` |
| 触发执行 | `POST /deployments/{deployment_id}/run` |
| 暂停 | `POST /deployments/{deployment_id}/pause` |
| 恢复 | `POST /deployments/{deployment_id}/unpause` |
| 获取 Run | `GET /deployment_runs/{deployment_run_id}` |
| 列出 Runs | `GET /deployments/{deployment_id}/runs` |

注意：更新使用 `POST /deployments/{deployment_id}`（非 PATCH/PUT）；单个 Run 的查询路径是顶层的 `/deployment_runs/{id}`，而 Run 列表挂在部署下。

## 核心数据结构

### Deployment 对象

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `id` | string | Deployment ID，形如 `depl_xxx` |
| `type` | string | 固定 `deployment` |
| `name` | string | 名称，最长 256 字符 |
| `description` | string | 用途描述 |
| `agent` | object | 关联 Agent 的锁定版本快照，含 `id`、`version` |
| `environment_id` | string | 关联 Environment ID |
| `schedule` | object \| null | 定时触发配置；为空表示手动触发 |
| `initial_events` | array\<object\> | 触发时发送给 Agent 的初始事件，1–50 项 |
| `resources` | array\<object\> | 挂载文件资源列表 |
| `vault_ids` | array\<string\> | 关联 Vault ID 列表 |
| `metadata` | object | 业务自定义键值对 |
| `status` | string | `active` 或 `paused` |
| `paused_reason` | object \| null | 仅暂停状态返回，如 `{"type": "manual"}` |
| `archived_at` | string \| null | 归档时间；未归档为 `null` |
| `created_at` / `updated_at` | string | ISO 8601 |
| `request_id` | string | 请求唯一标识，排查问题时附带 |

### Deployment Run 对象

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `id` | string | Run ID，形如 `drun_xxx` |
| `type` | string | 固定 `deployment_run` |
| `deployment_id` | string | 所属 Deployment |
| `agent` | object | 本次执行使用的 Agent `id` + `version` |
| `session_id` | string \| null | 异步 Session 创建完成前为 `null` |
| `trigger_source` | string | `manual` 或 `schedule` |
| `status` | string | `running` / `succeeded` / `failed` |
| `error` | object \| null | 仅失败时返回 |
| `started_at` | string | ISO 8601 |
| `finished_at` | string \| null | 未结束为 `null` |

字段定义详见 [列出 Deployment Runs](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-list-runs.md)。

## 关键参数

### 创建请求体

必填：`name`、`agent`、`initial_events`；可选：`description`、`environment_id`、`schedule`、`resources`、`vault_ids`、`metadata`。不传 `schedule` 即为纯手动触发的部署。完整说明见 [创建 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-create.md)。

`schedule` 结构（以创建/获取/暂停接口为准）：

```json
{
  "type": "cron",
  "expression": "0 9 * * 1-5",
  "timezone": "Asia/Shanghai",
  "last_run_at": null,
  "next_run_at": "2026-07-28T01:00:00Z"
}
```

`last_run_at`、`next_run_at` 为服务端维护的只读字段；暂停后 `next_run_at` 置为 `null`。

`initial_events` 采用消息事件结构：

```json
[
  {
    "type": "message",
    "role": "user",
    "content": [{ "type": "text", "text": "汇总昨日订单数据" }]
  }
]
```

### 更新请求体

所有字段可选，语义为部分更新。两个可空字段有特殊含义：

- `schedule: null` —— 清除定时触发，退化为手动触发；
- `environment_id: null` —— 解除 Environment 关联。

详见 [更新 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-update.md)。

### 列表查询参数

`GET /deployments` 支持：`agent_id`、`keyword`（按 ID 或名称模糊搜索）、`status`（`active` / `paused`）、`include_archived`（默认 `false`）、`limit`（默认 20，最大 100）、`page`（游标）、`created_at[gte]` / `created_at[lte]`（RFC 3339）。

`GET /deployments/{id}/runs` 仅支持 `limit` 与 `page`。

两类列表响应均为 `{ "data": [...], "next_page": string | null }`，`next_page` 为 `null` 表示无更多数据，翻页时把它作为下一次请求的 `page` 值。

## 使用方式

### 1. 创建定时部署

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

### 2. 手动触发并轮询结果

```bash
# 触发，返回 status=running、session_id=null 的 Run 对象
curl -X POST "$AGENTSTUDIO_URL/deployments/depl_xxx/run" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"

# 轮询单个 Run，直到 status 为 succeeded / failed
curl "$AGENTSTUDIO_URL/deployment_runs/drun_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

触发是异步的：响应立即返回 Run，`session_id` 在 Session 创建完成后才填充，可据此进一步跟踪会话。批量审计用 `GET /deployments/depl_xxx/runs?limit=20`。

### 3. 暂停 / 恢复 / 归档

```bash
curl -X POST "$AGENTSTUDIO_URL/deployments/depl_xxx/pause"   -H "Authorization: Bearer $DASHSCOPE_API_KEY"
curl -X POST "$AGENTSTUDIO_URL/deployments/depl_xxx/unpause" -H "Authorization: Bearer $DASHSCOPE_API_KEY"
curl -X POST "$AGENTSTUDIO_URL/deployments/depl_xxx/archive" -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

- 暂停：停止定时触发，`status` 变为 `paused`，`paused_reason` 返回 `{"type": "manual"}`，`schedule.next_run_at` 置 `null`。
- 恢复：`status` 回到 `active`，重新计算下次触发时间。
- 归档：幂等操作，写入 `archived_at`；归档后默认不出现在列表中，需 `include_archived=true` 才可见。

## 限制与注意事项

- `name` 最长 256 字符；`initial_events` 数量范围 1–50；列表 `limit` 最大 100、默认 20。
- Agent 以**锁定版本快照**绑定（`agent.id` + `agent.version`），Agent 后续更新不会自动影响已存在的 Deployment，需显式调用更新接口切换版本。
- 归档为终态：对已归档部署执行更新、暂停、恢复均返回 `409 DEPLOYMENT_STATE_CONFLICT`。
- 并发触发同一 Deployment 会返回 `409 DEPLOYMENT_TRIGGER_CONFLICT`，客户端应做去重或退避重试。
- 时间字段统一 ISO 8601 / RFC 3339；cron 表达式的实际执行时区由 `schedule.timezone` 决定，返回的 `next_run_at` 为 UTC。
- 排查问题时保留响应中的 `request_id`。

### 错误码

| 状态码 | 错误码 | 出现接口 |
| --- | --- | --- |
| 400 | `InvalidParameter` | 全部 |
| 401 | `InvalidApiKey` | 全部 |
| 404 | `DEPLOYMENT_NOT_FOUND` | 获取 Deployment |
| 404 | `DEPLOYMENT_RUN_NOT_FOUND` | 获取 Deployment Run |
| 409 | `DEPLOYMENT_STATE_CONFLICT` | 更新 / 暂停 / 恢复（已归档） |
| 409 | `DEPLOYMENT_TRIGGER_CONFLICT` | 触发 Run（并发冲突） |

> **注意**：`schedule` 的字段结构在原始文档中不一致。[创建 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-create.md)、获取与暂停接口使用 `{type, expression, timezone, last_run_at, next_run_at}`，而 [归档 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-archive.md) 与 [恢复 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-unpause.md) 的响应示例写作 `{"cron": "0 9 * * *"}`。集成时以创建/获取接口的结构为准，并对 `cron` 形式做兼容解析。

> **注意**：`paused_reason` 的类型标注不一致——创建、获取、列出、更新、暂停接口标为 `object | null`（示例 `{"type": "manual"}`），归档与恢复接口标为 `string | null`。建议按对象解析并容错字符串。

> **注意**：`initial_events` 在创建接口中为必填且要求 1–50 项，但列出、归档、恢复接口的响应示例中出现 `"initial_events": []`。空数组可能出现在历史数据或示例简化中，读取侧不应假设该数组非空。

> **注意**：归档接口的响应示例中 `archived_at` 已赋值，但 `status` 仍为 `active`；`status` 枚举仅有 `active` / `paused`，不含 `archived`。判断是否归档请使用 `archived_at != null`，不要依赖 `status`。

## 来源文档

- [Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-api)
- [创建 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-create.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-create)
- [获取 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-get.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-get)
- [列出 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-list.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-list)
- [归档 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-archive)
- [触发 Deployment Run](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-run.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-run)
- [暂停 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-pause.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-pause)
- [恢复 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-unpause.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-unpause)
- [获取 Deployment Run](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-get-run.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-get-run)
- [列出 Deployment Runs](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-list-runs.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-list-runs)
- [更新 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-update.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-update)


