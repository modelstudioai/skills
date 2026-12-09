# managed agents api session api

Session API 是百炼 Managed Agents 的会话管理接口，用于创建、查询、更新、归档和删除智能体会话，并通过 Event API 驱动消息交互与实时事件订阅。Session 绑定智能体快照与运行环境，由平台维护 `idle` → `running` → `terminated` 状态机；Event 是会话内的原子记录，支持客户端写入和服务端 SSE 推送。

## 核心概念

- **Session**：智能体的一次运行实例，创建时拍摄智能体最新版本的完整快照，支持会话级配置覆盖。
- **Event**：会话内的原子操作记录，包括用户消息、工具调用、审批裁决、状态变更等。
- **Resource**：会话挂载的资源（文件、记忆库、Git 仓库），在沙箱中可被智能体访问。

详见 [Session and Event](../../raw/application-api-reference/managed-agents-api/session-api.md)。

## 会话状态机

| 状态 | 触发条件 | 可执行操作 |
|------|----------|-----------|
| `idle` | 创建完成或上一轮处理结束 | 发送消息、归档、删除 |
| `running` | 收到用户消息，智能体开始处理 | 中断、审批工具调用、回填函数结果 |
| `terminated` | 归档或不可恢复错误（终态） | 查询事件历史、删除会话 |

状态变化通过 SSE 的 `session_status` 事件推送。回到 `idle` 时携带 `stop_reason`：

- `end_turn`：模型主动结束
- `requires_action`：等待工具审批或函数结果回填，附带 `pending_batch_id` 和 `pending_call_ids`
- `retries_exhausted`：重试耗尽

## 会话生命周期接口

### 创建 Session

```
POST /sessions
```

关键参数：

| 参数 | 类型 | 说明 |
|------|------|------|
| `agent.id` | string（必填） | Agent ID，格式 `agent_xxx` |
| `agent.version` | integer | 锁定版本号，不传使用最新版本 |
| `environment_id` | string（必填） | 运行环境 ID，环境需预热完成 |
| `sandbox.enable_snapshot` | boolean | 是否开启沙箱快照持久化；挂载 Git 仓库时必须为 `true` |
| `sandbox.snapshot_persistent_seconds` | integer | 快照保留时间，86400～2592000 秒（1～30 天） |
| `resources` | array | 创建时挂载的文件、记忆库、Git 仓库 |
| `vault_ids` | array\<string\> | Vault ID 列表，注入密钥到运行环境 |
| `environment_variables` | object | 环境变量键值对，沙箱代码可直接读取 |
| `mcp_configs` | array | 会话级 MCP 请求头 |
| `title` | string | 会话标题 |
| `metadata` | object | 业务自定义键值 |

详见 [创建 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-create.md)。

### 获取 / 列出 / 更新 / 归档 / 删除

| 操作 | 端点 | 要点 |
|------|------|------|
| 获取 | `GET /sessions/{session_id}` | 返回完整快照、资源列表、状态与 `stop_reason` |
| 列出 | `GET /sessions` | 按 `created_at` 倒序分页，支持 `agent_id`、`statuses[]`、时间范围过滤 |
| 更新 | `POST /sessions/{session_id}` | 可改 `title`、`metadata`、`environment_variables`、`vault_ids`、`agent` patch、`mcp_configs`；是唯一触发 `session.updated` 事件的操作 |
| 归档 | `POST /sessions/{session_id}/archive` | 软归档，进入 `terminated` 终态，事件历史仍可查询 |
| 删除 | `DELETE /sessions/{session_id}` | 硬删除，事件历史与内部资源一并清除，不可恢复 |

> **注意**：更新接口的 `agent` patch 只能携带 `system` / `tools` / `mcp_servers` / `skills`，不能修改 `id`、`version`、`model` 等字段。数组与对象字段整体替换，空值清空。`resources` 不能在更新接口中修改。

## 会话资源管理

### 支持的资源类型

| 类型 | 创建时绑定 | 运行时挂载 | 单独卸载 | 凭据更新 |
|------|:---:|:---:|:---:|:---:|
| `file` | ✅ | ✅ | ✅ | — |
| `memory_store` | ✅ | ❌ | ❌ | — |
| `git_repository` | ✅ | ❌ | ❌ | ✅（仅 `authorization_token`） |

### 资源接口一览

| 操作 | 端点 |
|------|------|
| 运行时挂载文件 | `POST /sessions/{session_id}/resources` |
| 列出资源 | `GET /sessions/{session_id}/resources` |
| 查询资源详情 | `GET /sessions/{session_id}/resources/{resource_id}` |
| 更新 Git 凭据 | `POST /sessions/{session_id}/resources/{resource_id}` |
| 卸载文件 | `DELETE /sessions/{session_id}/resources/{resource_id}` |

文件挂载路径必须以 `/uploads/` 开头，实际路径加 `/mnt/session` 前缀。Git 仓库挂载路径以 `/workspace/` 开头，单个会话最多 10 个 Git 仓库。

> **注意**：挂载 Git 仓库必须同时设置 `sandbox.enable_snapshot=true` 和 `snapshot_persistent_seconds`，API 不会自动补齐。Git 仓库创建后不能新增、删除或改绑 URL / mount_path / checkout，仅可通过 [更新 Git 仓库凭据](../../raw/application-api-reference/managed-agents-api/session-api/session-resource-update.md) 轮换令牌。

## Event 交互

### 发送 Event

```
POST /sessions/{session_id}/events
```

请求体顶层只有 `input`（事件数组，长度 1–50）。客户端可发送的事件类型：

| type | role | 用途 |
|------|------|------|
| `message` | `user` | 发送用户消息，触发 `running` |
| `interrupt` | `user` | 中断当前轮，回到 `idle` |
| `tool_approval_response` | `user` | 回应工具审批（`allow` / `deny`） |
| `function_call_output` | `tool` | 回填自托管函数执行结果 |
| `tool_call_output` | `tool` | 回填自托管平台内置工具结果 |

消息内容（`content`）为 ContentBlock 数组，支持 `text`、`image`、`video`、`file`、`data` 等类型。`audio` 仅出现在服务端推送中，不能作为客户端输入。

> **注意**：200 响应仅表示事件入队成功，不代表智能体已开始处理或审批已生效。实际处理结果需通过 SSE 事件流或 GET events 观察。`tool_approval_response` 的 `batch_id` 与 `call_id` 共同标识一次审批，不能只按 `call_id` 匹配。

### 订阅 SSE 事件流

```
GET /sessions/{session_id}/events/stream
Accept: text/event-stream
```

连接建立后立即下发 `: connected` 注释行，随后实时推送事件。服务端推送的主要事件类型：

| type | 含义 |
|------|------|
| `message` | 助手输出消息（可流式分块） |
| `reasoning` | 助手思考过程 |
| `tool_call` / `tool_call_output` | 内置工具调用与结果 |
| `tool_approval_request` | 工具审批请求 |
| `function_call` | 自托管函数调用请求 |
| `mcp_call` / `mcp_call_output` | MCP 工具调用与结果 |
| `session_status` | 状态变更，含 `stop_reason` 与 `turn_usage` |
| `error` | 运行期错误 |

`turn_usage` 在 `idle` / `terminated` 时可选携带，汇总本轮运行时长、步骤数、模型 Token 用量和工具调用统计。账单以计费数据为准，`turn_usage` 仅供观测参考。

### 列出 Event

```
GET /sessions/{session_id}/events
```

分页查询历史事件，支持 `types` 过滤、`order`（asc/desc）、时间窗口过滤。返回结构同 SSE 帧的 `data`。

## 限制与注意事项

1. **环境预热**：运行环境配置预装包时需预热完成才能绑定会话，否则返回 `invalid_parameter`。
2. **Vault 命名冲突**：同一会话绑定多个 Vault 时，不同 Vault 的 `secret_name` 不能重复，也不能使用前缀相同的名称（如 `API_KEY` 与 `API_KEY_V2`），否则返回 400。
3. **记忆库 provider**：只接受 `default` 或 `agentstudio_memory`，显式传 `null` 或空串会返回参数错误。
4. **Git 仓库 URL 格式**：使用 `authorization_token` 时地址必须包含用户名（如 `https://username@gitlab.com/...`），不能包含密码或 Token。
5. **分页上限**：Session 列表每页最大 100；资源列表每页最大 1000；Event 列表每页最大 100。
6. **归档 vs 删除**：归档保留事件历史可查询；删除不可恢复，需保留历史请用归档。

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
- [卸载会话文件](../../raw/application-api-reference/managed-agents-api/session-api/session-resource-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/session-resource-delete)
- [更新 Git 仓库凭据](../../raw/application-api-reference/managed-agents-api/session-api/session-resource-update.md) · [官网](https://help.aliyun.com/zh/model-studio/session-resource-update)
- [发送 Event](../../raw/application-api-reference/managed-agents-api/session-api/event-post.md) · [官网](https://help.aliyun.com/zh/model-studio/event-post)
- [订阅 Event SSE 事件流](../../raw/application-api-reference/managed-agents-api/session-api/event-sse-stream.md) · [官网](https://help.aliyun.com/zh/model-studio/event-sse-stream)
- [列出 Event](../../raw/application-api-reference/managed-agents-api/session-api/event-list.md) · [官网](https://help.aliyun.com/zh/model-studio/event-list)


