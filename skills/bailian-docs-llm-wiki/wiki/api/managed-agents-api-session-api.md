# managed agents api session api

Session API 是百炼 Managed Agents 的会话管理接口，用于创建、查询、更新、归档和删除智能体运行实例，并通过 Event API 驱动会话内的消息交互与工具调用流程。Session 绑定智能体快照与运行环境，由平台维护 `idle → running → idle/terminated` 状态机；Event 是会话内的原子记录，支持客户端写入与服务端 SSE 实时推送。

## 核心概念

### Session（会话）

会话是智能体的一次运行实例。创建时拍摄智能体最新版本的完整快照，后续智能体版本变更不影响已有会话。会话 ID 格式为 `sesn_<ULID>`。

### Event（事件）

事件是会话内的原子操作记录，包括用户消息、助手输出、工具调用、状态变更等。事件 ID 前缀为 `msg_` 或 `out_`。客户端通过 POST 写入事件，通过 GET 或 SSE 读取事件。

### 状态机

| 状态 | 触发条件 | 可执行操作 |
|------|----------|-----------|
| `idle` | 创建完成 / 上一轮处理结束 | 发送消息、归档、删除 |
| `running` | 收到用户消息，智能体开始处理 | 中断、审批工具调用、回填函数结果 |
| `terminated` | 归档调用 / 不可恢复错误（终态） | 查询事件历史、删除会话 |

状态变化通过 SSE 的 `session_status` 事件推送。回到 `idle` 时携带 `stop_reason`：

- `end_turn`：本轮正常结束
- `requires_action`：等待工具审批或函数结果回填，附带 `pending_batch_id` 和 `pending_call_ids`
- `retries_exhausted`：重试耗尽，本轮失败

详见 [Session and Event](../../raw/application-api-reference/managed-agents-api/session-api.md) 中的状态机定义。

## API 端点总览

### 会话生命周期

| 操作 | 方法 | 端点 | 说明 |
|------|------|------|------|
| 创建 | POST | `/sessions` | 绑定智能体与环境，初始 `idle` |
| 获取 | GET | `/sessions/{session_id}` | 返回元数据、智能体快照、资源列表 |
| 列出 | GET | `/sessions` | 分页，按 `created_at` 倒序，支持状态/智能体/时间过滤 |
| 更新 | POST | `/sessions/{session_id}` | 修改 title、metadata、环境变量、Vault、会话级配置覆盖 |
| 归档 | POST | `/sessions/{session_id}/archive` | 软归档，进入 `terminated`，事件历史保留 |
| 删除 | DELETE | `/sessions/{session_id}` | 硬删除，所有数据不可恢复 |

### 会话资源

| 操作 | 方法 | 端点 |
|------|------|------|
| 运行时挂载文件 | POST | `/sessions/{session_id}/resources` |
| 列出资源 | GET | `/sessions/{session_id}/resources` |
| 查询资源详情 | GET | `/sessions/{session_id}/resources/{resource_id}` |
| 更新 Git 凭据 | POST | `/sessions/{session_id}/resources/{resource_id}` |
| 卸载文件 | DELETE | `/sessions/{session_id}/resources/{resource_id}` |

### 事件

| 操作 | 方法 | 端点 |
|------|------|------|
| 发送事件 | POST | `/sessions/{session_id}/events` |
| 列出事件 | GET | `/sessions/{session_id}/events` |
| SSE 订阅 | GET | `/sessions/{session_id}/events/stream` |

## 创建会话：关键参数

创建会话是使用 Session API 的入口，详细参数见 [创建 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-create.md)。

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
    ],
    "vault_ids": ["vlt_xxx"],
    "environment_variables": {"LOG_LEVEL": "info"}
  }'
```

**必填字段：**

- `agent.id`：智能体 ID（`agent_xxx`），可选 `version` 锁定版本
- `environment_id`：运行环境 ID，环境需预热完成后才可绑定

**可选字段：**

| 字段 | 说明 |
|------|------|
| `title` | 会话标题 |
| `resources` | 创建时挂载的资源（文件 / 记忆库 / Git 仓库） |
| `sandbox` | 沙箱快照持久化配置 |
| `vault_ids` | Vault ID 列表，注入密钥到运行环境 |
| `metadata` | 业务自定义键值，不影响模型行为 |
| `environment_variables` | 注入沙箱的环境变量 |
| `mcp_configs` | 会话级 MCP 请求头 |

### 资源类型

**文件**：`mount_path` 必须以 `/uploads/` 开头，实际路径加 `/mnt/session` 前缀。服务端复制内部副本。

**Git 仓库**：`mount_path` 以 `/workspace/` 开头，支持分支检出（`{"type":"branch","name":"main"}`）或提交检出（`{"type":"commit","sha":"<SHA>"}`）。单会话最多 10 个 Git 仓库。

> **注意**：挂载 Git 仓库时必须同时设置 `sandbox.enable_snapshot=true` 和 `snapshot_persistent_seconds`（86400～2592000 秒），API 不会自动补齐。Git 仓库只能在创建时绑定，创建后不能新增、删除或改绑 URL/mount_path/checkout。

**记忆库**：支持内置记忆（`provider: default`）和百炼记忆（`provider: agentstudio_memory`）。百炼记忆需已开通百炼记忆服务，`entity_id` 必填。

### 沙箱快照

`sandbox.enable_snapshot=true` 开启快照持久化，`snapshot_persistent_seconds` 指定保留时间（1～30 天）。获取会话时响应中包含 `is_persisting`、`predict_release_time` 及累计时长统计。

## 会话更新与会话级配置覆盖

更新接口（POST `/sessions/{session_id}`）支持修改 `title`、`metadata`、`environment_variables`、`vault_ids`、`agent`（会话级配置 patch）和 `mcp_configs`。数组与对象字段整体替换，空值清空。

**会话级配置 patch** 只允许携带 `system` / `tools` / `mcp_servers` / `skills`，不生成智能体新版本：

| 取值 | 效果 |
|------|------|
| 省略 | 保留已有覆盖 |
| `null` | 删除覆盖，重新继承智能体源配置 |
| `[]` | 明确覆盖为空 |
| `""` (仅 system) | 使用空提示词 |

> **注意**：`resources` 不能在更新接口中修改。Git 仓库凭据轮换需使用专用的 [更新 Git 仓库凭据](../../raw/application-api-reference/managed-agents-api/session-api/session-resource-update.md) 接口。会话更新是唯一触发 `session.updated` 事件的操作。

## 事件交互

### 发送事件

请求体顶层只有 `input` 字段，为事件数组（长度 1-50）。支持的客户端事件类型：

| type | role | 用途 |
|------|------|------|
| `message` | `user` | 发送用户消息，触发 `running` |
| `interrupt` | `user` | 中断当前轮，回到 `idle` |
| `tool_approval_response` | `user` | 回应工具审批（allow/deny） |
| `function_call_output` | `tool` | 回填自托管函数执行结果 |
| `tool_call_output` | `tool` | 回填平台内置工具执行结果 |

消息内容（`content`）为 ContentBlock 数组，支持 `text`、`image`、`video`、`file`、`data` 等类型。`file` 类型需提供 `file_id` + `filename`，不支持 base64 输入。

> **注意**：POST 返回 200 仅表示事件入队成功，不代表智能体已开始处理或审批已生效。实际处理结果需通过 SSE 事件流或 GET events 观察。`tool_approval_response` 的 `batch_id` 与 `call_id` 共同标识一次审批，不能只按 `call_id` 匹配。

### SSE 事件流

通过 GET `/sessions/{session_id}/events/stream`（`Accept: text/event-stream`）订阅实时事件。连接建立后立即下发 `: connected` 注释行。

服务端推送的事件类型包括：`message`（助手输出）、`reasoning`（思考过程）、`tool_call`、`tool_approval_request`、`function_call`、`mcp_call`、`session_status`、`error` 等。

默认每个事件生成完成后下发一帧完整 Message。可通过 `event_deltas[]` 查询参数开启增量流：

```bash
curl -N "$AGENTSTUDIO_URL/sessions/sesn_xxx/events/stream" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Accept: text/event-stream" \
  --data-urlencode 'event_deltas[]=message'
```

### 列出历史事件

GET `/sessions/{session_id}/events` 支持按类型（`types`）、时间窗口（`created_at[gt/gte/lt/lte]`）、排序（`order=asc/desc`）过滤，分页返回。返回结构同 SSE 帧的 `data`。

## 资源管理

### 运行时挂载与卸载

仅文件支持运行时动态挂载（POST）和单独卸载（DELETE）。挂载时服务端复制内部副本，响应中的 `file_id` 为副本 ID，与请求中的原始 ID 不同。此操作不产生会话事件。

Git 仓库和记忆库只能在创建会话时绑定，不能单独卸载。归档后仍可查询资源信息，删除会话时一并清除。

### Git 凭据轮换

POST `/sessions/{session_id}/resources/{resource_id}` 只接受 `authorization_token` 字段。携带 `url`、`mount_path`、`checkout` 等其他字段返回 400。查询接口不返回 `authorization_token`。

## 限制与注意事项

- **环境预热**：运行环境配置预装包时可能需要预热，准备中的环境不可被会话绑定（返回 `invalid_parameter`）
- **Vault 命名冲突**：同一会话绑定多个 Vault 时，不同 Vault 的 `secret_name` 不能重复，也不要使用前缀相同的名称（如 `API_KEY` 与 `API_KEY_V2`），否则返回 400
- **归档 vs 删除**：归档保留事件历史（`terminated` 终态），删除则清除所有数据不可恢复。需保留审计记录时使用归档
- **分页差异**：会话列表默认每页 20、最大 100；资源列表默认每页 100、最大 1000；事件列表默认每页 20、最大 100
- **工具审批范围**：工具审批仅支持主智能体，不支持在子智能体中使用
- **音频输入限制**：`audio` 类型的 ContentBlock 仅出现在服务端推送中（作为工具输出附件），不能作为客户端输入发送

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


