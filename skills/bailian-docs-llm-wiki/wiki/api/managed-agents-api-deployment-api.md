# managed agents api deployment api

Deployment API 用于将 Agent 绑定到部署配置，并通过定时或手动方式触发执行。它覆盖 Deployment 的创建、查询、更新、归档、暂停/恢复，以及 Deployment Run 的触发与执行记录查询。该 API 面向需要把 Agent 任务化、周期化运行的开发者场景。

## 功能范围

Deployment 本身不直接定义模型列表，而是通过 `agent` 字段绑定已有 Agent；实际可用能力取决于所绑定 Agent 的配置与版本。Deployment API 主要提供以下能力：

- 创建部署并绑定 Agent。
- 配置手动触发或 cron 定时触发。
- 查询、筛选和分页列出 Deployment。
- 更新部署配置，包括清除定时触发。
- 暂停、恢复和归档 Deployment。
- 手动触发一次执行，生成 Deployment Run。
- 查询单次或分页列出 Deployment Run。

接口总览可参考 [Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api.md)。

## 核心概念

### Deployment

Deployment 表示一个可触发的 Agent 部署配置，核心字段包括：

| 字段 | 说明 |
| --- | --- |
| `id` | Deployment ID，通常形如 `depl_xxx` |
| `type` | 固定为 `deployment` |
| `name` | 名称，最长 256 字符 |
| `description` | 用途描述 |
| `agent` | 绑定的 Agent，包含 `id` 和 `version` |
| `environment_id` | 可选 Environment ID |
| `schedule` | 定时触发配置；不传表示手动触发 |
| `initial_events` | 触发时发送给 Agent 的初始事件列表，1-50 项 |
| `resources` | 可选挂载文件资源 |
| `vault_ids` | 可选 Vault ID 列表 |
| `metadata` | 业务自定义键值对 |
| `status` | `active` 或 `paused` |
| `paused_reason` | 暂停原因，仅暂停状态返回 |
| `archived_at` | 归档时间；未归档为 `null` |
| `created_at` / `updated_at` | ISO 8601 时间戳 |

### Deployment Run

每次触发都会产生一个 Deployment Run，用于记录执行来源、关联会话和运行状态。

| 字段 | 说明 |
| --- | --- |
| `id` | Deployment Run ID，通常形如 `drun_xxx` |
| `type` | 固定为 `deployment_run` |
| `deployment_id` | 所属 Deployment ID |
| `agent` | 本次执行关联的 Agent 快照 |
| `session_id` | 异步 Session 创建完成前为 `null` |
| `trigger_source` | 触发来源，例如 `manual` 或 `schedule` |
| `status` | 运行状态，例如 `running`、`succeeded`、`failed` |
| `error` | 失败时返回错误信息 |
| `started_at` | 开始时间 |
| `finished_at` | 结束时间；运行中为 `null` |

## 关键参数

### 创建 Deployment

创建接口为 `POST /deployments`，详细字段见 [创建 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-create.md)。

必填参数：

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `name` | string | Deployment 名称，最长 256 字符 |
| `agent` | object | 关联 Agent，示例中包含 `id` 和 `version` |
| `initial_events` | array<object> | 初始事件列表，1-50 项 |

常用可选参数：

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `description` | string | 部署用途描述 |
| `environment_id` | string | 关联 Environment |
| `schedule` | object | 定时触发配置；不传则手动触发 |
| `resources` | array<object> | 挂载文件资源 |
| `vault_ids` | array<string> | 关联 Vault |
| `metadata` | object | 自定义业务元数据 |

定时触发示例中使用：

```json
{
  "type": "cron",
  "expression": "0 9 * * 1-5",
  "timezone": "Asia/Shanghai"
}
```

响应中的 `schedule` 还可能包含 `last_run_at` 和 `next_run_at`。

> **注意**：部分文档示例中的 `schedule` 使用 `{ "cron": "0 9 * * *" }`，而创建、获取、列出等文档使用 `{ "type": "cron", "expression": "...", "timezone": "..." }`。开发时建议优先按创建接口和主示例中的 `type` / `expression` / `timezone` 结构实现，并以实际 API 返回为准。

### 更新 Deployment

更新接口为 `POST /deployments/{deployment_id}`，详见 [更新 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-update.md)。

可更新字段包括：

- `name`
- `description`
- `agent`
- `environment_id`
- `schedule`
- `initial_events`
- `resources`
- `vault_ids`
- `metadata`

其中：

- `schedule: null` 表示清除定时触发，改为手动触发。
- `environment_id` 支持传 `null`。
- 已归档 Deployment 不能更新，会返回 `409 DEPLOYMENT_STATE_CONFLICT`。

### 查询与分页

列出 Deployment：`GET /deployments`

支持查询参数：

| 参数 | 说明 |
| --- | --- |
| `agent_id` | 按 Agent ID 筛选 |
| `keyword` | 按 ID 或名称模糊搜索 |
| `status` | `active` 或 `paused` |
| `include_archived` | 是否包含已归档，默认 `false` |
| `limit` | 每页数量，最大 100，默认 20 |
| `page` | 分页游标 |
| `created_at[gte]` | 创建时间下界，RFC 3339 |
| `created_at[lte]` | 创建时间上界，RFC 3339 |

列出 Deployment Runs：`GET /deployments/{deployment_id}/runs`

支持：

| 参数 | 说明 |
| --- | --- |
| `limit` | 最大 100，默认 20 |
| `page` | 分页游标 |

列表响应统一包含：

```json
{
  "data": [],
  "next_page": null
}
```

当 `next_page` 为 `null` 时表示没有更多数据。

## 使用方式

所有接口都需要先完成 Endpoint 与鉴权配置。请求头通常包含：

```http
Authorization: Bearer $DASHSCOPE_API_KEY
Content-Type: application/json
```

基础地址使用环境变量 `$AGENTSTUDIO_URL`。

### 创建定时部署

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

### 手动触发执行

手动触发接口为 `POST /deployments/{deployment_id}/run`，详见 [触发 Deployment Run](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-run.md)。

```bash
curl -X POST "$AGENTSTUDIO_URL/deployments/depl_xxx/run" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

触发成功后返回 Deployment Run。由于 Session 可能异步创建，刚触发时 `session_id` 可能为 `null`，后续可通过获取 Run 接口查询。

### 查询执行结果

获取单个 Run：

```bash
curl "$AGENTSTUDIO_URL/deployment_runs/drun_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

列出某个 Deployment 的执行记录：

```bash
curl "$AGENTSTUDIO_URL/deployments/depl_xxx/runs?limit=20" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

Run 状态可用于判断执行是否完成：

- `running`：运行中，`finished_at` 为 `null`
- `succeeded`：成功完成
- `failed`：失败，查看 `error`

### 暂停、恢复与归档

| 操作 | 端点 | 行为 |
| --- | --- | --- |
| 暂停 | `POST /deployments/{deployment_id}/pause` | 停止定时触发，状态变为 `paused` |
| 恢复 | `POST /deployments/{deployment_id}/unpause` | 将已暂停 Deployment 恢复为 `active` |
| 归档 | `POST /deployments/{deployment_id}/archive` | 归档 Deployment，操作幂等 |

暂停后，定时配置中的 `next_run_at` 会变为 `null`。归档后不可再触发，也不能更新、暂停或恢复。

## API 端点汇总

### Deployment 操作

| 操作 | 方法与端点 | 说明 |
| --- | --- | --- |
| 创建 | `POST /deployments` | 创建部署并绑定 Agent |
| 获取 | `GET /deployments/{deployment_id}` | 获取单个 Deployment |
| 列出 | `GET /deployments` | 分页查询 Deployment |
| 更新 | `POST /deployments/{deployment_id}` | 更新配置 |
| 归档 | `POST /deployments/{deployment_id}/archive` | 归档，幂等 |
| 触发 | `POST /deployments/{deployment_id}/run` | 手动触发一次执行 |
| 暂停 | `POST /deployments/{deployment_id}/pause` | 停止定时触发 |
| 恢复 | `POST /deployments/{deployment_id}/unpause` | 恢复活跃状态 |

### Deployment Run 操作

| 操作 | 方法与端点 | 说明 |
| --- | --- | --- |
| 获取 Run | `GET /deployment_runs/{deployment_run_id}` | 获取单次执行详情 |
| 列出 Runs | `GET /deployments/{deployment_id}/runs` | 分页列出执行记录 |

## 限制和注意事项

1. **初始事件数量限制**  
   `initial_events` 在创建时必填，长度为 1-50 项。更新时如果传入该字段，也应满足同样限制。

2. **名称长度限制**  
   `name` 最长 256 字符。

3. **分页限制**  
   `limit` 最大 100，默认 20。翻页使用响应中的 `next_page` 作为下一次请求的 `page`。

4. **归档状态独立于 `status`**  
   Deployment 的 `status` 为 `active` 或 `paused`，是否归档由 `archived_at` 表示。不要仅依赖 `status` 判断是否可触发。

5. **归档后不可变更或触发**  
   已归档 Deployment 更新、暂停、恢复会返回状态冲突。归档接口本身是幂等操作。

6. **并发触发冲突**  
   手动触发时可能返回 `409 DEPLOYMENT_TRIGGER_CONFLICT`，表示并发触发冲突。调用方应避免重复提交或做好重试控制。

7. **Run 的 Session 异步创建**  
   触发后 `session_id` 可能暂时为 `null`，需要后续查询 Run 获取最终关联会话。

8. **常见错误码**

| HTTP 状态码 | 错误码 | 场景 |
| --- | --- | --- |
| 400 | `InvalidParameter` | 参数缺失或非法 |
| 401 | `InvalidApiKey` | API Key 无效 |
| 404 | `DEPLOYMENT_NOT_FOUND` | Deployment 不存在 |
| 404 | `DEPLOYMENT_RUN_NOT_FOUND` | Deployment Run 不存在 |
| 409 | `DEPLOYMENT_STATE_CONFLICT` | 归档状态下执行不允许的状态变更 |
| 409 | `DEPLOYMENT_TRIGGER_CONFLICT` | 并发触发冲突 |

> **注意**：`paused_reason` 在多数文档中定义为 `object | null`，但恢复和归档文档中字段说明写为 `string | null`；暂停示例返回的是 `{ "type": "manual" }`。集成时建议按对象或空值处理，避免只按字符串解析。

## 来源文档

- [Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-api)
- [创建 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-create.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-create)
- [列出 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-list.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-list)
- [更新 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-update.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-update)
- [触发 Deployment Run](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-run.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-run)
- [暂停 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-pause.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-pause)
- [恢复 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-unpause.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-unpause)
- [归档 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-archive)
- [获取 Deployment Run](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-get-run.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-get-run)
- [列出 Deployment Runs](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-list-runs.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-list-runs)
- [获取 Deployment](../../raw/application-api-reference/managed-agents-api/deployment-api/deployment-get.md) · [官网](https://help.aliyun.com/zh/model-studio/deployment-get)


