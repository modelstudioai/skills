# managed agents api session api

Session 是 Managed Agents 中智能体的一次运行实例，创建时绑定智能体配置快照与运行环境，由平台驱动 `running` / `idle` / `terminated` 状态机；Event 是会话内的原子记录，客户端通过写入事件驱动智能体，服务端通过 SSE 推送执行过程。本文汇总 Session 生命周期、会话资源、事件收发三组接口的路径、关键参数与约束，供集成开发时查阅。

## 概念与状态机

- **Session**：ID 格式 `sesn_<ULID>`，创建时对智能体当时最新版本拍摄完整快照（可用 `agent.version` 锁定版本），会话级覆盖并入快照，不影响智能体源配置。
- **状态**：`idle`（空闲/等待客户端）、`running`（执行中）、`terminated`（终态，归档后进入）。
- **`stop_reason`**：仅在 `status=idle` 时有意义，判别联合：
  - `{"type":"end_turn"}`：本轮正常结束；
  - `{"type":"requires_action","pending_batch_id":"...","pending_call_ids":[...]}`：等待工具审批或函数结果回填；
  - `{"type":"retries_exhausted"}`：重试耗尽。
  - `running` 时为 `null`；`terminated` 为终态，客户端不应依赖其 `stop_reason`。
- **Event**：ID 前缀 `msg_` / `out_`，信封结构在 REST 列表与 SSE 帧中一致。

完整接口清单见 [Session and Event](../../raw/application-api-reference/managed-agents-api/session-api.md)。

## 接口一览

| 操作 | 方法与路径 |
| --- | --- |
| 创建 Session | `POST /sessions` |
| 获取 Session | `GET /sessions/{session_id}` |
| 列出 Session | `GET /sessions` |
| 更新 Session | `POST /sessions/{session_id}` |
| 归档 Session | `POST /sessions/{session_id}/archive` |
| 删除 Session | `DELETE /sessions/{session_id}` |
| 运行时挂载文件 | `POST /sessions/{session_id}/resources` |
| 列出/查询资源 | `GET /sessions/{session_id}/resources[/{resource_id}]` |
| 更新 Git 凭据 | `POST /sessions/{session_id}/resources/{resource_id}` |
| 卸载文件 | `DELETE /sessions/{session_id}/resources/{resource_id}` |
| 发送 Event | `POST /sessions/{session_id}/events` |
| 列出 Event | `GET /sessions/{session_id}/events` |
| 订阅 SSE | `GET /sessions/{session_id}/events/stream` |

所有接口需先完成 Endpoint 与鉴权配置（`Authorization: Bearer $DASHSCOPE_API_KEY`，Base URL 为 `$AGENTSTUDIO_URL`）。

## 创建 Session：关键参数

详见 [创建 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-create.md)。

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| `agent` | 是 | 引用对象，最少传 `{"type":"agent","id":"agent_xxx"}`；`version` 可锁定版本，不传用最新版本；可携带会话级覆盖 |
| `environment_id` | 是 | 运行环境 ID。环境预装包需预热，准备中的环境不可绑定（返回 `invalid_parameter`） |
| `sandbox.enable_snapshot` | 传 `sandbox` 时必填 | 是否开启沙箱快照持久化；挂载 Git 仓库时必须为 `true` |
| `sandbox.snapshot_persistent_seconds` | `enable_snapshot=true` 时必填 | 86400～2592000 秒（1～30 天），API 不自动补齐 |
| `resources` | 否 | 创建时挂载 `file` / `memory_store` / `git_repository` |
| `vault_ids` | 否 | 注入 Vault 中的 Credential |
| `environment_variables` | 否 | 字符串键值对，沙箱代码按名读取 |
| `mcp_configs` | 否 | 会话级 MCP 请求头，每项 `mcp_server_name` + `headers`；独立于 `agent` |
| `title` / `metadata` | 否 | 标题与业务自定义键值，不影响模型行为 |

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
    "environment_variables": {"LOG_LEVEL": "info"}
  }'
```

### 资源挂载规则

- **文件**：`mount_path` 必须以 `/uploads/` 开头，实际路径加 `/mnt/session` 前缀（如 `/mnt/session/uploads/workspace/data.csv`）。服务端复制内部副本，响应中的 `file_id` 是副本 ID，与请求传入的不同。
- **Git 仓库**：`url` 为 HTTPS 地址；使用 `authorization_token` 时地址必须含用户名（`https://username@gitlab.com/group/project.git`），且不得内嵌密码/Token。`mount_path` 以 `/workspace/` 开头且后段非空，同会话内不可重复；`checkout` 支持 `{"type":"branch","name":"main"}` 或 `{"type":"commit","sha":"<完整 SHA>"}`，省略用默认分支。查询接口永不返回 `authorization_token`。
- **记忆库**：`provider` 取 `default`（内置）或 `agentstudio_memory`（百炼记忆）。内置记忆用 `memory_store_id` / `access`（`read_only` / `read_write`，默认 `read_write`）/ `instructions`（≤4096 字符）；百炼记忆必填 `entity_id`，`project_ids` 每条挂载合计最多 5 个，`profile_schema` 最多 1 个且不计入 5 条规则。

> **注意**：`project_ids` 省略或传空数组时使用记忆库预置的"默认项目"事实记忆规则（有效期 180 天），**空数组不表示关闭抽取**；`profile_schema` 省略则不启用画像，也不会自动补默认模板。`provider` 显式传 `null`、空串或其他值会报参数错误。

## 查询、更新与终止

- **获取**：`GET /sessions/{id}` 返回元数据、智能体快照、`resources`、`sandbox` 快照状态与 `usage.sandbox` 时长统计；**事件历史与消息内容不在其中**，需走事件 API，见 [获取 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-get.md)。
- **列出**：`GET /sessions`，按 `created_at` 倒序。过滤参数 `agent_id`、`statuses[]`（可重复）、`created_at[gte]/[lte]`；`limit` 默认 20、最大 100；游标翻页用 `page=上一次响应的 next_page`。
- **更新**：`POST /sessions/{id}` 可改 `title`、`metadata`、`environment_variables`、`vault_ids`、`agent`（会话级 patch）、`mcp_configs`。数组/对象整体替换；`resources` 不可在此修改。**更新是唯一会触发 `session.updated` 事件的操作**。
- **归档**：`POST /sessions/{id}/archive`，`status` 置 `terminated`、`archived_at` 非空，事件历史与资源信息仍可查询。
- **删除**：`DELETE /sessions/{id}` 为硬删除，元数据、事件历史、内部资源副本、Git 配置与凭据引用一并清除且不可恢复，响应 `type=session_deleted`。需保留历史请用归档，见 [删除 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-delete.md)。

### 会话级配置 patch 语义

`agent` patch 只允许 `system` / `tools` / `mcp_servers` / `skills`，携带 `type` / `id` / `version` / `model` 返回 `invalid_parameter`。取值语义（创建覆盖与更新一致）：

| 取值 | 效果 |
| --- | --- |
| 省略 | 保留已有覆盖 |
| `null` | 删除覆盖，重新继承智能体源配置 |
| `[]`（数组字段） | 明确覆盖为空 |
| `""`（仅 `system`） | 明确使用空提示词 |

顶层字段略有差异：`title` / `metadata` 传 `null` 不执行更新；`environment_variables` 空对象清空、`vault_ids` 空数组清空；`mcp_configs` 空数组清空但 `null` 非法。

## 会话资源接口

- 运行时挂载：`POST /sessions/{id}/resources`，仅支持 `type=file`，**不产生会话事件**，见 [运行时挂载文件](../../raw/application-api-reference/managed-agents-api/session-api/session-resource-create.md)。
- 列表：`GET /sessions/{id}/resources`，`limit` 取值 1～1000、默认 100，游标 `page`。
- 详情：`GET /sessions/{id}/resources/{resource_id}`（`sesrsc_<ULID>`）。
- 卸载：`DELETE .../resources/{resource_id}`，仅文件可单独卸载，同时清除内部副本，响应 `type=session_resource_deleted`。
- Git 凭据轮换：`POST .../resources/{resource_id}`，请求体**只接受** `authorization_token`（非空字符串），携带 `url` / `mount_path` / `checkout` 返回 400 `invalid_parameter`（`Only authorization_token can be updated`），见 [更新 Git 仓库凭据](../../raw/application-api-reference/managed-agents-api/session-api/session-resource-update.md)。

> **注意**：会话列表与事件列表的 `limit` 上限为 100（默认 20），而会话资源列表上限为 1000（默认 100），分页参数不要照搬。

## 事件收发

### 发送 Event

`POST /sessions/{id}/events`，顶层只有 `input`，为长度 1–50 的事件数组，每项至少含 `role` 与 `type`（[发送 Event](../../raw/application-api-reference/managed-agents-api/session-api/event-post.md)）。

| type | role | 关键字段 |
| --- | --- | --- |
| `message` | `user` | `content`（ContentBlock 数组），触发进入 `running` |
| `interrupt` | `user` | 中断当前轮回到 `idle`；可选 `session_thread_id` 定向中断子线程 |
| `tool_approval_response` | `user` | `content` 为单个 `data` 块，含 `batch_id`、`call_id`、`result`（`allow`/`deny`），`deny` 可带 `deny_message` |
| `function_call_output` | `tool` | `data` 含 `call_id` + `output`（字符串）；顶层可选 `is_error`、`session_thread_id` |
| `tool_call_output` | `tool` | 回填自托管平台内置工具结果，结构同上 |

ContentBlock 类型：`text`、`image`（`image_url` 或 `file_id` 二选一）、`video`（`video_url` 或 `file_id`）、`file`（`file_id` + `filename`，**不支持 base64**）、`data`（JSON）。`audio` 与 `refusal` 仅出现在服务端下行，不能作为客户端输入。

`interrupt` 与 `message` 可同请求混发，语义为先结束当前审批批次再开始聊天。

> **注意**：`200 OK` 仅表示事件入队成功，**不代表智能体已开始处理或审批裁决已生效**；实际结果需通过 SSE 或 `GET /events` 观察。审批必须以 `batch_id` + `call_id` 复合身份匹配，不得只按 `call_id` 匹配或做会话级去重；同一请求内多条裁决必须属于同一 `batch_id`，且工具审批仅支持主智能体。

### 列出 Event

`GET /sessions/{id}/events`，返回结构同 SSE 帧的 `data`。参数：`types`（可重复，如 `types=error` 补拉运行期错误）、`order`（`asc` 默认 / `desc`）、`created_at[gt]/[gte]/[lt]/[lte]`、`limit`（默认 20，最大 100）、`page`。工具输出事件的 `is_error` 写在 Message 顶层；`type=error` 的详情在顶层 `error.code` / `error.message`，不在 `content[].data` 中。

> **注意**：文档字段说明中事件 ID 前缀为 `msg_` / `out_`，但 [列出 Event](../../raw/application-api-reference/managed-agents-api/session-api/event-list.md) 的响应示例使用了 `sevt_xxx`；`sequence_number` 当前实测恒为 `null`，不要依赖它排序，请使用 `created_at` 与 `order`。

### 订阅 SSE

`GET /sessions/{id}/events/stream`，需带 `Accept: text/event-stream`，连接建立后服务端立即下发 `: connected` 注释行。

```bash
curl -N "$AGENTSTUDIO_URL/sessions/sesn_xxx/events/stream" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Accept: text/event-stream"
```

服务端事件类型：`message`、`reasoning`（需开启 `event_deltas[]=reasoning` 才流式分块）、`tool_call` / `tool_call_output`、`tool_approval_request` / `tool_approval_response`、`function_call` / `function_call_output`、`mcp_call` / `mcp_call_output`、`session_status`、`error`。是否需要审批以 `tool_approval_request` 事件为准，其 `data` 携带 `batch_id`、`call_id`、`name`、`arguments`、`tool_type`。客户端用事件 `id` 在业务层去重。

`session_status` 的 `content[0].data` 含 `session_status`、`stop_reason`，并可能携带本轮用量 `turn_usage`（`runtime_start_ms` / `runtime_end_ms` / `runtime_ms` / `steps` / `model_usage[]` / `tool_usage[]`）。一轮从进入 `running` 开始、离开时结算，跨请求跨线程汇总；审批暂停、重新调度、终止或归档都会结束本轮。字段细节见 [订阅 Event SSE 事件流](../../raw/application-api-reference/managed-agents-api/session-api/event-sse-stream.md)。

> **注意**：`turn_usage` 只汇总本轮结束时已持久化登记的事件，迟到事件不追补，重复上报的模型结束事件可能重复计数；Token 累计溢出返回 `-1`。该数据仅供观测展示，**账单以计费数据为准**。

## 限制与注意事项速查

- Git 仓库：只能在创建会话时绑定，创建后不能新增/删除/改绑 `url`、`mount_path`、`checkout`；单会话最多 10 个；必须同时开启 `sandbox.enable_snapshot=true` 并显式传 `snapshot_persistent_seconds`。
- 记忆库与 Git 仓库不支持运行时挂载，也不能单独卸载；归档后仍可查询资源信息，删除会话时一并清除。
- 多 Vault 绑定时 `secret_name` 不能重复，也不要使用前缀相同的名称（如 `API_KEY` 与 `API_KEY_V2`），否则创建会话返回 400 `invalid_parameter`。
- 环境预热未完成时创建会话会失败，需重试等待。
- 沙箱快照统计字段（`usage.sandbox.*`、`is_persisting`）在创建响应或尚未生成快照时可能省略或为 `null`，客户端需做空值兼容。
- 事件写入返回的 `data[].type` 回显请求中的事件类型（并非固定 `message`），而 `data[].object` 恒为 `message`。
- 错误码统一参见 Managed Agent API 错误码文档；常见为 400 `invalid_parameter`、404 `not_found`、401 `InvalidApiKey`。

## 来源文档

- [Session and Event](../../raw/application-api-reference/managed-agents-api/session-api.md) · [官网](https://help.aliyun.com/zh/model-studio/session-api)
- [获取 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-get.md) · [官网](https://help.aliyun.com/zh/model-studio/session-get)
- [创建 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-create.md) · [官网](https://help.aliyun.com/zh/model-studio/session-create)
- [列出 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-list.md) · [官网](https://help.aliyun.com/zh/model-studio/session-list)
- [更新 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-update.md) · [官网](https://help.aliyun.com/zh/model-studio/session-update)
- [删除 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/session-delete)
- [归档 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/session-archive)
- [查询会话资源详情](../../raw/application-api-reference/managed-agents-api/session-api/session-resource-get.md) · [官网](https://help.aliyun.com/zh/model-studio/session-resource-get)
- [运行时挂载文件](../../raw/application-api-reference/managed-agents-api/session-api/session-resource-create.md) · [官网](https://help.aliyun.com/zh/model-studio/session-resource-create)
- [列出会话资源](../../raw/application-api-reference/managed-agents-api/session-api/session-resource-list.md) · [官网](https://help.aliyun.com/zh/model-studio/session-resource-list)
- [卸载会话文件](../../raw/application-api-reference/managed-agents-api/session-api/session-resource-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/session-resource-delete)
- [更新 Git 仓库凭据](../../raw/application-api-reference/managed-agents-api/session-api/session-resource-update.md) · [官网](https://help.aliyun.com/zh/model-studio/session-resource-update)
- [发送 Event](../../raw/application-api-reference/managed-agents-api/session-api/event-post.md) · [官网](https://help.aliyun.com/zh/model-studio/event-post)
- [列出 Event](../../raw/application-api-reference/managed-agents-api/session-api/event-list.md) · [官网](https://help.aliyun.com/zh/model-studio/event-list)
- [订阅 Event SSE 事件流](../../raw/application-api-reference/managed-agents-api/session-api/event-sse-stream.md) · [官网](https://help.aliyun.com/zh/model-studio/event-sse-stream)


