# managed agents api session api

Session API 是百炼 Managed Agents 的会话管理接口，用于创建、查询、更新和归档智能体运行实例。每个 Session 绑定一个智能体快照与运行环境，通过 Event API 驱动交互（发送消息、工具审批、函数回填）并实时订阅执行结果。本文汇总 Session 生命周期管理、资源挂载与事件通信的核心接口规范。

---

## 会话生命周期

### 状态机

Session 有三种状态：`idle`（空闲）、`running`（运行中）、`terminated`（终态）。状态流转由平台驱动：

- 创建后初始为 `idle`
- 收到用户消息后进入 `running`
- 模型结束、重试耗尽或等待工具审批时回到 `idle`，通过 `stop_reason` 区分原因
- 归档操作将状态置为 `terminated`，不可恢复运行

`stop_reason` 仅在 `status=idle` 时有意义，取值包括：

| type | 含义 |
|------|------|
| `end_turn` | 模型主动结束本轮 |
| `requires_action` | 等待客户端响应（工具审批 / 函数回填），携带 `pending_batch_id` 和 `pending_call_ids` |
| `retries_exhausted` | 重试耗尽，本轮失败 |

详见 [获取 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-get.md) 中的响应字段说明。

### 核心接口一览

| 操作 | 方法 | 路径 |
|------|------|------|
| 创建 | POST | `/sessions` |
| 获取 | GET | `/sessions/{session_id}` |
| 列出 | GET | `/sessions` |
| 更新 | POST | `/sessions/{session_id}` |
| 归档 | POST | `/sessions/{session_id}/archive` |
| 删除 | DELETE | `/sessions/{session_id}` |

Session ID 格式为 `sesn_<ULID>`。

---

## 创建 Session

调用 `POST /sessions` 创建会话实例，需指定智能体引用和运行环境 ID。创建时拍摄智能体最新版本的完整快照，支持会话级配置覆盖。

### 关键参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `agent.id` | string | 是 | Agent ID，格式 `agent_xxx` |
| `agent.version` | integer | 否 | 锁定版本号；不传使用最新版本 |
| `environment_id` | string | 是 | 运行环境 ID，环境需预热完成 |
| `sandbox.enable_snapshot` | boolean | 条件 | 开启沙箱快照持久化；挂载 Git 仓库时必须为 `true` |
| `sandbox.snapshot_persistent_seconds` | integer | 条件 | 快照保留时间，86400～2592000 秒（1～30 天） |
| `title` | string | 否 | 会话标题 |
| `resources` | array | 否 | 创建时挂载的资源（文件 / 记忆库 / Git 仓库） |
| `vault_ids` | array\<string\> | 否 | Vault ID 列表，注入密钥到运行环境 |
| `metadata` | object | 否 | 业务自定义键值 |
| `environment_variables` | object | 否 | 环境变量，沙箱代码中可按名读取 |
| `mcp_configs` | array | 否 | 会话级 MCP 请求头 |

完整参数定义见 [创建 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-create.md)。

### 请求示例

```bash
curl -X POST "$AGENTSTUDIO_URL/sessions" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "agent": {"type": "agent", "id": "agent_xxx"},
    "environment_id": "env_xxx",
    "title": "Q3 销售数据分析",
    "resources": [
      {"type": "file", "file_id": "file_xxx", "mount_path": "/uploads/workspace/data.csv"}
    ],
    "vault_ids": ["vlt_xxx"],
    "environment_variables": {"API_BASE_URL": "https://api.example.com"}
  }'
```

---

## 更新 Session

`POST /sessions/{session_id}` 支持修改 `title`、`metadata`、`environment_variables`、`vault_ids`、会话级智能体配置（`agent`）和 MCP 请求头（`mcp_configs`）。

**会话级配置 patch 语义：**

| 取值 | 效果 |
|------|------|
| 省略 | 保留已有覆盖 |
| `null` | 删除覆盖，重新继承智能体源配置 |
| `[]`（数组字段） | 明确覆盖为空 |
| `""`（仅 `system`） | 使用空提示词 |

`agent` patch 只允许携带 `system` / `tools` / `mcp_servers` / `skills`，传入 `id`、`version`、`model` 等字段会返回 `invalid_parameter`。

> **注意**：`resources` 不能通过更新接口修改。Git 仓库凭据需使用专用的[更新 Git 仓库凭据](../../raw/application-api-reference/managed-agents-api/session-api/session-resource-update.md)接口轮换。

---

## 归档与删除

- **归档**（`POST /sessions/{session_id}/archive`）：状态置为 `terminated`，填入 `archived_at`，事件历史仍可查询。适用于需要保留审计记录的场景。
- **删除**（`DELETE /sessions/{session_id}`）：硬删除，会话元数据、事件历史、内部资源副本、Git 凭据引用一并清除，不可恢复。

---

## 资源挂载

Session 支持三类资源：文件（`file`）、记忆库（`memory_store`）、Git 仓库（`git_repository`）。

### 挂载规则

| 资源类型 | 创建时绑定 | 运行时动态挂载 | 单独卸载 | 备注 |
|----------|:---:|:---:|:---:|------|
| 文件 | ✅ | ✅ | ✅ | 服务端复制内部副本，路径加 `/mnt/session/uploads` 前缀 |
| 记忆库 | ✅ | ❌ | ❌ | 内置记忆或百炼记忆 |
| Git 仓库 | ✅ | ❌ | ❌ | 单会话最多 10 个；必须开启快照持久化 |

### 资源管理接口

| 操作 | 方法 | 路径 |
|------|------|------|
| 运行时挂载文件 | POST | `/sessions/{session_id}/resources` |
| 列出资源 | GET | `/sessions/{session_id}/resources` |
| 查询资源详情 | GET | `/sessions/{session_id}/resources/{resource_id}` |
| 更新 Git 凭据 | POST | `/sessions/{session_id}/resources/{resource_id}` |
| 卸载文件 | DELETE | `/sessions/{session_id}/resources/{resource_id}` |

资源 ID 格式为 `sesrsc_<ULID>`。运行时挂载文件不产生会话事件。

### Git 仓库约束

- URL 必须为 HTTPS；使用 `authorization_token` 时地址须包含用户名（如 `https://username@gitlab.com/group/project.git`），不能包含密码或 Token
- `mount_path` 以 `/workspace/` 开头，同一会话内不可重复
- `checkout` 支持分支检出（`{"type":"branch","name":"main"}`）或提交检出（`{"type":"commit","sha":"<SHA>"}`）
- 创建后不可新增、删除或改绑 URL / mount_path / checkout；仅凭据可通过专用接口轮换

---

## 事件通信（Event API）

Event 是会话内的原子记录，分为客户端上行和服务端下行两个方向。

### 发送事件

`POST /sessions/{session_id}/events`，请求体顶层只有 `input` 字段（事件数组，长度 1-50）。

**客户端事件类型：**

| type | role | 用途 |
|------|------|------|
| `message` | `user` | 发送用户消息，触发智能体进入 `running` |
| `interrupt` | `user` | 中断当前轮处理 |
| `tool_approval_response` | `user` | 回应工具审批（`allow` / `deny`） |
| `function_call_output` | `tool` | 回填自托管函数执行结果 |
| `tool_call_output` | `tool` | 回填自托管平台内置工具执行结果 |

**ContentBlock 类型：** `text`、`image`（URL 或 file_id）、`video`（URL 或 file_id）、`file`（file_id + filename）、`data`（JSON 对象）。音频和 refusal 仅出现在服务端推送中，不能作为客户端输入。

> **注意**：200 响应仅表示事件入队成功，不代表 agent 已开始处理或审批已生效。实际处理结果需通过 SSE 事件流或 GET `/events` 观察。

### 订阅 SSE 事件流

`GET /sessions/{session_id}/events/stream`，请求需带 `Accept: text/event-stream`。连接建立后服务端立即下发 `: connected` 注释行。

**服务端推送事件类型：**

| type | 含义 |
|------|------|
| `message` | 助手输出消息（可流式分块） |
| `reasoning` | 助手思考过程 |
| `tool_call` / `tool_call_output` | 内置工具调用与结果 |
| `tool_approval_request` / `tool_approval_response` | 工具审批请求与裁决 |
| `function_call` / `function_call_output` | 自托管函数调用与结果回显 |
| `mcp_call` / `mcp_call_output` | MCP 工具调用与结果 |
| `session_status` | 状态变更，携带 `stop_reason` 和 `turn_usage` |
| `error` | 运行期错误 |

### 列出历史事件

`GET /sessions/{session_id}/events`，支持按类型（`types`）、时间窗口（`created_at[gt/gte/lt/lte]`）过滤，排序方向 `order=asc|desc`，分页 `limit`（最大 100）+ `page` 游标。返回结构同 SSE 帧的 `data`。

详见 [订阅 Event SSE 事件流](../../raw/application-api-reference/managed-agents-api/session-api/event-sse-stream.md) 中的事件信封与 `turn_usage` 字段定义。

---

## turn_usage 用量统计

`session_status` 事件在 `idle` / `terminated` 时可携带 `turn_usage`，汇总本轮运行观测值：

| 字段 | 说明 |
|------|------|
| `runtime_ms` | 本轮时长（毫秒） |
| `steps` | 步骤数（模型请求结束 + 工具调用开始各计 1） |
| `model_usage[]` | 按模型分组：call_count、failed_count、input/output_tokens、cache tokens |
| `tool_usage[]` | 按工具分组：tool_type（builtin/mcp）、name、call_count、failed_count |

> **注意**：`turn_usage` 只汇总本轮结束时已持久化的事件，迟到事件不会追补。调用明细用于展示观测值，账单以计费数据为准。

---

## 限制与注意事项

1. **环境预热**：运行环境配置预装包时需预热完成后才能绑定会话，否则返回 `invalid_parameter`。
2. **Vault 命名冲突**：同一会话绑定多个 Vault 时，不同 Vault 的 `secret_name` 不能重复，也不能使用前缀相同的名称（如 `API_KEY` 与 `API_KEY_V2`），否则返回 400。
3. **工具审批身份**：`tool_approval_response` 的 `batch_id` + `call_id` 共同标识一次审批，不能只按 `call_id` 匹配或做会话级去重。工具审批仅支持主智能体，不支持子智能体。
4. **Git 仓库快照强制**：挂载 Git 仓库必须同时设置 `sandbox.enable_snapshot=true` 和 `snapshot_persistent_seconds`（86400～2592000），API 不会自动补齐。
5. **分页差异**：Session 列表默认每页 20、最大 100；资源列表默认每页 100、最大 1000；事件列表默认每页 20、最大 100。
6. **更新触发事件**：会话更新是唯一触发 `session.updated` 事件的操作；运行时挂载文件不产生事件。

## 来源文档

- [获取 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-get.md) · [官网](https://help.aliyun.com/zh/model-studio/session-get)
- [Session and Event](../../raw/application-api-reference/managed-agents-api/session-api.md) · [官网](https://help.aliyun.com/zh/model-studio/session-api)
- [创建 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-create.md) · [官网](https://help.aliyun.com/zh/model-studio/session-create)
- [列出 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-list.md) · [官网](https://help.aliyun.com/zh/model-studio/session-list)
- [更新 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-update.md) · [官网](https://help.aliyun.com/zh/model-studio/session-update)
- [删除 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/session-delete)
- [归档 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/session-archive)
- [列出会话资源](../../raw/application-api-reference/managed-agents-api/session-api/session-resource-list.md) · [官网](https://help.aliyun.com/zh/model-studio/session-resource-list)
- [运行时挂载文件](../../raw/application-api-reference/managed-agents-api/session-api/session-resource-create.md) · [官网](https://help.aliyun.com/zh/model-studio/session-resource-create)
- [卸载会话文件](../../raw/application-api-reference/managed-agents-api/session-api/session-resource-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/session-resource-delete)
- [查询会话资源详情](../../raw/application-api-reference/managed-agents-api/session-api/session-resource-get.md) · [官网](https://help.aliyun.com/zh/model-studio/session-resource-get)
- [更新 Git 仓库凭据](../../raw/application-api-reference/managed-agents-api/session-api/session-resource-update.md) · [官网](https://help.aliyun.com/zh/model-studio/session-resource-update)
- [列出 Event](../../raw/application-api-reference/managed-agents-api/session-api/event-list.md) · [官网](https://help.aliyun.com/zh/model-studio/event-list)
- [订阅 Event SSE 事件流](../../raw/application-api-reference/managed-agents-api/session-api/event-sse-stream.md) · [官网](https://help.aliyun.com/zh/model-studio/event-sse-stream)
- [发送 Event](../../raw/application-api-reference/managed-agents-api/session-api/event-post.md) · [官网](https://help.aliyun.com/zh/model-studio/event-post)


