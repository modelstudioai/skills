# managed agents api session api

Session API 是百炼 Managed Agents 中管理智能体运行实例的核心接口集合。Session 绑定智能体与运行环境的快照，由平台驱动状态机（`idle` → `running` → `terminated`）；Event 是会话内的原子记录，支持客户端写入与服务端 SSE 推送。本文档涵盖 Session 生命周期管理、资源挂载和事件交互三大模块。

## 接口总览

| 操作 | 方法 | 路径 |
|------|------|------|
| [创建 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-create.md) | POST | `/sessions` |
| [获取 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-get.md) | GET | `/sessions/{session_id}` |
| [列出 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-list.md) | GET | `/sessions` |
| [更新 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-update.md) | POST | `/sessions/{session_id}` |
| [归档 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-archive.md) | POST | `/sessions/{session_id}/archive` |
| [删除 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-delete.md) | DELETE | `/sessions/{session_id}` |
| [运行时挂载文件](../../raw/application-api-reference/managed-agents-api/session-api/session-resource-create.md) | POST | `/sessions/{session_id}/resources` |
| [列出会话资源](../../raw/application-api-reference/managed-agents-api/session-api/session-resource-list.md) | GET | `/sessions/{session_id}/resources` |
| [查询会话资源详情](../../raw/application-api-reference/managed-agents-api/session-api/session-resource-get.md) | GET | `/sessions/{session_id}/resources/{resource_id}` |
| [更新 Git 仓库凭据](../../raw/application-api-reference/managed-agents-api/session-api/session-resource-update.md) | POST | `/sessions/{session_id}/resources/{resource_id}` |
| [卸载会话文件](../../raw/application-api-reference/managed-agents-api/session-api/session-resource-delete.md) | DELETE | `/sessions/{session_id}/resources/{resource_id}` |
| [发送 Event](../../raw/application-api-reference/managed-agents-api/session-api/event-post.md) | POST | `/sessions/{session_id}/events` |
| [列出 Event](../../raw/application-api-reference/managed-agents-api/session-api/event-list.md) | GET | `/sessions/{session_id}/events` |
| [订阅 Event SSE 事件流](../../raw/application-api-reference/managed-agents-api/session-api/event-sse-stream.md) | GET | `/sessions/{session_id}/events/stream` |

所有接口需携带 `Authorization: Bearer $DASHSCOPE_API_KEY` 请求头。

## Session 生命周期

### 状态机

Session 有三种状态：

- **`idle`**：空闲，可接收新消息或等待工具审批
- **`running`**：智能体正在处理
- **`terminated`**：终态（归档后进入），不可再发送事件

`stop_reason` 字段仅在 `status=idle` 时有意义，取值包括：
- `{"type": "end_turn"}` — 模型主动结束
- `{"type": "requires_action", "pending_batch_id": "...", "pending_call_ids": [...]}` — 等待工具审批或函数结果回填
- `{"type": "retries_exhausted"}` — 重试耗尽

### 创建 Session

创建时拍摄智能体最新版本的完整快照，支持锁定版本号。关键参数：

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `agent.id` | string | 是 | Agent ID，格式 `agent_xxx` |
| `agent.version` | integer | 否 | 锁定版本号，不传使用最新版本 |
| `environment_id` | string | 是 | 运行环境 ID，环境需预热完成 |
| `sandbox.enable_snapshot` | boolean | 条件 | 开启沙箱快照持久化 |
| `sandbox.snapshot_persistent_seconds` | integer | 条件 | 快照保留时间，86400～2592000 秒（1～30 天） |
| `title` | string | 否 | 会话标题 |
| `resources` | array | 否 | 挂载资源（文件/记忆库/Git 仓库） |
| `vault_ids` | array | 否 | Vault ID 列表，注入密钥到运行环境 |
| `environment_variables` | object | 否 | 环境变量键值对 |
| `mcp_configs` | array | 否 | 会话级 MCP 请求头 |
| `metadata` | object | 否 | 业务自定义键值 |

```python
session = client.sessions.create(
    agent={"type": "agent", "id": "agent_xxx"},
    environment_id="env_xxx",
    title="Q3 销售数据分析",
    resources=[
        {"type": "file", "file_id": "file_xxx", "mount_path": "/uploads/workspace/data.csv"},
    ],
    vault_ids=["vlt_xxx"],
    environment_variables={"API_BASE_URL": "https://api.example.com"},
)
```

### 更新 Session

通过 `POST /sessions/{session_id}` 修改 `title`、`metadata`、`environment_variables`、`vault_ids`、会话级智能体配置（`agent` patch）与 `mcp_configs`。数组与对象字段整体替换，空值清空。

会话级 `agent` patch 只能携带 `system` / `tools` / `mcp_servers` / `skills`，不能修改 `id`、`version`、`model` 等字段。patch 语义：省略保留已有覆盖，`null` 删除覆盖恢复继承，`[]` 明确覆盖为空。

> **注意**：`resources` 不能在更新接口中修改。Git 仓库凭据需使用专用的[更新 Git 仓库凭据](../../raw/application-api-reference/managed-agents-api/session-api/session-resource-update.md)接口。会话更新是唯一触发 `session.updated` 事件的操作。

### 归档与删除

- **归档**（`POST /sessions/{session_id}/archive`）：将 status 置为 `terminated`，填入 `archived_at`，事件历史仍可查询。
- **删除**（`DELETE /sessions/{session_id}`）：硬删除，会话元数据、事件历史、内部资源副本一并清除，**不可恢复**。若需保留历史请改用归档。

## 资源挂载

Session 支持三类资源：

| 类型 | 创建时绑定 | 运行时挂载 | 单独卸载 |
|------|-----------|-----------|---------|
| `file` | ✅ | ✅ | ✅ |
| `memory_store` | ✅ | ❌ | ❌ |
| `git_repository` | ✅ | ❌ | ❌ |

### 文件资源

- 挂载路径必须以 `/uploads/` 开头，实际路径加 `/mnt/session` 前缀
- 服务端会复制一份内部副本，响应中的 `file_id` 为副本 ID

### Git 仓库

- 挂载路径以 `/workspace/` 开头，单个会话最多 10 个仓库
- 必须同时设置 `sandbox.enable_snapshot=true` 和 `snapshot_persistent_seconds`
- 创建后不能新增、删除或改绑 URL/mount_path/checkout，仅可通过专用接口轮换凭据
- 使用 `authorization_token` 时，URL 必须包含用户名（如 `https://username@gitlab.com/group/project.git`）

### 记忆库

支持两种 provider：`default`（内置记忆）和 `agentstudio_memory`（百炼记忆）。百炼记忆需指定 `entity_id`，可配置 `project_ids`（事实/技能规则）和 `profile_schema`（画像模板）。

> **注意**：同一会话绑定多个 Vault 时，不同 Vault 之间的 `secret_name` 不能重复，也不要使用前缀相同的名称（如 `API_KEY` 与 `API_KEY_V2`），否则返回 400 错误。

## Event 交互

### 发送事件

通过 `POST /sessions/{session_id}/events` 写入事件，请求体顶层只有 `input` 数组（长度 1-50）。

客户端事件类型：

| type | role | 用途 |
|------|------|------|
| `message` | `user` | 发送用户消息，触发智能体进入 running |
| `interrupt` | `user` | 中断当前轮处理 |
| `tool_approval_response` | `user` | 回应工具审批（allow/deny） |
| `function_call_output` | `tool` | 回填自托管函数执行结果 |
| `tool_call_output` | `tool` | 回填平台内置工具执行结果 |

ContentBlock 支持的类型：`text`、`image`、`video`、`file`、`data`。其中 `audio` 和 `refusal` 仅出现在服务端推送中，不能作为客户端输入。

```bash
curl -X POST "$AGENTSTUDIO_URL/sessions/sesn_xxx/events" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "input": [{
      "role": "user",
      "type": "message",
      "content": [{"type": "text", "text": "分析销售趋势"}]
    }]
  }'
```

> **注意**：200 响应仅表示事件入队成功，不代表 agent 已开始处理。实际处理结果需通过 SSE 事件流或 GET events 观察。`tool_approval_response` 的 `batch_id` 与 `call_id` 共同标识一次审批，不能只按 `call_id` 匹配。

### 订阅 SSE 事件流

通过 `GET /sessions/{session_id}/events/stream`（需 `Accept: text/event-stream`）实时接收服务端推送。连接建立后立即下发 `: connected` 注释行。

服务端推送事件类型包括：`message`（助手输出）、`reasoning`（思考过程）、`tool_call`、`tool_approval_request`、`function_call`、`mcp_call`、`session_status`、`error` 等。

`session_status` 事件在状态切到 `idle` 时携带 `turn_usage`，包含本轮运行时长、步骤数、模型 Token 用量和工具调用统计。

### 列出历史事件

通过 `GET /sessions/{session_id}/events` 分页查询，支持按 `types`、时间窗口过滤和 `order`（asc/desc）排序。返回结构同 SSE 帧的 data。

## 限制与注意事项

1. **环境预热**：运行环境配置预装包时需预热完成后才能绑定会话，否则返回 `invalid_parameter`
2. **快照保留**：`snapshot_persistent_seconds` 取值 86400～2592000 秒，API 不会自动补齐
3. **分页限制**：Session 列表每页最大 100 条；资源列表每页最大 1000 条；事件列表每页最大 100 条
4. **事件批量**：单次发送事件数组长度 1-50
5. **工具审批**：仅支持主智能体，不支持子智能体中使用
6. **Git 仓库不可变**：创建后 URL、mount_path、checkout 均不可修改，仅凭据可轮换
7. **文件输入**：ContentBlock 中 `file` 类型不支持 base64 输入，必须使用已上传的 `file_id`

## 来源文档

- [创建 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-create.md) · [官网](https://help.aliyun.com/zh/model-studio/session-create)
- [Session and Event](../../raw/application-api-reference/managed-agents-api/session-api.md) · [官网](https://help.aliyun.com/zh/model-studio/session-api)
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


