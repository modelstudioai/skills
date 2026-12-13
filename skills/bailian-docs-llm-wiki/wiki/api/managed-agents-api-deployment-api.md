# managed agents api deployment api

Deployment（部署）API 用于把一个 Agent 绑定到固定的触发方式上，由平台托管其周期性或手动执行。它提供部署的创建、查询、更新、归档，暂停/恢复，以及手动触发与执行记录（Deployment Run）查询能力。所有接口基于 `$AGENTSTUDIO_URL`，使用 `Authorization: Bearer $DASHSCOPE_API_KEY` 鉴权，详见 [Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api.md) 中的接口索引。

## 概念与资源模型

- **Deployment**：绑定 Agent（锁定 `id` + `version` 快照）、可选 Environment、触发配置（`schedule`）、初始事件（`initial_events`）、挂载资源（`resources`）与 Vault（`vault_ids`）。
- **Deployment Run**：一次执行记录，`type` 固定为 `deployment_run`，通过 `trigger_source` 区分 `manual` / `schedule`，异步创建 Session（`session_id` 初始可能为 `null`）。

## 接口一览

| 操作 | 方法与路径 | 说明 |
| --- | --- | --- |
| 创建 | `POST /deployments` | 绑定 Agent 并配置触发方式 |
| 获取 | `GET /deployments/{deployment_id}` | 单个部署详情 |
| 列出 | `GET /deployments` | 分页 + 条件筛选 |
| 更新 | `POST /deployments/{deployment_id}` | 部分字段更新 |
| 归档 | `POST /deployments/{deployment_id}/archive` | 幂等 |
| 暂停 | `POST /deployments/{deployment_id}/pause` | 停止定时触发 |
| 恢复 | `POST /deployments/{deployment_id}/unpause` | 恢复为 `active` |
| 手动触发 | `POST /deployments/{deployment_id}/run` | 立即执行一次 |
| 获取执行 | `GET /deployment_runs/{deployment_run_id}` | 注意是顶层资源路径 |
| 列出执行 | `GET /deployments/{deployment_id}/runs` | 分页 |

> **注意**：更新操作使用 `POST /deployments/{deployment_id}`（非 PUT/PATCH）；获取单次执行使用顶层 `/deployment_runs/{id}`，而列出执行使用嵌套路径 `/deployments/{id}/runs`，两者不对称，接入时不要混用。

## 关键参数

### 创建请求体

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `name` | string | 是 | 最长 256 字符 |
| `agent` | object | 是 | `{ "id": "agent_xxx", "version": 12 }`，锁定版本 |
| `initial_events` | array\<object\> | 是 | 触发时发送给 Agent 的初始事件，1–50 项 |
| `description` | string | 否 | 用途描述 |
| `environment_id` | string | 否 | 关联 Environment |
| `schedule` | object | 否 | 不传即为手动触发 |
| `resources` | array\<object\> | 否 | 挂载文件资源 |
| `vault_ids` | array\<string\> | 否 | 关联 Vault |
| `metadata` | object | 否 | 业务自定义键值对 |

`schedule` 结构（创建/获取/列出/暂停接口一致）：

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

### 更新语义

更新接口所有字段可选，仅提交需要变更的字段：

- `schedule: null` —— 清除定时触发，退化为手动触发。
- `environment_id: null` —— 解除 Environment 关联。
- `initial_events` 若提交仍需满足 1–50 项约束。

详见 [更新 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-update.md)。

### 列表查询参数

`GET /deployments` 支持：`agent_id`、`keyword`（按 ID 或名称模糊搜索）、`status`（`active` / `paused`）、`include_archived`（默认 `false`）、`limit`（默认 20，最大 100）、`page`（游标）、`created_at[gte]` / `created_at[lte]`（RFC 3339）。

`GET /deployments/{id}/runs` 仅支持 `limit` 与 `page`。两个列表接口均返回 `data` 数组与 `next_page`（无更多数据时为 `null`），使用游标翻页而非 offset。

### Deployment Run 字段

`id`、`type`（`deployment_run`）、`deployment_id`、`agent`、`session_id`（异步 Session 创建完成前为 `null`）、`trigger_source`（`manual` / `schedule`）、`status`（`running` / `succeeded` / `failed`）、`error`（仅失败时非空）、`started_at`、`finished_at`（未结束为 `null`）、`request_id`。

## 使用方式

创建一个工作日 9 点执行的定时部署（参见 [创建 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-create.md)）：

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
# 1. 触发，返回 drun_xxx，status=running，session_id 可能为 null
curl -X POST "$AGENTSTUDIO_URL/deployments/depl_xxx/run" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"

# 2. 轮询直到 status 为 succeeded / failed
curl "$AGENTSTUDIO_URL/deployment_runs/drun_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

运维操作：

```bash
curl -X POST "$AGENTSTUDIO_URL/deployments/depl_xxx/pause"   -H "Authorization: Bearer $DASHSCOPE_API_KEY"
curl -X POST "$AGENTSTUDIO_URL/deployments/depl_xxx/unpause" -H "Authorization: Bearer $DASHSCOPE_API_KEY"
curl -X POST "$AGENTSTUDIO_URL/deployments/depl_xxx/archive" -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

## 状态机与错误码

- 状态：`active` ⇄ `paused`（pause / unpause），归档通过 `archived_at` 标记；归档后不可更新、暂停或恢复。
- 通用错误：`400 InvalidParameter`、`401 InvalidApiKey`。
- `404 DEPLOYMENT_NOT_FOUND`（获取部署）、`404 DEPLOYMENT_RUN_NOT_FOUND`（获取执行）。
- `409 DEPLOYMENT_STATE_CONFLICT`：对已归档部署执行 update / pause / unpause。
- `409 DEPLOYMENT_TRIGGER_CONFLICT`：并发触发冲突，见 [触发 Deployment Run](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-run.md)，需退避重试而非并行重复触发。

排查问题时请附带响应中的 `request_id`。

## 限制与注意事项

- `name` ≤ 256 字符；`initial_events` 1–50 项；列表 `limit` ≤ 100（默认 20）。
- Agent 以 `{id, version}` 快照锁定，Agent 发布新版本不会自动改变已部署版本，需显式更新 `agent` 字段。
- 不传 `schedule` 即为纯手动触发；暂停仅停止定时触发。
- 归档接口幂等，可重复调用；归档后默认不出现在列表结果中，需 `include_archived=true`。
- 手动触发为异步：返回 `running` 且 `session_id` 可能为 `null`，必须轮询 Run 或按 `session_id` 追踪会话。

> **注意**：文档间存在字段不一致，接入时以创建/获取/列出/暂停接口的定义为准：
> 1. `schedule` 在 [归档 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-archive.md) 与 [恢复 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-unpause.md) 的响应示例中写作 `{"cron": "0 9 * * *"}`，缺少 `type` / `expression` / `timezone`，与其他接口的结构不符，疑为过时示例。
> 2. `paused_reason` 在上述两篇文档中标注为 `string | null`，而创建/获取/列出/暂停接口标注为 `object`（示例 `{"type": "manual"}`）。建议按对象解析并做兼容处理。
> 3. 归档接口响应示例中 `archived_at` 已赋值但 `status` 仍为 `active`，说明归档状态应以 `archived_at` 判断，而非 `status`。
> 4. 列出接口示例中 `initial_events` 为空数组，与创建时"1–50 项必填"的约束不一致，示例仅为示意，不代表可为空。

## 来源文档

- [Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-api)
- [获取 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-get.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-get)
- [创建 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-create.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-create)
- [列出 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-list.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-list)
- [更新 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-update.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-update)
- [归档 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-archive)
- [触发 Deployment Run](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-run.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-run)
- [恢复 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-unpause.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-unpause)
- [获取 Deployment Run](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-get-run.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-get-run)
- [列出 Deployment Runs](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-list-runs.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-list-runs)
- [暂停 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-pause.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-pause)


