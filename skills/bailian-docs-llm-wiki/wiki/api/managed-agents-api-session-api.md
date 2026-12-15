# managed agents api session api

Session 是智能体的一次运行实例，绑定智能体配置与环境快照，由平台驱动状态机管理生命周期。Event 则是会话内的原子记录，支持客户端写入消息、工具审批及中断指令，或通过 SSE 实时订阅服务端推送的状态变更与输出流。

## 核心概念与生命周期

Session 对象包含 `id`（格式 `sesn_<ULID>`）、`status`（`idle` / `running` / `terminated`）以及嵌入的智能体配置快照。当会话处于 `idle` 状态时，`stop_reason` 字段指示交互结束的原因，如模型主动结束 (`end_turn`)、重试耗尽 (`retries_exhausted`) 或等待用户操作 (`requires_action`) [获取 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-get.md)。

会话创建时会拍摄智能体当时最新版本的完整快照，支持通过 `agent.version` 锁定特定版本，或通过请求体中的 `agent` 对象进行会话级配置覆盖（如修改 `system` 提示词或 `tools`），但不会生成新的智能体版本 [创建 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-create.md)。

## 关键参数与资源挂载

### 基础配置
*   **environment_id**：必填，绑定的运行环境 ID。若环境正在预热中，创建会话将返回 `invalid_parameter` 错误。
*   **sandbox**：可选，用于配置沙箱快照持久化。若挂载 Git 仓库，必须设置 `enable_snapshot=true` 并指定 `snapshot_persistent_seconds`（1~30 天）。
*   **vault_ids**：注入密钥到运行环境。注意同一会话绑定的多个 Vault 中，`secret_name` 不能重复且避免前缀冲突，否则导致创建失败。

### 资源类型 (Resources)
在创建会话时可通过 `resources` 数组挂载以下资源：
1.  **文件 (`file`)**：需指定 `file_id` 和以 `/uploads/` 开头的 `mount_path`。实际路径会自动添加 `/mnt/session` 前缀。
2.  **记忆库 (`memory_store`)**：支持百炼记忆服务，可配置 `provider`、`entity_id`、`project_ids` 等参数控制记忆读写权限及抽取规则。
3.  **Git 仓库 (`git_repository`)**：仅能在创建时绑定，后续不可新增或删除 URL/挂载点。需使用 HTTPS 地址，凭据通过 `authorization_token` 传递。单个会话最多挂载 10 个 Git 仓库。

> **注意**：运行时仅支持动态挂载**文件**。Git 仓库和记忆库必须在创建 Session 时确定，无法在会话进行中新增或修改其核心配置（如 URL、挂载路径）。如需更新 Git 凭据，请使用专门的更新接口 [更新 Git 仓库凭据](../../raw/application-api-reference/managed-agents-api/session-api/session-resource-update.md)。

## Event 交互机制

Event API 允许客户端向会话发送指令，或订阅服务端产生的事件流。

### 发送事件 (POST /events)
请求体顶层为 `input` 数组（长度 1-50），支持以下主要事件类型：
*   **message**：用户输入，触发智能体进入 `running` 状态。ContentBlock 支持文本、图片、视频及文件引用。
*   **interrupt**：中断当前处理，使会话回到 `idle`。
*   **tool_approval_response**：响应工具审批请求。必须携带 `batch_id` 和 `call_id` 以标识具体的审批批次，`result` 设为 `allow` 或 `deny`。
*   **function_call_output**：回填自托管函数的执行结果。

### 订阅事件流 (SSE)
通过 `GET /sessions/{session_id}/events/stream` 建立长连接，服务端实时推送事件。常见事件类型包括：
*   `message` / `reasoning`：助手输出或思考过程。
*   `tool_call` / `mcp_call`：工具调用请求。
*   `session_status`：状态变更通知，包含 `turn_usage` 统计信息（如 Token 消耗、步骤数、耗时等）[订阅 Event SSE 事件流](../../raw/application-api-reference/managed-agents-api/session-api/event-sse-stream.md)。

## 限制与注意事项

1.  **删除与归档**：
    *   **删除 (DELETE)**：硬删除，清除所有元数据、事件历史及内部拷贝资源，**不可恢复**。
    *   **归档 (POST /archive)**：软删除，状态置为 `terminated`，但事件历史仍可查询。若需保留审计日志，建议使用归档而非删除 [归档 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-archive.md)。
2.  **更新限制**：
    *   更新 Session 接口 (`POST /sessions/{id}`) 仅支持修改 `title`、`metadata`、`environment_variables`、`vault_ids` 及会话级 Agent 配置 patch。
    *   `resources` 列表不能在更新接口中直接修改。
    *   只有更新 Session 操作会触发 `session.updated` 事件。
3.  **并发与去重**：
    *   工具审批的 `batch_id` 与 `call_id` 构成复合身份，客户端去重时需同时匹配这两个字段，不能仅依赖 `call_id`。
4.  **环境变量**：
    *   `environment_variables` 在创建和更新时均为整体替换语义。传入空对象 `{}` 将清空现有变量，省略该字段则保持原值不变。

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
- [列出 Event](../../raw/application-api-reference/managed-agents-api/session-api/event-list.md) · [官网](https://help.aliyun.com/zh/model-studio/event-list)
- [订阅 Event SSE 事件流](../../raw/application-api-reference/managed-agents-api/session-api/event-sse-stream.md) · [官网](https://help.aliyun.com/zh/model-studio/event-sse-stream)
- [发送 Event](../../raw/application-api-reference/managed-agents-api/session-api/event-post.md) · [官网](https://help.aliyun.com/zh/model-studio/event-post)
- [卸载会话文件](../../raw/application-api-reference/managed-agents-api/session-api/session-resource-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/session-resource-delete)


