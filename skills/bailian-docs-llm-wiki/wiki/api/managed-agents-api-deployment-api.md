# managed agents api deployment api

Deployment（部署）API 用于把一个已发布的 Agent 固化为可反复执行的任务：绑定 Agent 版本、配置运行环境与初始事件，并选择定时触发或手动触发。接口覆盖部署的创建、查询、更新、归档，以及手动触发执行、暂停/恢复和 execution（Deployment Run）记录查询。整体接口清单见 [Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api.md)。

## 接口清单

所有接口以 `$AGENTSTUDIO_URL` 为 Base URL，鉴权使用 `Authorization: Bearer $DASHSCOPE_API_KEY`（Endpoint 与鉴权配置见 API 总览与认证）。

| 操作 | 方法与路径 | 说明 |
| --- | --- | --- |
| 创建 | `POST /deployments` | 绑定 Agent 并配置触发方式 |
| 获取 | `GET /deployments/{deployment_id}` | 单个部署详情 |
| 列出 | `GET /deployments` | 分页 + 条件筛选 |
| 更新 | `POST /deployments/{deployment_id}` | 部分字段更新 |
| 归档 | `POST /deployments/{deployment_id}/archive` | 幂等 |
| 触发执行 | `POST /deployments/{deployment_id}/run` | 手动触发一次 Run |
| 暂停 | `POST /deployments/{deployment_id}/pause` | 停止定时触发 |
| 恢复 | `POST /deployments/{deployment_id}/unpause` | 恢复为 active |
| 获取 Run | `GET /deployment_runs/{deployment_run_id}` | 单次执行详情 |
| 列出 Run | `GET /deployments/{deployment_id}/runs` | 某部署的执行记录 |

> **注意**：更新部署使用 `POST /deployments/{deployment_id}`（不是 PUT/PATCH）；查询单次执行走独立资源路径 `/deployment_runs/{id}`，而列出执行记录挂在部署下 `/deployments/{id}/runs`，两者不要混用。

## 关键参数

### Deployment 请求体

参见 [创建 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-create.md)。

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `name` | string | 是 | 最长 256 字符 |
| `description` | string | 否 | 用途描述 |
| `agent` | object | 是 | `{ "id": "agent_xxx", "version": 12 }`，锁定 Agent 版本 |
| `environment_id` | string | 否 | 关联 Environment |
| `schedule` | object | 否 | 定时触发配置；**不传即为手动触发** |
| `initial_events` | array\<object\> | 是 | 触发时发送给 Agent 的初始事件，1–50 项 |
| `resources` | array\<object\> | 否 | 挂载文件资源 |
| `vault_ids` | array\<string\> | 否 | 关联 Vault |
| `metadata` | object | 否 | 业务自定义键值对 |

`schedule` 在创建/获取/暂停接口中的形态为：

```json
{
  "type": "cron",
  "expression": "0 9 * * 1-5",
  "timezone": "Asia/Shanghai",
  "last_run_at": null,
  "next_run_at": "2026-07-28T01:00:00Z"
}
```

其中 `last_run_at` / `next_run_at` 为服务端只读字段；暂停后 `next_run_at` 置为 `null`。

`initial_events` 典型结构为一条 user message：

```json
[{"type":"message","role":"user","content":[{"type":"text","text":"汇总昨日订单数据"}]}]
```

更新时（[更新 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-update.md)）所有字段均可选，`environment_id` 与 `schedule` 允许传 `null`；`schedule: null` 表示清除定时触发，退化为手动触发。

### 列表查询参数

`GET /deployments` 支持：`agent_id`、`keyword`（按 ID 或名称模糊搜索）、`status`（`active` / `paused`）、`include_archived`（默认 `false`）、`limit`（默认 20，最大 100）、`page`（游标）、`created_at[gte]` / `created_at[lte]`（RFC 3339）。响应为 `{ "data": [...], "next_page": string|null }`，`next_page` 为 `null` 表示无更多数据。

`GET /deployments/{id}/runs` 仅支持 `limit` 与 `page`，不支持按状态或时间筛选（[列出 Deployment Runs](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-list-runs.md)）。

### Deployment Run 字段

| 字段 | 说明 |
| --- | --- |
| `id` / `type` | `drun_xxx` / 固定 `deployment_run` |
| `deployment_id` | 所属部署 |
| `agent` | 执行时的 Agent `id` + `version` 快照 |
| `session_id` | 异步 Session 创建完成前为 `null` |
| `trigger_source` | `manual` 或 `schedule` |
| `status` | `running` / `succeeded` / `failed` |
| `error` | 仅失败时返回 |
| `started_at` / `finished_at` | ISO 8601；未结束时 `finished_at` 为 `null` |

## 使用方式

### 1. 创建定时部署

```bash
curl -X POST "$AGENTSTUDIO_URL/deployments" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "每日订单汇总",
    "agent": {"id": "agent_xxx", "version": 12},
    "environment_id": "env_xxx",
    "schedule": {"type": "cron", "expression": "0 9 * * 1-5", "timezone": "Asia/Shanghai"},
    "initial_events": [
      {"type": "message", "role": "user",
       "content": [{"type": "text", "text": "汇总昨日订单数据"}]}
    ]
  }'
```

### 2. 手动触发并轮询结果

```bash
# 触发，返回 drun_xxx，status=running，session_id 可能为 null
curl -X POST "$AGENTSTUDIO_URL/deployments/depl_xxx/run" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"

# 轮询单次执行
curl "$AGENTSTUDIO_URL/deployment_runs/drun_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

Run 为异步执行：触发接口立即返回，需轮询 `status` 直到 `succeeded` / `failed`；`session_id` 在异步 Session 建好后才填充，可用于后续会话追踪（[获取 Deployment Run](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-get-run.md)）。

### 3. 生命周期管理

```bash
curl -X POST "$AGENTSTUDIO_URL/deployments/depl_xxx/pause"   -H "Authorization: Bearer $DASHSCOPE_API_KEY"
curl -X POST "$AGENTSTUDIO_URL/deployments/depl_xxx/unpause" -H "Authorization: Bearer $DASHSCOPE_API_KEY"
curl -X POST "$AGENTSTUDIO_URL/deployments/depl_xxx/archive" -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

状态流转：`active` ⇄ `paused`（pause / unpause），归档为终态。暂停仅停止定时触发，`status` 变为 `paused` 且返回 `paused_reason`（如 `{"type":"manual"}`）。归档操作幂等，重复调用不报错。

## 限制与注意事项

- `initial_events` 数量限制 1–50 项，创建时必填；`name` 最长 256 字符。
- 分页 `limit` 最大 100，默认 20；使用 `next_page` 游标翻页，不要自行按 offset 计算。
- 归档后不可更新、不可暂停、不可恢复，分别返回 409 `DEPLOYMENT_STATE_CONFLICT`。
- 并发触发同一部署会返回 409 `DEPLOYMENT_TRIGGER_CONFLICT`，客户端需做去重或退避重试。
- 默认列表不含归档部署，需显式传 `include_archived=true`。
- 常见错误码：400 `InvalidParameter`、401 `InvalidApiKey`、404 `DEPLOYMENT_NOT_FOUND` / `DEPLOYMENT_RUN_NOT_FOUND`、409 状态或触发冲突。排查问题时附带响应中的 `request_id`。

> **注意**：`schedule` 结构在不同文档中不一致。[获取 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-get.md) 与暂停接口使用 `{type, expression, timezone, last_run_at, next_run_at}`，而 [归档 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-archive.md) 和恢复接口的响应示例仍写作 `{"cron": "0 9 * * *"}`（旧格式）。以创建/获取接口的格式为准，解析响应时建议对两种形态做兼容。

> **注意**：`paused_reason` 类型存在文档冲突：创建、获取、更新、列出、暂停接口标注为 `object | null`（示例 `{"type":"manual"}`），归档与恢复接口标注为 `string | null`。按 object 处理并做空值兜底。

> **注意**：归档接口的响应示例中 `archived_at` 已有值但 `status` 仍为 `active`，且列表接口的 `status` 枚举只有 `active` / `paused`。判断是否归档请使用 `archived_at != null`，不要依赖 `status`。

> **注意**：列出接口的响应示例里 `initial_events` 为空数组，与创建时"必填且 1–50 项"的约束不符，应视为示例简化，实际返回以创建时写入的事件为准。

## 来源文档

- [Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-api)
- [获取 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-get.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-get)
- [创建 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-create.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-create)
- [更新 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-update.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-update)
- [列出 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-list.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-list)
- [归档 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-archive)
- [触发 Deployment Run](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-run.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-run)
- [暂停 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-pause.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-pause)
- [获取 Deployment Run](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-get-run.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-get-run)
- [列出 Deployment Runs](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-list-runs.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-list-runs)
- [恢复 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-unpause.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-unpause)


