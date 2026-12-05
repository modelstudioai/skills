# managed agents api session api

Session API 是百炼 Managed Agents 的会话管理接口，用于创建、查询、更新和归档智能体运行实例。每个 Session 绑定一个智能体快照与运行环境，通过状态机驱动生命周期；Event API 负责会话内的消息收发与实时事件订阅。两者配合构成完整的智能体交互链路。

## 核心概念

**Session**（会话）是智能体的一次运行实例，ID 格式为 `sesn_<ULID>`。创建时拍摄智能体最新版本的完整快照，支持会话级配置覆盖。

**Event**（事件）是会话内的原子记录，由客户端写入或服务端推送，ID 前缀为 `msg_` 或 `out_`。

### 状态机

会话通过 `status` 字段标识当前状态，状态变更经 SSE 的 `session_status` 事件推送：

| 状态 | 触发条件 | 可执行操作 |
|---|---|---|
| `idle` | 创建完成 / 上一轮处理结束 | 发送消息、归档、删除 |
| `running` | 收到用户消息，智能体开始处理 | 中断、审批工具调用、回填函数结果 |
| `terminated` | 归档调用 / 不可恢复错误（终态） | 查询事件历史、删除会话 |

`stop_reason` 仅在 `status=idle` 时有意义，取值为 `end_turn`（正常结束）、`requires_action`（等待工具审批/函数回填）、`retries_exhausted`（重试耗尽）。详见 [Session and Event](../../raw/application-api-reference/managed-agents-api/session-api.md)。

## 会话操作

### 创建 Session

`POST /sessions`

关键请求参数：

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `agent.id` | string | 是 | Agent ID，格式 `agent_xxx` |
| `agent.version` | integer | 否 | 锁定版本号，不传使用最新版本 |
| `environment_id` | string | 是 | 运行环境 ID，需预热完成 |
| `sandbox.enable_snapshot` | boolean | 条件 | 沙箱快照持久化开关；挂载 Git 仓库时必须为 `true` |
| `sandbox.snapshot_persistent_seconds` | integer | 条件 | 快照保留秒数，86400～2592000（1～30 天） |
| `resources` | array | 否 | 创建时挂载的资源（文件/记忆库/Git 仓库） |
| `vault_ids` | array\<string\> | 否 | Vault ID 列表，注入密钥到运行环境 |
| `environment_variables` | object | 否 | 运行时环境变量，沙箱代码可直接读取 |
| `mcp_configs` | array | 否 | 会话级 MCP 请求头 |
| `title` | string | 否 | 会话标题 |
| `metadata` | object | 否 | 业务自定义键值 |

```bash
curl -X POST "$AGENTSTUDIO_URL/sessions" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "agent": {"type": "agent", "id": "agent_xxx"},
    "environment_id": "env_xxx",
    "title": "数据分析任务",
    "resources": [
      {"type": "file", "file_id": "file_xxx", "mount_path": "/uploads/data.csv"}
    ]
  }'
```

完整参数与资源挂载规则见 [创建 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-create.md)。

### 获取 / 列出 / 更新 / 归档 / 删除

| 操作 | 端点 | 要点 |
|---|---|---|
| 获取 | `GET /sessions/{session_id}` | 返回完整快照、资源列表、状态 |
| 列出 | `GET /sessions` | 按 `created_at` 倒序分页；支持 `agent_id`、`statuses[]`、时间范围过滤 |
| 更新 | `POST /sessions/{session_id}` | 可改 `title`/`metadata`/`environment_variables`/`vault_ids`/`agent` patch/`mcp_configs`；**唯一触发 `session.updated` 事件的操作** |
| 归档 | `POST /sessions/{session_id}/archive` | 软归档，`status` → `terminated`，事件历史保留 |
| 删除 | `DELETE /sessions/{session_id}` | 硬删除，元数据+事件+资源副本全部清除，不可恢复 |

更新接口的 `agent` patch 仅允许 `system`/`tools`/`mcp_servers`/`skills` 四个覆盖字段，携带 `id`/`version`/`model` 等会返回 `invalid_parameter`。子字段语义：省略=保留已有覆盖，`null`=删除覆盖回退源配置，`[]`=明确覆盖为空。详见 [更新 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-update.md)。

## 会话资源管理

资源分三类：**文件**（`file`）、**记忆库**（`memory_store`）、**Git 仓库**（`git_repository`）。

| 操作 | 端点 | 限制 |
|---|---|---|
| 运行时挂载文件 | `POST /sessions/{id}/resources` | 仅文件支持运行时挂载；路径须以 `/uploads/` 开头 |
| 列出资源 | `GET /sessions/{id}/resources` | 分页，limit 1～1000 |
| 查询资源详情 | `GET /sessions/{id}/resources/{rid}` | — |
| 更新 Git 凭据 | `POST /sessions/{id}/resources/{rid}` | 仅接受 `authorization_token`，其他字段不可改 |
| 卸载文件 | `DELETE /sessions/{id}/resources/{rid}` | 仅文件可单独卸载；Git 仓库和记忆库不能单独卸载 |

> **注意**：Git 仓库只能在创建会话时绑定，创建后不能新增、删除或改绑 URL/mount_path/checkout。单个会话最多 10 个 Git 仓库。挂载 Git 仓库必须同时开启 `sandbox.enable_snapshot=true` 并设置 `snapshot_persistent_seconds`。

文件挂载后服务端会复制内部副本，实际路径加 `/mnt/session` 前缀（如 `/mnt/session/uploads/data.csv`）。运行时挂载不产生会话事件。详见 [运行时挂载文件](../../raw/application-api-reference/managed-agents-api/session-api/session-resource-create.md)。

## Event API

### 发送事件

`POST /sessions/{session_id}/events`

请求体顶层只有 `input` 字段，为事件数组（长度 1-50）。支持的客户端事件类型：

| type | role | 用途 |
|---|---|---|
| `message` | `user` | 发送用户消息，触发 `running` |
| `interrupt` | `user` | 中断当前轮，回到 `idle` |
| `tool_approval_response` | `user` | 回应工具审批（`allow`/`deny`） |
| `function_call_output` | `tool` | 回填自托管函数执行结果 |
| `tool_call_output` | `tool` | 回填平台内置工具执行结果 |

消息内容通过 `content` 数组承载 ContentBlock，支持 `text`、`image`、`video`、`file`、`data` 等类型。`audio` 仅出现在服务端推送中，不能作为客户端输入。`file` 类型不支持 base64，必须使用已上传的 `file_id`。

> **注意**：`POST /events` 返回 200 仅表示事件入队成功，不代表智能体已开始处理或审批已生效。实际结果需通过 SSE 事件流或 `GET /events` 观察。

### 订阅 SSE 事件流

`GET /sessions/{session_id}/events/stream`（需 `Accept: text/event-stream`）

连接建立后立即下发 `: connected` 注释行。服务端推送的事件类型包括：`message`、`reasoning`、`tool_call`、`tool_call_output`、`tool_approval_request`、`function_call`、`mcp_call`、`session_status`、`error` 等。

默认每个事件生成完成后下发一帧完整 Message。通过 `event_deltas[]` 查询参数可为指定类型开启增量流式推送：

```bash
curl -N "$AGENTSTUDIO_URL/sessions/sesn_xxx/events/stream" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Accept: text/event-stream" \
  --data-urlencode 'event_deltas[]=message'
```

### 列出历史事件

`GET /sessions/{session_id}/events`

支持 `types` 过滤、`order`（asc/desc）、时间窗口（`created_at[gt/gte/lt/lte]`）、分页（limit 最大 100）。返回结构同 SSE 帧的 `data`。用 `types=error` 可补拉运行期错误，错误详情在 Message 顶层 `error` 对象中。

## 限制与注意事项

- **Vault 密钥名冲突**：同一会话绑定多个 Vault 时，不同 Vault 的 `secret_name` 不能重复，也不能使用前缀相同的名称（如 `API_KEY` 与 `API_KEY_V2`），否则返回 400。
- **工具审批复合身份**：`tool_approval_response` 的 `batch_id` + `call_id` 共同标识一次审批，不能只按 `call_id` 匹配或做会话级去重。工具审批仅支持主智能体，不支持子智能体。
- **环境预热**：运行环境配置预装包时可能需要预热，准备中的环境不可被会话绑定（返回 `invalid_parameter`）。
- **归档 vs 删除**：归档保留事件历史可查询；删除不可恢复。需要审计追溯时使用归档。
- **记忆库 provider**：只接受 `default` 或 `agentstudio_memory`，传 `null`/空串/其他值返回参数错误。`project_ids` 为空数组时使用预置默认规则（有效期 180 天），不表示关闭抽取。

## 来源文档

- [Session and Event](../../raw/application-api-reference/managed-agents-api/session-api.md) · [官网](https://help.aliyun.com/zh/model-studio/session-api)
- [创建 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-create.md) · [官网](https://help.aliyun.com/zh/model-studio/session-create)
- [获取 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-get.md) · [官网](https://help.aliyun.com/zh/model-studio/session-get)
- [列出 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-list.md) · [官网](https://help.aliyun.com/zh/model-studio/session-list)
- [更新 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-update.md) · [官网](https://help.aliyun.com/zh/model-studio/session-update)
- [删除 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/session-delete)
- [归档 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/session-archive)
- [运行时挂载文件](../../raw/application-api-reference/managed-agents-api/session-api/session-resource-create.md) · [官网](https://help.aliyun.com/zh/model-studio/session-resource-create)
- [查询会话资源详情](../../raw/application-api-reference/managed-agents-api/session-api/session-resource-get.md) · [官网](https://help.aliyun.com/zh/model-studio/session-resource-get)
- [列出会话资源](../../raw/application-api-reference/managed-agents-api/session-api/session-resource-list.md) · [官网](https://help.aliyun.com/zh/model-studio/session-resource-list)
- [更新 Git 仓库凭据](../../raw/application-api-reference/managed-agents-api/session-api/session-resource-update.md) · [官网](https://help.aliyun.com/zh/model-studio/session-resource-update)
- [卸载会话文件](../../raw/application-api-reference/managed-agents-api/session-api/session-resource-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/session-resource-delete)
- [发送 Event](../../raw/application-api-reference/managed-agents-api/session-api/event-post.md) · [官网](https://help.aliyun.com/zh/model-studio/event-post)
- [订阅 Event SSE 事件流](../../raw/application-api-reference/managed-agents-api/session-api/event-sse-stream.md) · [官网](https://help.aliyun.com/zh/model-studio/event-sse-stream)
- [列出 Event](../../raw/application-api-reference/managed-agents-api/session-api/event-list.md) · [官网](https://help.aliyun.com/zh/model-studio/event-list)


