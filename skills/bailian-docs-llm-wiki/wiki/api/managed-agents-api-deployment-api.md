# managed agents api deployment api

Deployment API 用于将 Agent 绑定到可管理的部署中，并通过定时或手动方式触发执行。它覆盖 Deployment 的创建、查询、更新、归档、暂停/恢复，以及 Deployment Run 执行记录的查询能力。调用前需完成 Managed Agents API 的 Endpoint 与鉴权配置，请求通常使用 `Authorization: Bearer $DASHSCOPE_API_KEY`。

## 功能范围

Deployment API 面向已创建的 Agent，不直接提供模型选择参数；实际可用模型和工具能力由关联的 Agent 及其版本决定。Deployment 负责保存触发配置、初始事件、环境、资源和 Vault 等运行上下文。

核心能力可参考 [Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api.md)：

| 类型 | 能力 |
|---|---|
| Deployment 管理 | 创建、获取、列出、更新、归档 |
| 触发控制 | 手动触发、定时触发、暂停、恢复 |
| 执行记录 | 获取单次 Deployment Run、列出某个 Deployment 的 Runs |
| 运行上下文 | 绑定 Agent、Environment、文件资源、Vault、metadata |
| 初始输入 | 通过 `initial_events` 在每次触发时发送给 Agent |

## API 端点总览

### Deployment 操作

| 操作 | 方法与路径 | 说明 |
|---|---|---|
| 创建 Deployment | `POST /deployments` | 创建部署并绑定 Agent |
| 获取 Deployment | `GET /deployments/{deployment_id}` | 查询单个部署详情 |
| 列出 Deployment | `GET /deployments` | 分页查询部署列表 |
| 更新 Deployment | `POST /deployments/{deployment_id}` | 更新部署配置 |
| 归档 Deployment | `POST /deployments/{deployment_id}/archive` | 归档部署，操作幂等 |
| 触发执行 | `POST /deployments/{deployment_id}/run` | 手动触发一次执行 |
| 暂停 Deployment | `POST /deployments/{deployment_id}/pause` | 停止定时触发 |
| 恢复 Deployment | `POST /deployments/{deployment_id}/unpause` | 将暂停状态恢复为活跃 |

### Deployment Run 操作

| 操作 | 方法与路径 | 说明 |
|---|---|---|
| 获取 Deployment Run | `GET /deployment_runs/{deployment_run_id}` | 查询单次执行详情 |
| 列出 Deployment Runs | `GET /deployments/{deployment_id}/runs` | 分页查询指定部署的执行记录 |

## 关键参数

### 创建 Deployment

创建接口详见 [创建 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-create.md)。

请求体主要字段如下：

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `name` | string | 是 | Deployment 名称，最长 256 字符 |
| `description` | string | 否 | 部署用途描述 |
| `agent` | object | 是 | 关联的 Agent，示例中包含 `id` 和 `version` |
| `environment_id` | string | 否 | 关联的 Environment ID |
| `schedule` | object | 否 | 定时触发配置；不传则为手动触发 |
| `initial_events` | array<object> | 是 | 触发时发送给 Agent 的初始事件列表，1-50 项 |
| `resources` | array<object> | 否 | 挂载文件资源列表 |
| `vault_ids` | array<string> | 否 | 关联的 Vault ID 列表 |
| `metadata` | object | 否 | 业务自定义键值对 |

典型定时触发配置：

```json
{
  "type": "cron",
  "expression": "0 9 * * 1-5",
  "timezone": "Asia/Shanghai"
}
```

含义：每周一到周五 09:00，按 `Asia/Shanghai` 时区触发。

### 更新 Deployment

更新接口使用 `POST /deployments/{deployment_id}`，字段与创建基本一致，但均为可选。常见用法：

- 修改 `name`、`description`
- 替换绑定的 `agent`
- 修改 `environment_id`
- 调整 `schedule`
- 更新 `initial_events`、`resources`、`vault_ids`、`metadata`

其中：

- `schedule: null` 表示清除定时触发，变为手动触发。
- `environment_id` 支持传 `null`。
- 已归档 Deployment 不能更新，会返回 `409 DEPLOYMENT_STATE_CONFLICT`。

### 列出 Deployment

列表接口支持以下查询参数：

| 参数 | 类型 | 说明 |
|---|---|---|
| `agent_id` | string | 按 Agent ID 筛选 |
| `keyword` | string | 按 ID 或名称模糊搜索 |
| `status` | string | 按状态筛选：`active` 或 `paused` |
| `include_archived` | boolean | 是否包含已归档 Deployment，默认 `false` |
| `limit` | integer | 每页数量，最大 100，默认 20 |
| `page` | string | 分页游标 |
| `created_at[gte]` | string | 创建时间下界，RFC 3339 |
| `created_at[lte]` | string | 创建时间上界，RFC 3339 |

响应使用：

```json
{
  "data": [],
  "next_page": null
}
```

当 `next_page` 不为 `null` 时，将其作为下一次请求的 `page` 参数继续分页。

## 使用方式

### 1. 创建一个定时 Deployment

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

创建成功后返回 Deployment 对象，关键字段包括：

| 字段 | 说明 |
|---|---|
| `id` | Deployment ID，例如 `depl_xxx` |
| `type` | 固定为 `deployment` |
| `status` | `active` 或 `paused` |
| `agent` | 关联 Agent 信息 |
| `schedule` | 定时触发配置 |
| `archived_at` | 归档时间；未归档时为 `null` |
| `created_at` / `updated_at` | ISO 8601 时间戳 |
| `request_id` | 请求唯一标识，排查问题时使用 |

### 2. 手动触发一次执行

手动触发接口详见 [触发 Deployment Run](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-run.md)。

```bash
curl -X POST "$AGENTSTUDIO_URL/deployments/depl_xxx/run" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

返回 Deployment Run 对象：

```json
{
  "id": "drun_xxx",
  "type": "deployment_run",
  "deployment_id": "depl_xxx",
  "agent": {
    "id": "agent_xxx",
    "version": 13
  },
  "session_id": null,
  "trigger_source": "manual",
  "status": "running",
  "error": null,
  "started_at": "2026-07-28T02:00:00Z",
  "finished_at": null,
  "request_id": "req_xxx"
}
```

注意：

- `session_id` 在异步 Session 创建完成前可能为 `null`。
- `trigger_source` 可为 `manual` 或 `schedule`。
- 并发触发冲突会返回 `409 DEPLOYMENT_TRIGGER_CONFLICT`。

### 3. 查询执行结果

获取单次执行：

```bash
curl "$AGENTSTUDIO_URL/deployment_runs/drun_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

列出某个 Deployment 的执行记录：

```bash
curl "$AGENTSTUDIO_URL/deployments/depl_xxx/runs?limit=20" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

Deployment Run 的状态字段在列表文档中明确为：

| 状态 | 说明 |
|---|---|
| `running` | 运行中 |
| `succeeded` | 运行成功 |
| `failed` | 运行失败 |

失败时 `error` 字段返回错误信息；未结束时 `finished_at` 为 `null`。

### 4. 暂停、恢复与归档

暂停：

```bash
curl -X POST "$AGENTSTUDIO_URL/deployments/depl_xxx/pause" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

恢复：

```bash
curl -X POST "$AGENTSTUDIO_URL/deployments/depl_xxx/unpause" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

归档：

```bash
curl -X POST "$AGENTSTUDIO_URL/deployments/depl_xxx/archive" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

行为说明：

- 暂停后 `status` 为 `paused`，定时触发的 `next_run_at` 为 `null`。
- 恢复后 Deployment 回到 `active`。
- 归档操作幂等，归档后不可触发。
- 已归档 Deployment 不能更新、暂停或恢复。

## 状态与生命周期

Deployment 的运行状态和归档状态是两个维度：

| 字段 | 含义 |
|---|---|
| `status` | `active` 或 `paused` |
| `archived_at` | 是否为 `null` 表示是否已归档 |
| `paused_reason` | 暂停原因，仅暂停状态时返回 |

建议开发者判断是否可触发时，同时检查：

1. `archived_at == null`
2. `status == "active"`
3. 是否存在并发触发冲突

## 限制和注意事项

- `name` 最长 256 字符。
- `initial_events` 创建时必填，数量为 1-50 项。
- 列表分页 `limit` 最大 100，默认 20。
- 不传 `schedule` 表示手动触发。
- 更新时 `schedule: null` 表示清除定时触发。
- 暂停只停止定时触发并保留配置；归档后不可触发。
- 所有响应中的 `request_id` 建议在日志中保留，便于问题排查。
- 常见错误码：
  - `400 InvalidParameter`：参数缺失或非法。
  - `401 InvalidApiKey`：API Key 无效。
  - `404 DEPLOYMENT_NOT_FOUND`：Deployment 不存在。
  - `404 DEPLOYMENT_RUN_NOT_FOUND`：Deployment Run 不存在。
  - `409 DEPLOYMENT_STATE_CONFLICT`：状态冲突，例如操作已归档 Deployment。
  - `409 DEPLOYMENT_TRIGGER_CONFLICT`：并发触发冲突。

> **注意**：部分文档的 `schedule` 示例存在不一致。创建、获取、列出、暂停等文档使用 `{ "type": "cron", "expression": "...", "timezone": "..." }`，而归档和恢复文档的响应示例使用 `{ "cron": "..." }`。开发时建议优先按创建接口和主流程示例中的 `type`、`expression`、`timezone` 结构处理，并以实际 API 返回为准。

> **注意**：`paused_reason` 的类型在不同文档中不完全一致。多数文档标注为 `object | null`，暂停接口示例为 `{ "type": "manual" }`；归档和恢复文档中标注为 `string | null`。客户端解析时应避免强依赖单一类型，建议兼容对象、字符串和 `null`。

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


