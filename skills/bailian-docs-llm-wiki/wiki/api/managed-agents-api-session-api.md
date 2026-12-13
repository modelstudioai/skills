# managed agents api session api

Session 是 Managed Agents 中智能体的一次运行实例，创建时会绑定智能体（含配置快照）与运行环境，状态机由平台驱动；Event 是会话内的原子记录，客户端通过写入事件驱动智能体运行，通过 SSE 或历史查询获取服务端事件。本文汇总 Session 生命周期、会话资源（文件 / 记忆库 / Git 仓库）、Event 收发三类接口的关键参数、使用方式与约束。

## 概念与对象模型

| 对象 | ID 格式 | 说明 |
| --- | --- | --- |
| Session | `sesn_<ULID>` | 运行实例，`type=session`，状态 `idle` / `running` / `terminated` |
| Session Resource | `sesrsc_<ULID>` | 挂载物，`type=file` / `memory_store` / `git_repository` |
| Event（Message） | `msg_` / `out_` 前缀 | 会话内原子记录，`object=message`，`status=completed` |

完整接口清单见 [Session and Event](../../raw/application-api-reference/managed-agents-api/session-api.md)。所有接口需先完成 Endpoint 与鉴权配置（`Authorization: Bearer $DASHSCOPE_API_KEY`，基址 `$AGENTSTUDIO_URL`）。

## 接口一览

### Session 生命周期

| 操作 | 方法与路径 | 要点 |
| --- | --- | --- |
| 创建 | `POST /sessions` | 拍摄智能体最新版本完整快照 |
| 获取 | `GET /sessions/{session_id}` | 返回元数据 + 智能体快照 + 资源列表，不含事件 |
| 列出 | `GET /sessions` | 按 `created_at` 倒序，游标分页 |
| 更新 | `POST /sessions/{session_id}` | 唯一会触发 `session.updated` 事件的操作 |
| 归档 | `POST /sessions/{session_id}/archive` | `status=terminated`，`archived_at` 非空，事件历史保留 |
| 删除 | `DELETE /sessions/{session_id}` | 硬删除，返回 `type=session_deleted` |

### 会话资源

| 操作 | 方法与路径 |
| --- | --- |
| 运行时挂载文件 | `POST /sessions/{session_id}/resources` |
| 列出资源 | `GET /sessions/{session_id}/resources` |
| 查询资源详情 | `GET /sessions/{session_id}/resources/{resource_id}` |
| 更新 Git 凭据 | `POST /sessions/{session_id}/resources/{resource_id}` |
| 卸载文件 | `DELETE /sessions/{session_id}/resources/{resource_id}` |

### Event

| 操作 | 方法与路径 |
| --- | --- |
| 发送 | `POST /sessions/{session_id}/events` |
| 列出历史 | `GET /sessions/{session_id}/events` |
| SSE 订阅 | `GET /sessions/{session_id}/events/stream`（`Accept: text/event-stream`） |

## 创建 Session：关键参数

详见 [创建 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-create.md)。

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `agent` | object | 是 | 只需 `id`（`agent_xxx`）；`version` 可锁定版本，不传用最新版本；可携带会话级覆盖 |
| `environment_id` | string | 是 | 运行环境 ID；环境预热中不可绑定，否则 `invalid_parameter` |
| `sandbox.enable_snapshot` | boolean | 传 `sandbox` 时必填 | 挂载 Git 仓库时必须为 `true` |
| `sandbox.snapshot_persistent_seconds` | integer | `enable_snapshot=true` 时必填 | 86400～2592000 秒（1～30 天），**API 不自动补齐** |
| `title` | string | 否 | 列表辨识用 |
| `resources` | array | 否 | 创建时挂载 file / memory_store / git_repository |
| `vault_ids` | array\<string\> | 否 | 注入 Vault 中的 Credential |
| `metadata` | object | 否 | 业务自定义键值，不影响模型行为 |
| `environment_variables` | object | 否 | 字符串键值对，沙箱代码按名读取 |
| `mcp_configs` | array | 否 | 会话级 MCP 请求头，每项 `mcp_server_name` + `headers` |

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

- **file**：`mount_path` 必须以 `/uploads/` 开头，实际路径加 `/mnt/session` 前缀（如 `/mnt/session/uploads/workspace/data.csv`）。服务端复制内部副本，响应 `file_id` 为副本 ID。
- **memory_store**：`provider` 仅接受 `default` / `agentstudio_memory`（显式 `null`、空串或其他值报参数错误）；`memory_store_id` 必填；百炼记忆需 `entity_id`（挂载实体 ID，非云账号 UID）；`access` 默认 `read_write`；`project_ids` 每条挂载合计最多 5 个，省略或空数组使用预置"默认项目"事实记忆规则（有效期 180 天），**空数组不代表关闭抽取**；`profile_schema` 最多 1 个，省略即不启用画像且不自动补默认模板；内置记忆 `instructions` 最长 4096 字符。内置记忆挂载路径由服务端生成，百炼记忆无挂载路径。
- **git_repository**：`url` 为 HTTPS 克隆地址，使用 `authorization_token` 时必须带用户名（`https://username@gitlab.com/group/project.git`），URL 中不得含密码或 Token；`mount_path` 必须以 `/workspace/` 开头且后段非空，同会话内不可重复；`checkout` 支持 `{"type":"branch","name":"main"}` 或 `{"type":"commit","sha":"<完整 SHA>"}`，省略用默认分支。查询接口永不返回 `authorization_token`。

> **注意**：`创建 Session` 文档在 `mcp_configs` 参数说明下列出了 `provider` / `entity_id` / `project_ids` / `profile_schema` / `memory_store_id` 等字段，这些实际属于 `resources` 中记忆项的语义；`mcp_configs` 的真实结构以 [获取 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-get.md) 与更新接口的示例为准，即 `[{"mcp_server_name": "crm", "headers": {...}}]`。

### 沙箱快照

开启后 `GET /sessions/{id}` 返回 `sandbox.is_persisting`、`sandbox.predict_release_time`（ISO 8601 UTC，无快照为 `null`），以及 `usage.sandbox.session_total_persisted_hours` / `latest_snapshot_persisted_hours`（尚无统计时为 `null`，创建响应中 `usage.sandbox` 可能整体省略）。客户端需对这些字段做缺失兼容。

## 更新 Session 与配置 patch

`POST /sessions/{session_id}` 可改 `title`、`metadata`、`environment_variables`、`vault_ids`、`agent`（会话级 patch）、`mcp_configs`。**`resources` 不可通过该接口修改**；Git 凭据轮换走 [更新 Git 仓库凭据](../../raw/application-api-reference/managed-agents-api/session-api/session-resource-update.md)。

`agent` patch 只允许 `system` / `tools` / `mcp_servers` / `skills`，携带 `type` / `id` / `version` / `model` 返回 `invalid_parameter`；patch 只改本会话快照，不生成智能体新版本。

| 子字段取值 | 效果 |
| --- | --- |
| 省略 | 保留已有覆盖 |
| `null` | 删除覆盖，重新继承智能体源配置 |
| `[]`（数组字段） | 明确覆盖为空 |
| `""`（仅 `system`） | 明确使用空提示词 |

> **注意**：[更新 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-update.md) 接口段概述为"数组与对象字段整体替换，空值清空"，但请求体细则中 `title` / `metadata` 为"`null` 不执行更新"，`environment_variables` / `vault_ids` / `mcp_configs` 为"空对象/空数组清空、`null` 非法或保持原值"。实现时以逐字段细则为准：清空用 `{}` / `[]`，不要用 `null`。

## 状态机与 stop_reason

`status` 三态：`running`（处理中）、`idle`（可交互）、`terminated`（终态，归档后进入）。

`stop_reason` 为判别联合，**仅在 `status=idle` 时用于判断交互状态**：

- `null`：`running`，或刚创建尚未产生结束原因
- `{"type":"end_turn"}`：模型主动结束本轮
- `{"type":"requires_action","pending_batch_id":"...","pending_call_ids":[...]}`：等待工具审批 / 函数结果回填
- `{"type":"retries_exhausted"}`：重试耗尽，本轮失败

`terminated` 为终态，客户端不应依赖其 `stop_reason`。典型轮询逻辑：发送消息后监听 SSE，收到 `session_status=idle` 且 `requires_action` 时提交裁决，收到 `end_turn` 时结束本轮。

## Event：发送

请求体顶层只有 `input`，为事件数组（长度 1–50），每项至少含 `role` 与 `type`。详见 [发送 Event](../../raw/application-api-reference/managed-agents-api/session-api/event-post.md)。

| type | role | 关键字段 |
| --- | --- | --- |
| `message` | `user` | `content`（ContentBlock 数组），触发进入 `running` |
| `interrupt` | `user` | 中断当前轮回到 `idle`；可选顶层 `session_thread_id` 定向中断子线程 |
| `tool_approval_response` | `user` | `content` 为单个 `data` 块，含 `batch_id`、`call_id`、`result`（`allow`/`deny`），可选 `deny_message` |
| `function_call_output` | `tool` | `data` 含 `call_id` + `output`（字符串）；顶层可选 `is_error`、`session_thread_id` |
| `tool_call_output` | `tool` | 回填自托管平台内置工具结果，结构同上 |

ContentBlock 类型：`text`、`image`（`image_url` / `file_id` 二选一）、`video`（`video_url` / `file_id`）、`file`（`file_id` + `filename`，**不支持 base64**）、`data`（JSON object）；`audio` 与 `refusal` 仅出现在服务端下行，不能作为客户端输入。

关键约束：

- 审批身份是 `batch_id` + `call_id` 复合键，二者均非空；**不得只按 `call_id` 匹配或做会话级去重**。
- 同一请求内多条 `tool_approval_response` 必须属于同一 `batch_id`。
- 工具审批仅支持主智能体，不支持子智能体。
- `interrupt` 与 `message` 可混发，语义为先结束当前审批批次再开始聊天。
- HTTP 200 仅表示入队成功，**不代表已开始处理或裁决生效**，实际结果需通过 SSE 或 `GET /events` 观察。

## Event：订阅与历史查询

SSE 连接建立后服务端立即下发 `: connected` 注释行。服务端推送类型包括 `message`、`reasoning`（需 `event_deltas[]=reasoning` 才流式分块）、`tool_call` / `tool_call_output`、`tool_approval_request` / `tool_approval_response`、`function_call` / `function_call_output`、`mcp_call` / `mcp_call_output`、`session_status`、`error`。

- 是否需要审批**以 `tool_approval_request` 事件为准**，其 `data` 携带 `batch_id`、`call_id`、`name`、`arguments`、`tool_type`。
- 工具执行失败/被中断/被拒绝时，Message **顶层** `is_error=true`（仅 `tool_call_output` / `mcp_call_output`）。
- `type=error` 的错误详情在 Message 顶层 `error` 对象（`error.code` / `error.message`），**不在 `content[].data`**。
- 客户端用事件 `id` 在业务层去重。

[列出 Event](../../raw/application-api-reference/managed-agents-api/session-api/event-list.md) 返回结构同 SSE 帧的 `data`，支持 `types`（可重复，如 `types=error` 补拉错误）、`order`（`asc` 默认 / `desc`）、`created_at[gt|gte|lt|lte]` 组合过滤、`limit`（默认 20，最大 100）、`page` 游标。

> **注意**：事件 ID 前缀在文档间不一致——[订阅 Event SSE 事件流](../../raw/application-api-reference/managed-agents-api/session-api/event-sse-stream.md) 与列出接口的字段说明为 `msg_` / `out_`，而列出接口的响应示例使用了 `sevt_xxx`。请勿按前缀做类型判断，只把 `id` 当作不透明去重键。另 `sequence_number` 当前实测恒为 `null`，排序请依赖 `created_at` 与 `order`。

### turn_usage（本轮用量）

`session_status` 事件在 `idle` / `terminated` 时，`content[0].data` 可选携带 `turn_usage`。一轮 = 进入 `running` 到离开的一段连续运行，跨请求跨线程汇总；审批暂停、重新调度、终止、归档都会结束本轮。

- `runtime_start_ms` / `runtime_end_ms` / `runtime_ms`：`runtime_end_ms` 取结束时刻与"最后活动 + 5 分钟"的较早值。
- `steps`：每次模型请求结束、每次有效内置/MCP 工具调用开始各计 1 步（失败也计），工具输出、审批、流式分片不计。
- `model_usage[]`：`model`、`call_count`、`failed_count`、`input_tokens` / `output_tokens` / `total_tokens`、`cache_read_input_tokens` / `cache_creation_input_tokens`；缺失值按 0 累加，累计溢出返回 `-1`。
- `tool_usage[]`：按 `tool_type`（`builtin` / `mcp`）+ `name` 分组的 `call_count` / `failed_count`。

`turn_usage` 只汇总本轮结束时已持久化登记的事件，迟到事件不追补，重复上报的模型结束事件可能重复计数；**账单以计费数据为准**。

## 分页参数差异

| 接口 | `limit` 默认 | `limit` 上限 | 游标 |
| --- | --- | --- | --- |
| `GET /sessions` | 20 | 100 | `next_page` → `page` |
| `GET /sessions/{id}/resources` | 100 | 1000（取值 1～1000） | `next_page` → `page`，末页不返回 |
| `GET /sessions/{id}/events` | 20 | 100 | `next_page` → `page` |

游标为 opaque token，原样回传，不要解析或构造。

## 限制与注意事项

**资源可变性**

- 仅 **file** 支持运行时挂载与单独卸载；Git 仓库和记忆库只能在创建会话时绑定，不能单独卸载（见 [运行时挂载文件](../../raw/application-api-reference/managed-agents-api/session-api/session-resource-create.md)、[卸载会话文件](../../raw/application-api-reference/managed-agents-api/session-api/session-resource-delete.md)）。
- Git 仓库创建后不可新增、删除或改绑 `url` / `mount_path` / `checkout`；单会话最多 10 个 Git 仓库；凭据可通过更新接口轮换，该接口只接受 `authorization_token`（非空字符串），携带其他字段返回 400 `invalid_parameter`（`Only authorization_token can be updated`）。
- 挂载 Git 仓库必须同时显式设置 `sandbox.enable_snapshot=true` 与整数 `snapshot_persistent_seconds`（86400～2592000）。
- 运行时挂载文件**不产生会话事件**；卸载会清除内部副本且不可恢复。

**Vault**

同一会话绑定多个 Vault 时，不同 Vault 的 `secret_name` 不能重复，也不要使用前缀相同的名称（如 `API_KEY` 与 `API_KEY_V2`），否则创建会话返回 400 `invalid_parameter`。

**归档 vs 删除**

- 归档：`status=terminated`、`archived_at` 非空，事件历史与资源信息仍可查询。
- 删除：硬删除会话元数据、事件历史、内部资源副本、Git 配置与凭据引用，**不可恢复**。需保留审计轨迹请用归档。

**其他**

- 环境预热未完成时创建会话会失败（`invalid_parameter`），需重试等待。
- 图片/视频的 `file_id` 解引用为临时 URL，仅本轮渲染、不持久化；`file` 类型的 `file_id` 才是持久化真相源，由平台物化到沙箱供模型按需读取。
- 更新 Session 是唯一触发 `session.updated` 的操作；挂载/卸载资源不发事件，需要感知资源变化请主动查询资源列表。

> **注意**：[查询会话资源详情](../../raw/application-api-reference/managed-agents-api/session-api/session-resource-get.md) 与运行时挂载接口均说明"文件资源返回内部副本 ID，与请求 `file_id` 不同"，但两处响应示例中的 `file_id` 仍写作与请求相同的 `file_xxx`。请以字段说明为准，不要假设挂载后 `file_id` 保持不变。

**错误码**：资源类接口错误码统一参见 Managed Agent API 错误码文档；常见为 400 `invalid_parameter`、404 `not_found`、401 `InvalidApiKey`。

## 来源文档

- [Session and Event](../../raw/application-api-reference/managed-agents-api/session-api.md) · [官网](https://help.aliyun.com/zh/model-studio/session-api)
- [创建 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-create.md) · [官网](https://help.aliyun.com/zh/model-studio/session-create)
- [获取 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-get.md) · [官网](https://help.aliyun.com/zh/model-studio/session-get)
- [列出 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-list.md) · [官网](https://help.aliyun.com/zh/model-studio/session-list)
- [更新 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-update.md) · [官网](https://help.aliyun.com/zh/model-studio/session-update)
- [归档 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/session-archive)
- [删除 Session](../../raw/application-api-reference/managed-agents-api/session-api/session-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/session-delete)
- [查询会话资源详情](../../raw/application-api-reference/managed-agents-api/session-api/session-resource-get.md) · [官网](https://help.aliyun.com/zh/model-studio/session-resource-get)
- [运行时挂载文件](../../raw/application-api-reference/managed-agents-api/session-api/session-resource-create.md) · [官网](https://help.aliyun.com/zh/model-studio/session-resource-create)
- [列出会话资源](../../raw/application-api-reference/managed-agents-api/session-api/session-resource-list.md) · [官网](https://help.aliyun.com/zh/model-studio/session-resource-list)
- [卸载会话文件](../../raw/application-api-reference/managed-agents-api/session-api/session-resource-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/session-resource-delete)
- [发送 Event](../../raw/application-api-reference/managed-agents-api/session-api/event-post.md) · [官网](https://help.aliyun.com/zh/model-studio/event-post)
- [订阅 Event SSE 事件流](../../raw/application-api-reference/managed-agents-api/session-api/event-sse-stream.md) · [官网](https://help.aliyun.com/zh/model-studio/event-sse-stream)
- [列出 Event](../../raw/application-api-reference/managed-agents-api/session-api/event-list.md) · [官网](https://help.aliyun.com/zh/model-studio/event-list)
- [更新 Git 仓库凭据](../../raw/application-api-reference/managed-agents-api/session-api/session-resource-update.md) · [官网](https://help.aliyun.com/zh/model-studio/session-resource-update)


