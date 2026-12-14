# managed agents api session api

Session 是智能体的一次运行实例，绑定智能体配置快照与运行环境，由平台驱动状态机流转。Event 则是会话内的原子记录，支持客户端写入（如用户消息、工具审批）与服务端实时推送（SSE），共同构成智能体交互的核心数据流。

## 核心概念与生命周期

### Session 状态机
Session 具有三种主要状态：`idle`（空闲）、`running`（运行中）和 `terminated`（终止）。
- **Idle**: 会话创建后或一轮对话结束后的初始/等待状态。通过 `stop_reason` 字段判断具体原因，如 `end_turn`（正常结束）、`requires_action`（等待工具审批或函数回填）或 `retries_exhausted`（重试耗尽）。
- **Running**: 当发送用户消息或恢复执行时进入此状态。此时 `stop_reason` 为 `null`。
- **Terminated**: 终态。可通过归档接口主动设置，或在特定错误下自动进入。归档后事件历史仍可查询，但不可再发起新轮次。

> **注意**：在 [获取 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-get.md) 文档中指出，`terminated` 是终态，客户端不应依赖其 `stop_reason` 进行逻辑判断；而 `idle` 状态下需严格检查 `stop_reason` 以决定下一步操作（如是否需要提交工具审批）。

### Event 类型
Event 分为客户端上行事件和服务端下行事件：
- **客户端上行**：包括 `message`（用户输入）、`interrupt`（中断当前轮）、`tool_approval_response`（回应工具审批）以及 `function_call_output` / `tool_call_output`（回填自托管函数结果）。
- **服务端下行**：包括助手输出 `message`、思考过程 `reasoning`、工具调用请求 `tool_call` / `mcp_call`、工具执行结果 `tool_call_output` / `mcp_call_output`、状态变更 `session_status` 以及错误 `error`。

## 关键 API 功能

### 1. Session 管理
- **创建 Session**：绑定 Agent 和 Environment。支持会话级配置覆盖（如修改 system prompt、tools）和资源挂载（文件、记忆库、Git 仓库）。详见 [创建 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-create.md)。
- **获取/列出 Session**：返回会话元数据、嵌入的智能体快照及资源列表。支持按状态、时间范围过滤。
- **更新 Session**：仅允许修改 `title`、`metadata`、`environment_variables`、`vault_ids` 及会话级 Agent 配置 patch。**注意**：`resources` 不能在更新接口中修改，且这是唯一触发 `session.updated` 事件的操作。
- **归档/删除 Session**：归档将状态置为 `terminated` 并保留历史；删除则硬清除所有数据，不可恢复。

### 2. Event 交互
- **发送 Event**：向会话写入事件数组（长度 1-50）。例如发送用户消息触发智能体运行，或响应 `tool_approval_request`。详见 [发送 Event](../../raw/application-api-reference/managed-agents-api/session-api/event-post.md)。
- **订阅 SSE 事件流**：通过 `GET /sessions/{id}/events/stream` 建立长连接，实时接收助手回复、工具调用及状态变更。连接建立后服务端立即下发 `: connected`。
- **列出 Event**：分页查询历史事件，结构同 SSE 帧，支持按类型和时间窗口过滤。

### 3. 资源管理 (Resources)
Session 可挂载多种资源，不同资源的管理方式存在差异：
- **文件 (File)**：支持运行时动态挂载 (`POST /sessions/{id}/resources`) 和卸载。挂载路径会自动添加 `/mnt/session/uploads` 前缀。
- **Git 仓库**：**仅能在创建 Session 时绑定**。创建后不能新增、删除或修改 URL/Mount Path/Checkout 目标。若需轮换凭据，使用专门的“更新 Git 仓库凭据”接口。详见 [更新 Git 仓库凭据](../../raw/application-api-reference/managed-agents-api/session-api/session-resource-update.md)。
- **记忆库 (Memory Store)**：同样仅能在创建时绑定，支持内置记忆或百炼记忆服务。

## 关键参数说明

| 参数 | 所属接口 | 说明 |
| :--- | :--- | :--- |
| `agent` | Create/Update | 绑定的智能体引用。Create 时可锁定版本；Update 时仅支持 `system`, `tools`, `skills`, `mcp_servers` 的 Patch 覆盖。 |
| `environment_id` | Create | 必填。绑定的运行环境 ID。若环境正在预热，创建会失败。 |
| `sandbox.enable_snapshot` | Create | 可选。开启沙箱快照持久化。**挂载 Git 仓库时必须设为 `true`**。 |
| `snapshot_persistent_seconds` | Create | 条件必填。快照保留时长（秒），取值 86400～2592000。开启快照时必填。 |
| `input` | Post Event | 事件数组。每个事件必须包含 `role` 和 `type`。`content` 为 ContentBlock 数组。 |
| `types` | List Event | 过滤事件类型，如 `?types=message&types=tool_approval_request`。 |

## 限制与注意事项

1.  **Git 仓库约束**：
    -   单个会话最多挂载 10 个 Git 仓库。
    -   Git 仓库的 `mount_path` 必须以 `/workspace/` 开头。
    -   创建会话时若挂载 Git 仓库，必须同时设置 `sandbox.enable_snapshot=true` 和有效的 `snapshot_persistent_seconds`，API 不会自动补齐默认值。
    -   查询接口（Get/List Session）不返回 `authorization_token`，出于安全考虑。

2.  **Vault 密钥冲突**：
    -   同一会话绑定多个 Vault 时，不同 Vault 之间的 `secret_name` 不能重复，也不能使用前缀相同的名称（如 `API_KEY` 与 `API_KEY_V2`），否则创建会话返回 400 错误。

3.  **工具审批机制**：
    -   `tool_approval_response` 中的 `batch_id` 和 `call_id` 共同标识一次审批，不能仅按 `call_id` 匹配。
    -   工具审批仅支持主智能体，不支持子智能体。
    -   当 `stop_reason.type` 为 `requires_action` 时，客户端必须处理 `pending_call_ids` 中的待裁决调用，否则会话将卡在 Idle 状态。

4.  **事件去重与顺序**：
    -   SSE 推送的事件 ID 前缀为 `msg_` 或 `out_`，客户端应利用此 ID 进行业务层去重。
    -   `sequence_number` 字段在当前实测中可能为 `null`，建议依赖 `created_at` 和事件 ID 进行排序和关联。

5.  **用量统计 (`turn_usage`)**：
    -   仅在 `session_status` 变为 `idle` 或 `terminated` 时提供本轮用量汇总。
    -   迟到事件不会追补到已发出的帧，账单以计费系统数据为准，API 返回的 `turn_usage` 仅供展示参考。

## 来源文档

- [Session and Event](../../raw/application-api-reference/managed-agents-api/session-api.md) · [官网](https://help.aliyun.com/zh/model-studio/session-api)
- [获取 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-get.md) · [官网](https://help.aliyun.com/zh/model-studio/session-get)
- [创建 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-create.md) · [官网](https://help.aliyun.com/zh/model-studio/session-create)
- [删除 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/session-delete)
- [更新 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-update.md) · [官网](https://help.aliyun.com/zh/model-studio/session-update)
- [列出 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-list.md) · [官网](https://help.aliyun.com/zh/model-studio/session-list)
- [查询会话资源详情](../../raw/application-api-reference/managed-agents-api/session-api/session-resource-get.md) · [官网](https://help.aliyun.com/zh/model-studio/session-resource-get)
- [归档 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/session-archive)
- [运行时挂载文件](../../raw/application-api-reference/managed-agents-api/session-api/session-resource-create.md) · [官网](https://help.aliyun.com/zh/model-studio/session-resource-create)
- [更新 Git 仓库凭据](../../raw/application-api-reference/managed-agents-api/session-api/session-resource-update.md) · [官网](https://help.aliyun.com/zh/model-studio/session-resource-update)
- [发送 Event](../../raw/application-api-reference/managed-agents-api/session-api/event-post.md) · [官网](https://help.aliyun.com/zh/model-studio/event-post)
- [列出会话资源](../../raw/application-api-reference/managed-agents-api/session-api/session-resource-list.md) · [官网](https://help.aliyun.com/zh/model-studio/session-resource-list)
- [订阅 Event SSE 事件流](../../raw/application-api-reference/managed-agents-api/session-api/event-sse-stream.md) · [官网](https://help.aliyun.com/zh/model-studio/event-sse-stream)
- [卸载会话文件](../../raw/application-api-reference/managed-agents-api/session-api/session-resource-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/session-resource-delete)
- [列出 Event](../../raw/application-api-reference/managed-agents-api/session-api/event-list.md) · [官网](https://help.aliyun.com/zh/model-studio/event-list)


