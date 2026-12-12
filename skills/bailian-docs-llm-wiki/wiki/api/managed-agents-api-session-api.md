# managed agents api session api

Session 是托管智能体（Managed Agent）的一次运行实例，创建时绑定智能体配置快照与运行环境（Environment），状态机由平台驱动；Event 是会话内的原子记录，客户端通过写入事件驱动智能体运行，通过 SSE 或历史查询获取服务端事件。本文汇总 Session 生命周期管理、会话资源挂载、Event 读写三类接口的关键参数、调用方式与限制，供集成开发参考。

## 资源模型与接口一览

Session 下挂两类子资源：**Resource**（挂载到沙箱的文件 / 记忆库 / Git 仓库，ID 形如 `sesrsc_<ULID>`）与 **Event**（会话内消息与状态记录）。完整接口清单见 [Session and Event](../../raw/application-api-reference/managed-agents-api/session-api.md)。

| 操作 | 方法与路径 |
| --- | --- |
| 创建 Session | `POST /sessions` |
| 获取 Session | `GET /sessions/{session_id}` |
| 列出 Session | `GET /sessions` |
| 更新 Session | `POST /sessions/{session_id}` |
| 归档 Session | `POST /sessions/{session_id}/archive` |
| 删除 Session | `DELETE /sessions/{session_id}` |
| 运行时挂载文件 | `POST /sessions/{session_id}/resources` |
| 列出 / 查询资源 | `GET /sessions/{session_id}/resources[/{resource_id}]` |
| 更新 Git 凭据 | `POST /sessions/{session_id}/resources/{resource_id}` |
| 卸载文件 | `DELETE /sessions/{session_id}/resources/{resource_id}` |
| 发送 Event | `POST /sessions/{session_id}/events` |
| 列出 Event | `GET /sessions/{session_id}/events` |
| 订阅 Event SSE | `GET /sessions/{session_id}/events/stream` |

Session ID 格式为 `sesn_<ULID>`；所有接口需先完成 Endpoint 与鉴权配置（`Authorization: Bearer $DASHSCOPE_API_KEY`，Base URL 为 `$AGENTSTUDIO_URL`）。

## 模型与状态机

Session 本身不指定模型：模型、`system`、`tools` 等来自创建时拍摄的**智能体版本快照**（`agent.model.id`，文档示例为 `qwen3.7-max`、`qwen3.6-flash`）。会话级只能覆盖 `system` / `tools` / `mcp_servers` / `skills`，**不能改 `model`、`id`、`version`**。

`status` 三态：`idle` / `running` / `terminated`。回到 `idle` 时通过 `stop_reason` 判别下一步动作（详见 [获取 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-get.md)）：

| stop_reason | 含义 | 客户端动作 |
| --- | --- | --- |
| `null` | `running` 中，或刚创建尚未产生结束原因 | 等待 |
| `{"type":"end_turn"}` | 本轮正常结束 | 可发下一条消息 |
| `{"type":"requires_action","pending_batch_id":"...","pending_call_ids":[...]}` | 等待工具审批 / 函数结果回填 | 按 `batch_id` + `call_id` 回应 |
| `{"type":"retries_exhausted"}` | 重试耗尽，本轮失败 | 错误处理 |

`terminated` 为终态，不应依赖其 `stop_reason`。归档接口会把 `status` 置为 `terminated` 并写入 `archived_at`，但**事件历史仍可查询**；删除是硬删除，元数据、事件历史、内部资源副本、Git 凭据引用一并清除且不可恢复。需要留档请用归档。

## 创建 Session

`POST /sessions`，核心请求体（完整字段见 [创建 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-create.md)）：

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| `agent` | 是 | `{"type":"agent","id":"agent_xxx"}`；`version` 不传则用最新版本，可携带会话级覆盖 |
| `environment_id` | 是 | 运行环境 ID；环境预热未完成时绑定返回 `invalid_parameter` |
| `title` / `metadata` | 否 | 标题与业务自定义键值，`metadata` 不影响模型行为 |
| `resources` | 否 | 创建时挂载的文件 / 记忆库 / Git 仓库数组 |
| `sandbox` | 否 | 沙箱快照持久化配置 |
| `vault_ids` | 否 | 注入 Vault 中的 Credential 到运行环境 |
| `environment_variables` | 否 | 字符串键值对，沙箱代码按名读取 |
| `mcp_configs` | 否 | 会话级 MCP 请求头，元素为 `{"mcp_server_name","headers"}` |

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

Python / Java SDK 对应 `client.sessions.create(...)` 与 `client.sessions().create(SessionCreateParam.builder()...)`。

### 资源挂载规则

- **文件**：`type=file` + `file_id` + `mount_path`，请求路径必须以 `/uploads/` 开头，服务端复制内部副本并加 `/mnt/session` 前缀，响应中的 `mount_path` 为 `/mnt/session/uploads/...`，`file_id` 为副本 ID（与请求不同）。
- **记忆库**：`type=memory_store`，`provider` 取 `default`（内置）或 `agentstudio_memory`（百炼记忆，需已开通记忆服务）。百炼记忆必填 `memory_store_id` + `entity_id`；`project_ids` 为事实/技能规则 ID，每条挂载合计最多 5 个，省略或空数组使用预置"默认项目"规则（默认有效期 180 天，**空数组不代表关闭抽取**）；`profile_schema` 最多 1 个，省略即不启用画像且不占用 5 条额度；内置记忆用 `access`（默认 `read_write`）与 `instructions`（≤4096 字符），挂载路径由服务端生成，百炼记忆无挂载路径。
- **Git 仓库**：`type=git_repository`，`url` 为 HTTPS 克隆地址；使用 `authorization_token` 时 URL 必须含用户名（`https://username@gitlab.com/group/project.git`）且不得含密码/Token。`mount_path` 必须以 `/workspace/` 开头且后段非空、会话内不可重复，省略时服务端按仓库名生成。`checkout` 支持 `{"type":"branch","name":"main"}` 或 `{"type":"commit","sha":"<完整 SHA>"}`，省略用默认分支。

Git 仓库硬性约束：必须同时设置 `sandbox.enable_snapshot=true` 与整数 `snapshot_persistent_seconds`（API 不自动补齐）；单会话最多 10 个仓库；**只能在创建时绑定**，创建后不能新增、删除或改绑 `url` / `mount_path` / `checkout`，仅可通过 [更新 Git 仓库凭据](../../raw/application-api-reference/managed-agents-api/session-api/session-resource-update.md) 轮换 `authorization_token`（携带其他字段返回 400 `Only authorization_token can be updated`）。查询类接口一律不回显凭据。

### 沙箱快照

`sandbox.enable_snapshot`（传 `sandbox` 时必填）+ `snapshot_persistent_seconds`（开启时必填，86400～2592000 秒，即 1～30 天）。查询响应中 `sandbox.is_persisting`、`predict_release_time` 反映当前快照状态，`usage.sandbox.session_total_persisted_hours` / `latest_snapshot_persisted_hours` 为累计与当前快照保留小时数；创建响应可能省略 `usage`，未生成快照时相关字段为 `null`。

### Vault 命名约束

同一会话绑定多个 Vault 时，`secret_name` 不能重复，也不要使用前缀相同的名称（如 `API_KEY` 与 `API_KEY_V2`），否则创建返回 400 `invalid_parameter`。

## 更新 Session

`POST /sessions/{session_id}` 支持 `title`、`metadata`、`environment_variables`、`vault_ids`、`agent`（会话级 patch）、`mcp_configs`。**这是唯一触发 `session.updated` 事件的操作**；`resources` 不可通过该接口修改。

数组与对象字段整体替换：空数组/空对象清空，省略保持原值；`title`、`metadata` 传 `null` 不执行更新，`mcp_configs` 传 `null` 非法。`agent` patch 子字段语义（见 [更新 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-update.md)）：

| 取值 | 效果 |
| --- | --- |
| 省略 | 保留已有覆盖 |
| `null` | 删除覆盖，重新继承智能体源配置 |
| `[]`（数组字段） | 明确覆盖为空 |
| `""`（仅 `system`） | 明确使用空提示词 |

patch 只改本会话快照，不生成智能体新版本；更新不改变 `status`。

> **注意**：[更新 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-update.md) 的请求体字段表在 `agent` 下列出了 `id` / `version`，但同文明确规定 patch 只能携带 `system` / `tools` / `mcp_servers` / `skills`，携带 `type` / `id` / `version` / `model` 会返回 `invalid_parameter`。以 patch 限制为准，字段表中的 `id` / `version` 应视为响应快照字段。

> **注意**：[创建 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-create.md) 与更新/获取接口的字段表把记忆库字段（`provider`、`entity_id`、`project_ids`、`profile_schema`、`memory_store_id`、`access`、`instructions`）混排在 `mcp_configs` 之下。按请求/响应示例，`mcp_configs` 元素实际结构为 `{"mcp_server_name": "...", "headers": {...}}`，记忆库字段属于 `resources` 中的 `memory_store` 项，勿照字段表层级组装请求体。

## 会话资源管理

- 运行时挂载：`POST /sessions/{session_id}/resources`，**仅支持 `type=file`**，服务端复制内部副本，**不产生会话事件**（[运行时挂载文件](../../raw/application-api-reference/managed-agents-api/session-api/session-resource-create.md)）。
- 列出：`GET /sessions/{session_id}/resources`，`limit` 取值 1～1000、默认 100，游标 `page` 传上次响应的 `next_page`。
- 查询详情：`GET /sessions/{session_id}/resources/{resource_id}`，按 `type` 返回文件 / 记忆库 / Git 仓库字段。
- 卸载：`DELETE /sessions/{session_id}/resources/{resource_id}`，**仅文件可单独卸载**，同时清除内部副本且不可恢复，返回 `type=session_resource_deleted`。Git 仓库与记忆库不能单独卸载，归档后仍可查询，删除会话时一并清除。

## Event API

### 发送 Event

`POST /sessions/{session_id}/events`，请求体顶层只有 `input`（事件数组，长度 1–50），每个事件至少含 `role` 与 `type`（[发送 Event](../../raw/application-api-reference/managed-agents-api/session-api/event-post.md)）：

| type | role | 关键字段 |
| --- | --- | --- |
| `message` | `user` | 必填 `content`（ContentBlock 数组），触发进入 `running` |
| `interrupt` | `user` | 中断当前轮，回到 `idle`；可选 `session_thread_id` 定向中断子线程 |
| `tool_approval_response` | `user` | `content` 为单个 `data` 块，内含 `batch_id`、`call_id`、`result`（`allow`/`deny`），`deny` 时可带 `deny_message` |
| `function_call_output` | `tool` | 回填自托管函数结果，`data` 含 `call_id` + `output`（字符串），顶层可选 `is_error`、`session_thread_id` |
| `tool_call_output` | `tool` | 回填自托管平台内置工具结果，结构同上 |

`interrupt` 与 `message` 可同请求混发，语义为先结束当前审批批次再开始聊天。审批必须按 `batch_id` + `call_id` 复合身份匹配，**不得只按 `call_id` 匹配或做会话级去重**；同一请求内多条审批必须属于同一 `batch_id`；工具审批仅支持主智能体，不支持子智能体。

ContentBlock 每块严格选一种载体：`text`（`text`）、`image`（`image_url` 或 `file_id`）、`video`（`video_url` 或 `file_id`）、`file`（`file_id` + `filename`，**不支持 base64**，由平台物化到沙箱）、`data`（JSON 对象）；`audio` 与 `refusal` 仅出现在服务端下行，不能作为客户端输入。

```bash
curl -X POST "$AGENTSTUDIO_URL/sessions/sesn_xxx/events" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"input":[{"role":"user","type":"message","content":[
        {"type":"text","text":"分析 /mnt/session/uploads/sales.csv 中 Q3 的销售趋势"}]}]}'
```

响应 `data[]` 为入队回显（`object=message`、`status=completed`、`id` 为 `msg_<ULID>`，`type` 回显所发事件类型）。**200 仅表示入队成功**，不代表智能体已开始处理或审批裁决已生效，实际结果需通过 SSE 或 `GET /events` 观察。

### 订阅 SSE 与历史查询

- SSE：`GET /sessions/{session_id}/events/stream`，需带 `Accept: text/event-stream`，连接建立后立即下发 `: connected` 注释行。
- 历史：`GET /sessions/{session_id}/events`，返回结构同 SSE 帧的 `data`；支持 `types`（可重复，如 `types=error` 补拉运行期错误）、`order`（`asc` 默认 / `desc`）、`created_at[gt|gte|lt|lte]`、`limit`（默认 20，最大 100）、`page`。

服务端事件类型（[订阅 Event SSE 事件流](../../raw/application-api-reference/managed-agents-api/session-api/event-sse-stream.md)）：`message`、`reasoning`（需 `event_deltas[]=reasoning` 才流式分块）、`tool_call` / `tool_call_output`、`tool_approval_request` / `tool_approval_response`、`function_call` / `function_call_output`、`mcp_call` / `mcp_call_output`、`session_status`、`error`。

要点：
- 是否需要审批**以 `tool_approval_request` 事件为准**，其 `data` 携带 `batch_id`、`call_id`、`name`、`arguments`、`tool_type`。
- 工具执行失败/被中断/被拒绝时，`is_error=true` 写在 Message **顶层**（仅 `tool_call_output` / `mcp_call_output`）。
- `error` 事件的详情在 Message 顶层 `error.code` / `error.message`，**不在 `content[].data`**。
- `session_status` 的 `content[0].data` 携带 `session_status` 与 `stop_reason`；客户端用事件 `id` 在业务层去重。

### turn_usage（本轮用量）

`idle` / `terminated` 的 `session_status` 帧可选携带 `turn_usage`：`runtime_start_ms` / `runtime_end_ms` / `runtime_ms`、`steps`、`model_usage[]`（`model`、`call_count`、`failed_count`、`input_tokens`、`output_tokens`、`total_tokens`、`cache_read_input_tokens`、`cache_creation_input_tokens`）、`tool_usage[]`（`tool_type` 为 `builtin`/`mcp`、`name`、`call_count`、`failed_count`）。

一轮 = 进入 `running` 到离开的一段连续运行，跨请求跨线程汇总；审批暂停、重新调度、终止、归档都会结束本轮，恢复后另起一轮。`runtime_end_ms` 取结束时刻与最后活动后 5 分钟的较早值；Token 累计溢出返回 `-1`。该数据仅汇总本轮结束时已持久化登记的事件，迟到事件不追补、重复上报可能重复计数，**账单以计费数据为准**。

## 限制与实现注意事项

- 分页参数不统一：Session 列表与 Event 列表 `limit` 默认 20、最大 100；会话资源列表 `limit` 默认 100、范围 1～1000。游标统一用响应 `next_page` 原样回传 `page`，末页不返回或为 `null`。
- 事件写入单请求 1–50 条；单会话 Git 仓库 ≤10 个；百炼记忆规则每条挂载 ≤5 个、画像模板 ≤1 个；快照保留 1～30 天。
- 环境预热中的 Environment 不可绑定；挂载 Git 必须开启快照；多 Vault 的 `secret_name` 不可同名或同前缀。
- 归档保留历史、删除不可恢复；文件卸载不可恢复；Git 仓库与记忆库只能在创建时绑定。
- 只有更新 Session 触发 `session.updated`；运行时挂载文件不产生事件，需靠资源列表接口感知。

> **注意**：事件 ID 前缀在文档中不一致——[列出 Event](../../raw/application-api-reference/managed-agents-api/session-api/event-list.md) 与 SSE 文档的字段说明为 `msg_` / `out_`，但列出 Event 的响应示例使用 `sevt_xxx`。客户端去重请把 `id` 当作不透明字符串，不要按前缀做分支判断。

> **注意**：`sequence_number` 在列出 Event 中标注"当前实测为 `null`"，不要依赖它排序或判断连续性；顺序请使用 `order` + `created_at`，断线补拉用 `created_at[gt]` 配合 `types=error`。

> **注意**：文件挂载路径在请求与响应中不同（请求 `/uploads/...`，响应 `/mnt/session/uploads/...`）。提示词与沙箱代码中引用文件时应使用响应返回的完整路径，避免硬编码请求路径。

## 来源文档

- [Session and Event](../../raw/application-api-reference/managed-agents-api/session-api.md) · [官网](https://help.aliyun.com/zh/model-studio/session-api)
- [创建 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-create.md) · [官网](https://help.aliyun.com/zh/model-studio/session-create)
- [更新 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-update.md) · [官网](https://help.aliyun.com/zh/model-studio/session-update)
- [获取 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-get.md) · [官网](https://help.aliyun.com/zh/model-studio/session-get)
- [列出 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-list.md) · [官网](https://help.aliyun.com/zh/model-studio/session-list)
- [删除 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/session-delete)
- [运行时挂载文件](../../raw/application-api-reference/managed-agents-api/session-api/session-resource-create.md) · [官网](https://help.aliyun.com/zh/model-studio/session-resource-create)
- [查询会话资源详情](../../raw/application-api-reference/managed-agents-api/session-api/session-resource-get.md) · [官网](https://help.aliyun.com/zh/model-studio/session-resource-get)
- [归档 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/session-archive)
- [列出会话资源](../../raw/application-api-reference/managed-agents-api/session-api/session-resource-list.md) · [官网](https://help.aliyun.com/zh/model-studio/session-resource-list)
- [卸载会话文件](../../raw/application-api-reference/managed-agents-api/session-api/session-resource-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/session-resource-delete)
- [更新 Git 仓库凭据](../../raw/application-api-reference/managed-agents-api/session-api/session-resource-update.md) · [官网](https://help.aliyun.com/zh/model-studio/session-resource-update)
- [发送 Event](../../raw/application-api-reference/managed-agents-api/session-api/event-post.md) · [官网](https://help.aliyun.com/zh/model-studio/event-post)
- [订阅 Event SSE 事件流](../../raw/application-api-reference/managed-agents-api/session-api/event-sse-stream.md) · [官网](https://help.aliyun.com/zh/model-studio/event-sse-stream)
- [列出 Event](../../raw/application-api-reference/managed-agents-api/session-api/event-list.md) · [官网](https://help.aliyun.com/zh/model-studio/event-list)


